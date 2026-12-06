"""Preflight local del contrato Firefox 8.13.2. No ejecuta gestos ni concede permisos."""
import re
import hashlib

KEYS = frozenset(("Escape","Tab","Return","BackSpace","Home","End","Up","Down","Left","Right","Page_Up","Page_Down","ctrl+l","ctrl+s","ctrl+Home","ctrl+End"))
TEXT = re.compile(r"[A-Za-z0-9][A-Za-z0-9 .,;:_?!()@/\-]{0,159}\Z")
SENSITIVE = re.compile(r"(?i)(password|contrase(?:ñ|n)a|passwd|bearer|access.?token|api.?key|private.?key|cvv|secret|pin bancario)")
FIELDS = {"click":{"kind","x","y","button"},"scroll":{"kind","direction","amount"},"type":{"kind","text"},"key":{"kind","key"},"drag":{"kind","x","y","to_x","to_y"}}

def preflight(steps, width=None, height=None):
    """Diagnostico sin eco de texto. No corrige ni trocea solicitudes denegadas."""
    if type(steps) is not list or not 1 <= len(steps) <= 8:
        return {"ok":False,"code":"STEP_COUNT"}
    for i, step in enumerate(steps):
        def fail(code):
            return {"ok":False,"code":code,"step":i}
        if type(step) is not dict or type(step.get("kind")) is not str:
            return fail("STEP_FORMAT")
        k=step["kind"]
        if k not in FIELDS or set(step)!=FIELDS[k]:
            return fail("STEP_FIELDS")
        if k=="type":
            t=step["text"]
            if type(t) is not str or not t:
                return fail("TEXT_EMPTY_OR_TYPE")
            if SENSITIVE.search(t):
                return fail("SENSITIVE_TEXT")
            if len(t)>160:
                return fail("TEXT_LENGTH")
            if not TEXT.fullmatch(t):
                return fail("TEXT_CHARSET")
        elif k=="key":
            if type(step["key"]) is not str or step["key"] not in KEYS:
                return fail("KEY_NOT_ALLOWED")
        elif k=="scroll":
            if step["direction"] not in ("up","down") or type(step["amount"]) is not int or not 1<=step["amount"]<=5:
                return fail("SCROLL_VALUE")
        else:
            if k=="click" and (type(step["button"]) is not int or step["button"] not in (1,2,3)):
                return fail("CLICK_BUTTON")
            for x,y in (("x","y"),("to_x","to_y")) if k=="drag" else (("x","y"),):
                if any(type(step[z]) is not int or not 0<=step[z]<=8192 for z in (x,y)):
                    return fail("COORDINATE")
                if (width is not None and step[x]>=width) or (height is not None and step[y]>=height):
                    return fail("WINDOW_BOUNDS")
    return {"ok":True,"code":"STRUCTURALLY_VALID","authorization":False}

def reviewed_text_plan(text):
    """Metadatos para una futura operacion de insercion revisada. No es un gesto."""
    if type(text) is not str or not text:
        return {"ok":False,"code":"TEXT_EMPTY_OR_TYPE"}
    if SENSITIVE.search(text):
        return {"ok":False,"code":"SENSITIVE_TEXT"}
    if any((ord(c)<32 and c not in "\n\t") or 127<=ord(c)<=159 for c in text):
        return {"ok":False,"code":"CONTROL_CHAR"}
    try:
        data=text.encode("utf-8")
    except UnicodeError:
        return {"ok":False,"code":"INVALID_UNICODE"}
    if len(data)>16384:
        return {"ok":False,"code":"REVIEW_SIZE"}
    return {"ok":True,"bytes":len(data),"characters":len(text),"sha256":hashlib.sha256(data).hexdigest(),
            "mode":"LOCAL_HUMAN_REVIEW_REQUIRED","authorization":False,"execution":False}
