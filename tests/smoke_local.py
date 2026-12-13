"""Real HTTP integration smoke test; only loopback, ephemeral credentials and files."""
import json
import os
from pathlib import Path
import secrets
import socket
import subprocess
import sys
import tempfile
import time
from urllib.request import Request,urlopen
from urllib.error import HTTPError

def request(base,path,token=None,payload=None):
    headers={}
    if token:
        headers["Authorization"]="Bearer "+token
    if payload is not None:
        headers["Content-Type"]="application/json"
    req=Request(base+path,data=json.dumps(payload).encode() if payload is not None else None,headers=headers)
    try:
        with urlopen(req,timeout=8) as res:
            return res.status,json.load(res)
    except HTTPError as e:
        return e.code,json.load(e)

def main():
    viewer,analyst=secrets.token_urlsafe(32),secrets.token_urlsafe(32)
    env=dict(os.environ,MARKETSENTINEL_VIEWER_TOKEN=viewer,MARKETSENTINEL_ANALYST_TOKEN=analyst)
    with tempfile.TemporaryDirectory() as tmp:
        root=Path(tmp)
        with socket.socket() as sock:
            sock.bind(("127.0.0.1",0))
            port=sock.getsockname()[1]
        base=f"http://127.0.0.1:{port}"
        with (root/"server.log").open("w+") as log:
            proc=subprocess.Popen([sys.executable,"-m","marketsentinel","serve","--port",str(port),"--out",str(root/"site"),
                "--case-db",str(root/"private"/"case.sqlite3"),"--checkpoint-dir",str(root/"anchors")],env=env,stdout=log,stderr=log)
            try:
                deadline=time.monotonic()+100
                while time.monotonic()<deadline:
                    if proc.poll() is not None:
                        raise RuntimeError("local server stopped before readiness")
                    try:
                        status,release=request(base,"/release.json")
                        if status==200:
                            break
                    except OSError:
                        time.sleep(.5)
                else:
                    raise RuntimeError("local server not ready")
                for path,host,expected in [("/release.json",f"127.0.0.1:{port}",200),("/release.json","untrusted.invalid",403),("/api/evidence",f"127.0.0.1:{port}",405)]:
                    req=Request(base+path,headers={"Host":host},method="HEAD")
                    try:
                        with urlopen(req,timeout=8) as response:
                            actual=response.status
                    except HTTPError as error:
                        actual=error.code
                    assert actual==expected,(path,host,actual)
                assert release["version"]=="1.2.0",release
                status,data=request(base,"/data.json")
                assert status==200
                fixture=data["runs"]["integrity|GC-SIM"]
                head=json.loads(fixture["checkpoint"]["body"])["head"]
                incident=fixture["incidents"][0]["id"]
                payload={"head":head,"incident":incident,"disposition":"Under review","note":"HTTP smoke test"}
                assert request(base,"/api/evidence?head="+head)[0]==403
                assert request(base,"/api/reviews",viewer,payload)[0]==403
                assert request(base,"/api/reviews",analyst,payload)[0]==201
                status,reviews=request(base,"/api/reviews?head="+head,viewer)
                assert status==200 and reviews[0]["note"]=="HTTP smoke test"
                status,index=request(base,"/api/fixtures",viewer)
                assert status==200 and any(row["head"]==head for row in index)
                status,evidence=request(base,"/api/evidence?head="+head,viewer)
                assert status==200 and evidence["checkpoint"]==fixture["checkpoint"]
                status,audit=request(base,"/api/audit",viewer)
                assert status==200 and any(json.loads(row["body"])["action"]=="ACCESS_DENIED" for row in audit)
                assert (root/"anchors"/"anchors.json").exists()
                assert (root/"private"/"case.sqlite3").exists()
                assert not (root/"site"/"case.sqlite3").exists()
                assert viewer not in (root/"site"/"data.json").read_text()
                print("HTTP smoke passed: public release, role denial, analyst write, evidence read, fixture index, audit, separate anchors")
            except Exception:
                log.flush()
                log.seek(0)
                print(log.read()[-12000:],file=sys.stderr)
                raise
            finally:
                proc.terminate()
                try:
                    proc.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    proc.kill()
                    proc.wait()

if __name__=="__main__":
    main()
