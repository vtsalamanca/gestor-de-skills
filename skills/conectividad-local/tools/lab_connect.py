#!/usr/bin/env python3
"""LAB-CONNECT 0.1.0: bounded LocalSend transport; no remote execution."""
import argparse
import hashlib
import hmac
import http.client
import ipaddress
import json
import pathlib
import re
import shutil
import ssl
import sys
import uuid
from urllib.parse import urlencode

VERSION = "0.1.0"
MAX_FILE = 16 * 1024 * 1024
MAX_TEXT = 65536
MAX_REPLY = 65536
HEX = re.compile(r"[0-9a-fA-F]{64}\Z")
NAME = re.compile(r"[A-Za-z0-9][A-Za-z0-9 ._-]{0,149}\Z")


class ConnectError(Exception):
    pass


def emit(**data):
    print(json.dumps(data, ensure_ascii=False), flush=True)


def normalized_pin(value):
    if not isinstance(value, str) or not HEX.fullmatch(value):
        raise ConnectError("invalid_fingerprint")
    return value.upper()


def config_load(path):
    try:
        raw = json.loads(pathlib.Path(path).read_text(encoding="utf-8"))
        if raw["schema"] != 1 or not NAME.fullmatch(raw["alias"]):
            raise ConnectError("invalid_config")
        for key in ("cert_file", "key_file"):
            if not pathlib.Path(raw[key]).is_absolute():
                raise ConnectError("absolute_identity_path_required")
        if not isinstance(raw["peers"], dict):
            raise ConnectError("invalid_peers")
        for alias, peer in raw["peers"].items():
            if not NAME.fullmatch(alias):
                raise ConnectError("invalid_alias")
            ip = ipaddress.ip_address(peer["ip"])
            if not ip.is_private or ip.is_unspecified or ip.is_multicast:
                raise ConnectError("private_address_required")
            if type(peer["port"]) is not int or not 1 <= peer["port"] <= 65535:
                raise ConnectError("invalid_port")
            peer["fingerprint"] = normalized_pin(peer["fingerprint"])
        return raw
    except (OSError, ValueError, KeyError, TypeError) as exc:
        raise ConnectError("invalid_or_unavailable_config") from exc


def file_hash(path):
    path = pathlib.Path(path)
    if path.is_symlink() or not path.is_file():
        raise ConnectError("regular_file_required")
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def identity(cfg):
    cert = pathlib.Path(cfg["cert_file"])
    key = pathlib.Path(cfg["key_file"])
    if not cert.is_file() or not key.is_file():
        raise ConnectError("identity_missing")
    try:
        ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
        # Self-signed LocalSend: mandatory explicit pin in connect_peer BEFORE HTTP.
        ctx.check_hostname = False
        ctx.verify_mode = ssl.CERT_NONE
        ctx.load_cert_chain(cert, key)
        der = ssl.PEM_cert_to_DER_cert(cert.read_text(encoding="ascii"))
        return ctx, hashlib.sha256(der).hexdigest().upper()
    except (OSError, ValueError, ssl.SSLError) as exc:
        raise ConnectError("identity_invalid") from exc


def peer_for(cfg, alias):
    if alias not in cfg["peers"]:
        raise ConnectError("peer_not_authorized")
    return cfg["peers"][alias]


def connect_peer(cfg, alias, ctx, timeout=5):
    peer = peer_for(cfg, alias)
    con = http.client.HTTPSConnection(peer["ip"], peer["port"], context=ctx, timeout=timeout)
    try:
        con.connect()
        got = hashlib.sha256(con.sock.getpeercert(binary_form=True)).hexdigest().upper()
        if not hmac.compare_digest(got, peer["fingerprint"]):
            raise ConnectError("peer_certificate_mismatch")
        con.auto_open = 0  # never reconnect implicitly without pinning again
        return con
    except Exception:
        con.close()
        raise


def read_reply(con):
    r = con.getresponse()
    data = r.read(MAX_REPLY + 1)
    if len(data) > MAX_REPLY:
        raise ConnectError("reply_too_large")
    return r.status, data


def probe(cfg, alias, ctx=None):
    if ctx is None:
        ctx, _ = identity(cfg)
    con = connect_peer(cfg, alias, ctx)
    try:
        con.request("GET", "/api/localsend/v2/info")
        status, data = read_reply(con)
        if status != 200:
            raise ConnectError("info_not_available")
        info = json.loads(data)
        if info.get("alias") != alias or not hmac.compare_digest(normalized_pin(info.get("fingerprint")), peer_for(cfg, alias)["fingerprint"]):
            raise ConnectError("peer_identity_mismatch")
        return {"stage": "reachable", "peer": alias, "http": status}
    finally:
        con.close()


def payload_file(path):
    path = pathlib.Path(path)
    if path.is_symlink() or not path.is_file() or not NAME.fullmatch(path.name):
        raise ConnectError("regular_file_and_safe_name_required")
    with path.open("rb") as f:
        data = f.read(MAX_FILE + 1)
    if not data or len(data) > MAX_FILE:
        raise ConnectError("file_size_out_of_range")
    return path.name, data


def send(cfg, alias, *, path=None, text=None, wait=90, confirm=False):
    if not confirm or (path is None) == (text is None):
        raise ConnectError("explicit_send_and_one_payload_required")
    if type(wait) is not int or not 5 <= wait <= 120:
        raise ConnectError("invalid_wait")
    if text is not None:
        data = text.encode("utf-8")
        if not data or len(data) > MAX_TEXT:
            raise ConnectError("text_size_out_of_range")
        name, mime = "message.txt", "text/plain"
    else:
        name, data = payload_file(path)
        mime = "application/octet-stream"
    digest = hashlib.sha256(data).hexdigest()
    ctx, fp = identity(cfg)
    probe(cfg, alias, ctx)
    ident = uuid.uuid4().hex
    meta = {"id": ident, "fileName": name, "size": len(data), "fileType": mime, "sha256": digest}
    if text is not None:
        meta["preview"] = text
    body = {"info": {"alias": cfg["alias"], "version": "2.2", "deviceType": "desktop",
                     "deviceModel": "LAB-CONNECT", "fingerprint": fp, "port": 53317,
                     "protocol": "https", "download": False}, "files": {ident: meta}}
    receipt = {"id": ident, "peer": alias, "sha256": digest, "bytes": len(data)}
    con = connect_peer(cfg, alias, ctx)
    try:
        con.sock.settimeout(wait)
        emit(stage="awaiting_receiver", **receipt)
        con.request("POST", "/api/localsend/v2/prepare-upload", json.dumps(body).encode("utf-8"),
                    {"Content-Type": "application/json"})
        status, raw = read_reply(con)
        if text is not None and status == 204:
            return dict(receipt, stage="transport_ack", http=status)
        if status != 200:
            return dict(receipt, stage="not_confirmed", http=status)
        response = json.loads(raw)
        sid = response.get("sessionId")
        token = response.get("files", {}).get(ident)
        if not isinstance(sid, str) or not sid or not isinstance(token, str) or not token:
            return dict(receipt, stage="unknown", reason="no_accepted_file_token")
    except (OSError, http.client.HTTPException, ValueError, AttributeError, ConnectError):
        return dict(receipt, stage="unknown", reason="prepare_outcome_uncertain")
    finally:
        con.close()
    # Do not retry the accepted transfer or switch channels after any failure.
    con = None
    try:
        con = connect_peer(cfg, alias, ctx)
        con.sock.settimeout(wait)
        query = urlencode({"sessionId": sid, "fileId": ident, "token": token})
        con.request("POST", "/api/localsend/v2/upload?" + query, data,
                    {"Content-Type": "application/octet-stream"})
        status, _ = read_reply(con)
        return dict(receipt, stage="transport_ack" if status == 200 else "not_confirmed", http=status)
    except (OSError, http.client.HTTPException, ConnectError):
        return dict(receipt, stage="unknown", reason="upload_outcome_uncertain")
    finally:
        if con is not None:
            con.close()


def verify(path, expected):
    got = file_hash(path)
    ok = hmac.compare_digest(got.upper(), normalized_pin(expected))
    return {"stage": "verified_local_file" if ok else "hash_mismatch", "sha256": got, "verified": ok}


def status(cfg):
    return {"version": VERSION, "peers": sorted(cfg["peers"]),
            "identity_present": all(pathlib.Path(cfg[k]).is_file() for k in ("cert_file", "key_file")),
            "binaries": {n: shutil.which(n) is not None for n in ("tailscale", "ssh", "sftp", "adb")},
            "taildrop_execution": False, "remote_execution": False}


def checked_probe(cfg, alias):
    try:
        return probe(cfg, alias)
    except ConnectError as exc:
        return {"stage": "blocked", "peer": alias, "reason": str(exc)}
    except (OSError, http.client.HTTPException, ValueError, AttributeError):
        return {"stage": "unavailable", "peer": alias, "reason": "transport_or_protocol_unavailable"}


def select(cfg, alias, purpose):
    peer = peer_for(cfg, alias)
    if purpose not in ("file", "text"):
        return {"stage": "manual_review", "reason": "execution_not_a_transport"}
    result = checked_probe(cfg, alias)
    if result["stage"] == "reachable":
        return {"stage": "candidate", "channel": "localsend", "authorization": False}
    if result["stage"] == "blocked":
        return result  # no fallback after a security/identity denial
    if peer.get("taildrop_target") and shutil.which("tailscale"):
        return {"stage": "manual_review", "channel": "taildrop", "reason": "verify_tailnet_and_permissions"}
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", required=True)
    sub = parser.add_subparsers(dest="action", required=True)
    sub.add_parser("status")
    sub.add_parser("doctor")
    for action in ("probe", "select", "send"):
        p = sub.add_parser(action)
        p.add_argument("--peer", required=True)
        if action == "select":
            p.add_argument("--purpose", required=True, choices=["file", "text", "command", "task"])
        if action == "send":
            group = p.add_mutually_exclusive_group(required=True)
            group.add_argument("--file")
            group.add_argument("--text")
            p.add_argument("--confirm-send", action="store_true")
            p.add_argument("--wait", type=int, default=90)
    p = sub.add_parser("verify")
    p.add_argument("--file", required=True)
    p.add_argument("--sha256", required=True)
    a = parser.parse_args()
    try:
        cfg = config_load(a.config)
        if a.action == "status":
            result = status(cfg)
        elif a.action == "doctor":
            result = {"status": status(cfg), "probes": [checked_probe(cfg, x) for x in cfg["peers"]]}
        elif a.action == "probe":
            result = checked_probe(cfg, a.peer)
        elif a.action == "select":
            result = select(cfg, a.peer, a.purpose)
        elif a.action == "send":
            result = send(cfg, a.peer, path=a.file, text=a.text, wait=a.wait, confirm=a.confirm_send)
        else:
            result = verify(a.file, a.sha256)
        emit(**result)
        return 2 if result.get("stage") in ("blocked", "unavailable", "unknown", "not_confirmed", "hash_mismatch") else 0
    except ConnectError as exc:
        emit(stage="blocked", reason=str(exc))
        return 2
    except (OSError, ValueError, http.client.HTTPException, AttributeError):
        emit(stage="error", reason="local_or_transport_error")
        return 1


if __name__ == "__main__":
    sys.exit(main())
