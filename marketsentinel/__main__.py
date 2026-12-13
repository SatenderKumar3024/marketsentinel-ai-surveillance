"""Generate a static replay or serve it locally with a fresh-run endpoint."""
import argparse, json, shutil, platform, time
from pathlib import Path
from http.server import SimpleHTTPRequestHandler, HTTPServer
from urllib.parse import urlsplit, parse_qs
from .detection import Detector
from .pipeline import run
from .exchange import SCENARIOS, INSTRUMENTS

ROOT = Path(__file__).resolve().parent.parent

def build(out, seed):
    started = time.perf_counter()
    detector = Detector(seed)
    out.mkdir(parents=True, exist_ok=True)
    for file in (ROOT/"frontend").iterdir():
        if file.is_file():
            shutil.copy2(file,out/file.name)
    runs = {}
    for j, scenario in enumerate(SCENARIOS):
        for instrument in INSTRUMENTS:
            runs[scenario+"|"+instrument] = run(detector,seed+4000+j,instrument,scenario,240 if scenario=="load" else 100)
    data = {"runs":runs,"evaluation":detector.evaluation(),
            "build_seconds":time.perf_counter()-started,"environment":platform.platform(),
            "python":platform.python_version(),"synthetic":True}
    (out/"data.json").write_text(json.dumps(data,separators=(",",":"),allow_nan=False),encoding="utf-8")
    print("Held-out metrics:",json.dumps({k:v["metrics"] for k,v in data["evaluation"]["models"].items()}),flush=True)
    print("Selected hybrid weights:",data["evaluation"]["weights"],flush=True)
    return detector

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command",choices=["build","serve"])
    parser.add_argument("--out",type=Path,default=Path("site"))
    parser.add_argument("--seed",type=int,default=42)
    parser.add_argument("--port",type=int,default=8000)
    args=parser.parse_args()
    if not 0 <= args.seed <= 2**31-5000:
        parser.error("seed out of range")
    detector=build(args.out,args.seed)
    print("Generated synthetic replay:",args.out/"index.html",flush=True)
    if args.command=="serve":
        class Handler(SimpleHTTPRequestHandler):
            def __init__(self,*a,**kw):
                super().__init__(*a,directory=str(args.out),**kw)
            def do_GET(self):
                url=urlsplit(self.path)
                if url.path!="/api/run":
                    return super().do_GET()
                try:
                    q=parse_qs(url.query)
                    seed=int(q.get("seed",["4042"])[0])
                    instrument=q.get("instrument",["GC-SIM"])[0]
                    scenario=q.get("scenario",["normal"])[0]
                    if not 0<=seed<=2**31-1 or instrument not in INSTRUMENTS or scenario not in SCENARIOS:
                        raise ValueError("invalid input")
                    result=run(detector,seed,instrument,scenario,240 if scenario=="load" else 100)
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
        HTTPServer(("127.0.0.1",args.port),Handler).serve_forever()

if __name__=="__main__":
    main()
