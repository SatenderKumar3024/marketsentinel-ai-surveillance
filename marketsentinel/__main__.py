"""Generate a static replay or serve it locally with a fresh-run endpoint."""
import argparse, json, shutil, platform, time, os
from pathlib import Path
from http.server import SimpleHTTPRequestHandler, HTTPServer
from urllib.parse import urlsplit, parse_qs
from .detection import Detector
from . import __version__
from .artifacts import write_artifacts
from .casebook import CaseBook
from .pipeline import run
from .exchange import SCENARIOS, INSTRUMENTS

ROOT = Path(__file__).resolve().parent.parent

def build(out, seed, checkpoint_dir=None):
    started = time.perf_counter()
    detector = Detector(seed)
    out.mkdir(parents=True, exist_ok=True)
    for file in (ROOT/"frontend").iterdir():
        if file.is_file():
            shutil.copy2(file,out/file.name)
    runs = {}
    for j, scenario in enumerate(SCENARIOS):
        for instrument in INSTRUMENTS:
            runs[scenario+"|"+instrument] = run(detector,seed+4000+j,instrument,scenario,240 if scenario=="load" else 100,detailed=True)
    manifest=write_artifacts(detector,out)
    release={"version":__version__,"commit":os.environ.get("GITHUB_SHA","local"),"seed":seed}
    (out/"release.json").write_text(json.dumps(release),encoding="utf-8")
    data = {"release":release,"model_manifest":manifest,"runs":runs,"evaluation":detector.evaluation(),
            "build_seconds":time.perf_counter()-started,"environment":platform.platform(),
            "python":platform.python_version(),"synthetic":True}
    (out/"data.json").write_text(json.dumps(data,separators=(",",":"),allow_nan=False),encoding="utf-8")
    if checkpoint_dir is not None:
        checkpoint_dir.mkdir(parents=True,exist_ok=True)
        anchors={"release":release,"model_public_key":manifest["public_key"],"fixtures":{k:{"checkpoint":v["checkpoint"],"trusted_key":v["trusted_checkpoint_key"]} for k,v in runs.items()}}
        (checkpoint_dir/"anchors.json").write_text(json.dumps(anchors,indent=2),encoding="utf-8")
    print("Held-out metrics:",json.dumps({k:v["metrics"] for k,v in data["evaluation"]["models"].items()}),flush=True)
    print("Selected hybrid weights:",data["evaluation"]["weights"],flush=True)
    return detector

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command",choices=["build","serve"])
    parser.add_argument("--out",type=Path,default=Path("site"))
    parser.add_argument("--seed",type=int,default=42)
    parser.add_argument("--port",type=int,default=8000)
    parser.add_argument("--checkpoint-dir",type=Path)
    parser.add_argument("--case-db",type=Path)
    args=parser.parse_args()
    if not 0 <= args.seed <= 2**31-5000:
        parser.error("seed out of range")
    for target in (args.checkpoint_dir,args.case_db):
        if target and target.resolve().is_relative_to(args.out.resolve()):
            parser.error("private database and anchors must be outside public site")
    store=None
    if args.case_db:
        if args.command!="serve":
            parser.error("--case-db requires serve")
        args.case_db.parent.mkdir(parents=True,exist_ok=True)
        try:
            store=CaseBook(args.case_db,os.environ.get("MARKETSENTINEL_VIEWER_TOKEN",""),os.environ.get("MARKETSENTINEL_ANALYST_TOKEN",""))
        except ValueError as e:
            parser.error(str(e))
    detector=build(args.out,args.seed,args.checkpoint_dir)
    if store:
        for fixture in json.loads((args.out/"data.json").read_text(encoding="utf-8"))["runs"].values():
            store.register(fixture)
    print("Generated synthetic replay:",args.out/"index.html",flush=True)
    if args.command=="serve":
        class Handler(SimpleHTTPRequestHandler):
            def __init__(self,*a,**kw):
                super().__init__(*a,directory=str(args.out),**kw)
            def allowed_host(self):
                return self.headers.get("Host","") in (f"127.0.0.1:{args.port}",f"localhost:{args.port}")
            def reply(self,body,status=200):
                raw=json.dumps(body,allow_nan=False).encode()
                self.send_response(status)
                self.send_header("Content-Type","application/json")
                self.send_header("Cache-Control","no-store")
                self.send_header("Content-Length",str(len(raw)))
                self.end_headers()
                self.wfile.write(raw)
            def role(self,write=False):
                if not store:
                    self.reply({"error":"case store disabled"},404)
                    return None
                role=store.authorize(self.headers.get("Authorization",""),write)
                if not role:
                    self.reply({"error":"access denied"},403)
                return role
            def do_POST(self):
                if not self.allowed_host() or self.headers.get("Origin") not in (None,f"http://127.0.0.1:{args.port}",f"http://localhost:{args.port}"):
                    self.reply({"error":"invalid host or origin"},403)
                    return
                if urlsplit(self.path).path!="/api/reviews":
                    self.reply({"error":"unknown endpoint"},404)
                    return
                role=self.role(True)
                if not role:
                    return
                try:
                    length=int(self.headers.get("Content-Length","0"))
                    if not 1<=length<=4096 or self.headers.get("Content-Type","").split(";")[0]!="application/json":
                        raise ValueError("bad request")
                    payload=json.loads(self.rfile.read(length))
                    store.record(payload["head"],payload["incident"],payload["disposition"],payload["note"],role)
                    self.reply({"status":"recorded"},201)
                except (ValueError,KeyError,TypeError,PermissionError):
                    self.reply({"error":"invalid review"},400)
            def do_HEAD(self):
                if not self.allowed_host():
                    self.send_error(403, "Invalid host")
                    return
                if urlsplit(self.path).path.startswith("/api/"):
                    self.send_error(405, "HEAD not supported for API routes")
                    return
                return super().do_HEAD()
            def do_GET(self):
                if not self.allowed_host():
                    self.reply({"error":"invalid host"},403)
                    return
                url=urlsplit(self.path)
                if url.path in ("/api/evidence","/api/reviews","/api/audit","/api/fixtures"):
                    role=self.role()
                    if not role:
                        return
                    try:
                        head=parse_qs(url.query).get("head",[""])[0]
                        result=store.fixture(head,role) if url.path=="/api/evidence" else store.reviews(head,role) if url.path=="/api/reviews" else store.list_fixtures(role) if url.path=="/api/fixtures" else store.audit_rows()
                        self.reply(result)
                    except KeyError:
                        self.reply({"error":"unknown fixture"},404)
                    except ValueError:
                        self.reply({"error":"integrity verification failed"},409)
                    return
                if url.path!="/api/run":
                    return super().do_GET()
                try:
                    q=parse_qs(url.query)
                    seed=int(q.get("seed",["4042"])[0])
                    instrument=q.get("instrument",["GC-SIM"])[0]
                    scenario=q.get("scenario",["normal"])[0]
                    if not 0<=seed<=2**31-1 or instrument not in INSTRUMENTS or scenario not in SCENARIOS:
                        raise ValueError("invalid input")
                    result=run(detector,seed,instrument,scenario,240 if scenario=="load" else 100,detailed=True)
                    if store:
                        store.register(result)
                    body=json.dumps(result,allow_nan=False).encode()
                except (ValueError,KeyError):
                    self.send_error(400,"Invalid simulation parameters")
                    return
                self.send_response(200)
                self.send_header("Content-Type","application/json")
                self.send_header("Content-Length",str(len(body)))
                self.send_header("Cache-Control","no-store")
                self.end_headers()
                self.wfile.write(body)
        print("Open http://127.0.0.1:%d"%args.port,flush=True)
        try:
            HTTPServer(("127.0.0.1",args.port),Handler).serve_forever()
        finally:
            if store:
                store.close()

if __name__=="__main__":
    main()
