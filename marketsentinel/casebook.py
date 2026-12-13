"""Optional local-only role-gated persistent case database."""
import sqlite3,json
from datetime import datetime,timezone
from hmac import compare_digest
from .security import canonical,digest
from .verify_export import verify_fixture
DISPOSITIONS={"Open","Under review","False positive","Escalated","Resolved"}

class CaseBook:
    def __init__(self,path,viewer,analyst):
        if min(len(viewer),len(analyst))<24 or compare_digest(viewer.encode(),analyst.encode()):
            raise ValueError("configure distinct viewer/analyst tokens of at least 24 characters")
        self.tokens={"viewer":viewer,"analyst":analyst}
        self.db=sqlite3.connect(path)
        self.db.execute("PRAGMA foreign_keys=ON")
        self.db.executescript("""
        CREATE TABLE IF NOT EXISTS fixtures(head TEXT PRIMARY KEY, body TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS reviews(id INTEGER PRIMARY KEY,head TEXT NOT NULL REFERENCES fixtures(head),incident TEXT NOT NULL,disposition TEXT NOT NULL,note TEXT NOT NULL,time TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS audit(id INTEGER PRIMARY KEY,body TEXT NOT NULL,hash TEXT NOT NULL);
        """)
    def close(self):
        self.db.close()
    def audit(self,role,action,head=""):
        prev=self.db.execute("SELECT hash FROM audit ORDER BY id DESC LIMIT 1").fetchone()
        body=canonical({"previous":prev[0] if prev else "0"*64,"role":role,"action":action,"head":head,"time":datetime.now(timezone.utc).isoformat()})
        self.db.execute("INSERT INTO audit(body,hash) VALUES(?,?)",(body,digest(body)))
    def authorize(self,authorization,write=False):
        token=authorization[7:] if authorization.startswith("Bearer ") else ""
        role=next((k for k,v in self.tokens.items() if compare_digest(token.encode(),v.encode())),None)
        if not role or (write and role!="analyst"):
            with self.db:
                self.audit(role or "unknown","ACCESS_DENIED")
            return None
        return role
    def register(self,fixture):
        if not verify_fixture(fixture):
            raise ValueError("invalid fixture")
        head=json.loads(fixture["checkpoint"]["body"])["head"]
        with self.db:
            self.db.execute("INSERT OR IGNORE INTO fixtures VALUES(?,?)",(head,canonical(fixture)))
        return head
    def list_fixtures(self,role):
        result=[]
        for head,body in self.db.execute("SELECT head,body FROM fixtures ORDER BY rowid DESC"):
            fixture=json.loads(body)
            result.append({"head":head,"instrument":fixture["instrument"],"scenario":fixture["scenario"],"seed":fixture["seed"],"incident_count":len(fixture["incidents"])})
        with self.db:
            self.audit(role,"FIXTURE_INDEX_READ")
        return result
    def fixture(self,head,role):
        row=self.db.execute("SELECT body FROM fixtures WHERE head=?",(head,)).fetchone()
        if not row:
            raise KeyError("unknown fixture")
        fixture=json.loads(row[0])
        if not verify_fixture(fixture):
            raise ValueError("fixture integrity failure")
        with self.db:
            self.audit(role,"EVIDENCE_READ",head)
        return fixture
    def reviews(self,head,role):
        self.fixture(head,role)
        return [dict(id=r[0],incident=r[1],disposition=r[2],note=r[3],time=r[4]) for r in self.db.execute("SELECT id,incident,disposition,note,time FROM reviews WHERE head=? ORDER BY id",(head,))]
    def record(self,head,incident,disposition,note,role):
        if role!="analyst":
            raise PermissionError("analyst required")
        if disposition not in DISPOSITIONS or not isinstance(note,str) or len(note)>500:
            raise ValueError("invalid review")
        if incident not in {i["id"] for i in self.fixture(head,role)["incidents"]}:
            raise ValueError("unknown incident")
        with self.db:
            self.db.execute("INSERT INTO reviews(head,incident,disposition,note,time) VALUES(?,?,?,?,?)",(head,incident,disposition,note,datetime.now(timezone.utc).isoformat()))
            self.audit(role,"REVIEW_RECORDED",head)
    def audit_rows(self):
        rows=[{"body":r[0],"hash":r[1]} for r in self.db.execute("SELECT body,hash FROM audit ORDER BY id")]
        prev="0"*64
        for row in rows:
            if json.loads(row["body"])["previous"]!=prev or digest(row["body"])!=row["hash"]:
                raise ValueError("audit integrity mismatch")
            prev=row["hash"]
        return rows
