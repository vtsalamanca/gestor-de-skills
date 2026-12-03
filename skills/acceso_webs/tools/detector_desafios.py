"""Conservative structural detection of access challenges; no challenge solving."""
from html.parser import HTMLParser
import re
from urllib.parse import urlsplit

_TITLE = re.compile(r"(?:just a moment[.!…]*|checking your browser[.!…]*|access denied[.!…]*|robot check|captcha|verify (?:that )?you are human|verifica que eres humano|acceso denegado)[.!…]*", re.I)
_INSTRUCTIONS = re.compile(r"type the characters you see in (?:this|the) image|enter the characters you see below|we just need to make sure you(?:'|’)re not a robot|verify (?:that )?you are human|verifica que eres humano|introduce los caracteres que (?:ves|aparecen)|comprueba que no eres un robot", re.I)
_FORM = re.compile(r"(?:^|/)(?:validatecaptcha|captcha/verify|challenge-platform)(?:/|$)", re.I)
_VOID = frozenset("area base br col embed hr img input link meta param source track wbr".split())
_IGNORED = frozenset(("script", "style", "template", "noscript", "svg"))

def challenge_title(value):
    return bool(_TITLE.fullmatch(" ".join((value or "").split())))

def challenge_url(url):
    """Known challenge-validation routes, not arbitrary keyword substrings."""
    try:
        return bool(_FORM.search(urlsplit(url or "").path))
    except ValueError:
        return False

def challenge_text(value):
    return challenge_title(value) or bool(_INSTRUCTIONS.search(value or ""))

class _Document(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.stack = []
        self.text = []
        self.headings = []
        self.form = False
        self.heading = None

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        hidden = bool(self.stack and self.stack[-1][1]) or tag in _IGNORED or "hidden" in a or a.get("aria-hidden") == "true" or bool(re.search(r"display\s*:\s*none|visibility\s*:\s*hidden", a.get("style") or "", re.I))
        if not hidden:
            if tag == "form" and _FORM.search(urlsplit(a.get("action") or "").path):
                self.form = True
            if tag in ("title", "h1", "h2"):
                self.heading = []
            if tag == "br":
                self.text.append(" ")
        if tag not in _VOID:
            self.stack.append((tag, hidden))

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        if tag not in _VOID:
            self.handle_endtag(tag)

    def handle_endtag(self, tag):
        for i in range(len(self.stack)-1, -1, -1):
            if self.stack[i][0] == tag:
                if not self.stack[i][1] and tag in ("title", "h1", "h2") and self.heading is not None:
                    self.headings.append(" ".join(self.heading))
                    self.heading = None
                del self.stack[i:]
                return

    def handle_data(self, data):
        if not self.stack or not self.stack[-1][1]:
            self.text.append(data)
            if self.heading is not None:
                self.heading.append(data)

def challenge_evidence(markup):
    """Return a reason only for positive structural/visible evidence.
    Absence of evidence is not proof of access or usable product data.
    """
    doc = _Document()
    try:
        doc.feed(markup or "")
        doc.close()
    except (ValueError, AssertionError):
        return "HTML_INDETERMINADO"
    if doc.form:
        return "FORMULARIO_DESAFIO"
    if any(challenge_title(h) for h in doc.headings):
        return "TITULO_DESAFIO"
    visible = " ".join(" ".join(doc.text).split())
    if challenge_text(visible):
        return "TEXTO_DESAFIO"
    return None
