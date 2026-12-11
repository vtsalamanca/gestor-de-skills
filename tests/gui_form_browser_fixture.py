"""Explicit local Firefox DOM fixture, not a live MCP input test."""
import email.parser
import email.policy
import http.server
import json
import pathlib
import subprocess
import tempfile
import time

STARTUP_DEADLINE_SECONDS=25

BODY="Información de prueba: ñ, € y ☀. \n\n"*100
PAGE="""<!doctype html><meta charset="utf-8"><form method="post" enctype="multipart/form-data">
<textarea name="body"></textarea><select name="category"><option value="service">Servicio</option></select>
<input type="date" name="date"><input type="checkbox" name="check" value="yes">
<input type="file" name="attachment"><button>Submit synthetic fixture</button></form>
<script>
const f=document.querySelector('form');
f.elements.body.value="Información de prueba: ñ, € y ☀. \\n\\n".repeat(100);
f.elements.date.value="2026-12-04";
f.elements.check.checked=true;
const files=new DataTransfer();
files.items.add(new File(["fixture"],"fixture.txt",{type:"text/plain"}));
f.elements.attachment.files=files.files;
f.requestSubmit();
</script>""".encode("utf-8")
class Handler(http.server.BaseHTTPRequestHandler):
    def log_message(self,*args):pass
    def do_GET(self):
        if self.path!="/":self.send_error(404);return
        self.server.page_requested=True
        self.send_response(200)
        self.send_header("Content-Type","text/html; charset=utf-8")
        self.send_header("Content-Security-Policy","default-src 'none'; script-src 'unsafe-inline'; form-action 'self'")
        self.end_headers();self.wfile.write(PAGE)
    def do_POST(self):
        if self.path!="/":self.send_error(404);return
        size=int(self.headers.get("Content-Length","0"))
        if not 0<size<=65536:self.send_error(400);return
        h=("Content-Type: "+self.headers["Content-Type"]+"\r\n\r\n").encode()
        m=email.parser.BytesParser(policy=email.policy.default).parsebytes(h+self.rfile.read(size))
        observed={}
        for part in m.iter_parts():
            name=part.get_param("name",header="Content-Disposition")
            observed[name]=(part.get_filename(),part.get_payload(decode=True))
        self.server.observed=observed
        self.send_response(200);self.end_headers();self.wfile.write(b"synthetic receipt")
def classify(observed,expected,page_requested,exit_code):
    if observed is not None:return "verified" if observed==expected else "readback_mismatch"
    if exit_code is not None:return "browser_exited"
    return "submission_timeout" if page_requested else "startup_timeout"

def main():
    with tempfile.TemporaryDirectory(prefix="lab-form-fixture-") as tmp:
        with http.server.HTTPServer(("127.0.0.1",0),Handler) as server:
            server.timeout=.25
            server.observed=None
            server.page_requested=False
            cmd=["firefox-esr","--headless","--no-remote","--profile",tmp,
                 "http://127.0.0.1:%s/"%server.server_port]
            p=subprocess.Popen(cmd,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
            try:
                start=time.monotonic();end=start+STARTUP_DEADLINE_SECONDS
                while server.observed is None and time.monotonic()<end and p.poll() is None:
                    server.handle_request()
                expected={"body":(None,BODY.replace("\n","\r\n").encode()),"category":(None,b"service"),
                          "date":(None,b"2026-12-04"),"check":(None,b"yes"),
                          "attachment":("fixture.txt",b"fixture")}
                status=classify(server.observed,expected,server.page_requested,p.poll());ok=status=="verified"
                print(json.dumps({"local_browser_fixture":ok,"fields":len(server.observed or {}),
                                  "status":status,"elapsed_seconds":round(time.monotonic()-start,3),
                                  "deadline_seconds":STARTUP_DEADLINE_SECONDS,"external_submission":False,"mcp_input_test":False}))
            finally:
                if p.poll() is None:
                    p.terminate()
                    try:p.wait(timeout=2)
                    except subprocess.TimeoutExpired:p.kill();p.wait()
    return 0 if ok else 1
if __name__=="__main__":raise SystemExit(main())
