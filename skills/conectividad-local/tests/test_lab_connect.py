"""LAB-CONNECT regressions: no real network or credentials."""
import contextlib
import hashlib
import io
import json
import pathlib
import sys
import tempfile
import unittest
from unittest.mock import patch, MagicMock

sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/"tools"))
import lab_connect as lc

PIN = "A"*64

def cfg():
    return {"schema":1,"alias":"sender","cert_file":"/example/cert.pem","key_file":"/example/key.pem",
            "peers":{"receiver":{"ip":"10.0.0.2","port":53317,"fingerprint":PIN}}}

class LabConnectTests(unittest.TestCase):
    def test_hash_exact_and_mismatch(self):
        with tempfile.TemporaryDirectory() as d:
            p=pathlib.Path(d)/"file.txt"; p.write_bytes(b"hello")
            self.assertTrue(lc.verify(p,hashlib.sha256(b"hello").hexdigest())["verified"])
            self.assertEqual(lc.verify(p,PIN)["stage"],"hash_mismatch")
    def test_unapproved_send_has_no_network(self):
        with patch.object(lc,"identity") as ident:
            with self.assertRaises(lc.ConnectError):
                lc.send(cfg(),"receiver",text="hello")
            ident.assert_not_called()
    def test_unknown_peer(self):
        with self.assertRaises(lc.ConnectError): lc.peer_for(cfg(),"other")
    def test_pin_mismatch_blocks_before_http(self):
        with patch.object(lc.http.client,"HTTPSConnection") as ctor:
            con=ctor.return_value
            con.sock.getpeercert.return_value=b"wrong cert"
            with self.assertRaisesRegex(lc.ConnectError,"peer_certificate_mismatch"):
                lc.connect_peer(cfg(),"receiver",object())
            con.request.assert_not_called()
            con.close.assert_called_once()
    def test_matching_pin(self):
        c=cfg(); c["peers"]["receiver"]["fingerprint"]=hashlib.sha256(b"fixture").hexdigest().upper()
        with patch.object(lc.http.client,"HTTPSConnection") as ctor:
            con=ctor.return_value; con.sock.getpeercert.return_value=b"fixture"
            self.assertIs(lc.connect_peer(c,"receiver",object()),con)
            self.assertEqual(con.auto_open,0)
    def test_identity_info_mismatch(self):
        with patch.object(lc,"connect_peer") as connect, patch.object(lc,"read_reply",return_value=(200,json.dumps({"alias":"wrong","fingerprint":PIN}).encode())):
            with self.assertRaisesRegex(lc.ConnectError,"peer_identity_mismatch"):
                lc.probe(cfg(),"receiver",object())
            connect.return_value.close.assert_called_once()
    def test_prepare_timeout_no_retry(self):
        with patch.object(lc,"identity",return_value=(object(),PIN)),patch.object(lc,"probe"),patch.object(lc,"connect_peer") as connect,patch.object(lc,"read_reply",side_effect=TimeoutError),contextlib.redirect_stdout(io.StringIO()):
            result=lc.send(cfg(),"receiver",text="hello",confirm=True)
            self.assertEqual(result["stage"],"unknown")
            self.assertEqual(connect.call_count,1)
    def test_text_ack(self):
        with patch.object(lc,"identity",return_value=(object(),PIN)),patch.object(lc,"probe"),patch.object(lc,"connect_peer") as connect,patch.object(lc,"read_reply",return_value=(204,b"")),contextlib.redirect_stdout(io.StringIO()):
            result=lc.send(cfg(),"receiver",text="hello",confirm=True)
            self.assertEqual(result["stage"],"transport_ack")
            self.assertEqual(connect.call_count,1)
    def test_file_prepare_upload(self):
        with tempfile.TemporaryDirectory() as d:
            p=pathlib.Path(d)/"file.zip";p.write_bytes(b"fixture")
            with patch.object(lc,"identity",return_value=(object(),PIN)),patch.object(lc,"probe"),patch.object(lc,"connect_peer") as connect,patch.object(lc.uuid,"uuid4",return_value=MagicMock(hex="fixtureid")),patch.object(lc,"read_reply",side_effect=[(200,b'{"sessionId":"fixture","files":{"fixtureid":"fixture"}}'),(200,b"")]),contextlib.redirect_stdout(io.StringIO()):
                result=lc.send(cfg(),"receiver",path=p,confirm=True)
                self.assertEqual(result["stage"],"transport_ack")
                self.assertEqual(connect.call_count,2)
                self.assertEqual(result["sha256"],hashlib.sha256(b"fixture").hexdigest())
    def test_no_fallback_after_identity_denial(self):
        c=cfg();c["peers"]["receiver"]["taildrop_target"]="fixture"
        with patch.object(lc,"checked_probe",return_value={"stage":"blocked"}),patch.object(lc.shutil,"which",return_value="/example/tailscale"):
            self.assertEqual(lc.select(c,"receiver","file")["stage"],"blocked")
    def test_config_disallows_public_peer(self):
        with tempfile.TemporaryDirectory() as d:
            p=pathlib.Path(d)/"config.json";c=cfg();c["peers"]["receiver"]["ip"]="8.8.8.8";p.write_text(json.dumps(c))
            with self.assertRaisesRegex(lc.ConnectError,"private_address_required"):lc.config_load(p)
    def test_verify_symlink_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            p=pathlib.Path(d)/"file.txt";p.write_text("test")
            q=pathlib.Path(d)/"link";q.symlink_to(p)
            with self.assertRaises(lc.ConnectError):lc.file_hash(q)
    def test_no_execute_channel(self):
        self.assertEqual(lc.select(cfg(),"receiver","command")["stage"],"manual_review")
