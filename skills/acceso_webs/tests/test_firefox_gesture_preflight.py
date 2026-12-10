import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"tools"))
from firefox_gesture_preflight import preflight, reviewed_text_plan

class FirefoxGesturePreflightTests(unittest.TestCase):
    def test_scroll_exact_schema(self):
        self.assertTrue(preflight([{"kind":"scroll","direction":"down","amount":3}])["ok"])
        self.assertEqual(preflight([{"kind":"scroll","direction":"down","amount":3,"x":1}])["code"],"STEP_FIELDS")
    def test_scroll_bounds(self):
        for n in (0,6,True):
            self.assertEqual(preflight([{"kind":"scroll","direction":"up","amount":n}])["code"],"SCROLL_VALUE")
    def test_text_limits(self):
        for value,code in (("x"*161,"TEXT_LENGTH"),("https://example.test/?q=a","TEXT_CHARSET"),("ñandú","TEXT_CHARSET"),("password dummy","SENSITIVE_TEXT")):
            r=preflight([{"kind":"type","text":value}])
            self.assertEqual(r["code"],code)
            self.assertNotIn(value,str(r))
        self.assertTrue(preflight([{"kind":"type","text":"x"*160}])["ok"])
    def test_keyboard(self):
        self.assertTrue(preflight([{"kind":"key","key":"Page_Down"}])["ok"])
        self.assertFalse(preflight([{"kind":"key","key":"ctrl+v"}])["ok"])
    def test_new_tab_navigation(self):
        self.assertEqual(preflight([dict(kind="key",key="ctrl+t")])["code"],"KEY_NOT_ALLOWED")
        self.assertTrue(preflight([dict(kind="click",x=100,y=20,button=1),dict(kind="type",text="https://example.test/"),dict(kind="key",key="Return")],1366,611)["ok"])
    def test_coordinates(self):
        self.assertEqual(preflight([{"kind":"click","x":100,"y":1,"button":1}],100,100)["code"],"WINDOW_BOUNDS")
        self.assertTrue(preflight([{"kind":"click","x":99,"y":1,"button":1}],100,100)["ok"])
    def test_max_steps(self):
        self.assertFalse(preflight([{"kind":"key","key":"Tab"}]*9)["ok"])
    def test_review_unicode(self):
        t=("Texto de prueba: niño, acción, ¿qué?\n"*10)
        r=reviewed_text_plan(t)
        self.assertTrue(r["ok"])
        self.assertEqual(r["bytes"],len(t.encode("utf-8")))
        self.assertFalse(r["authorization"])
        self.assertFalse(r["execution"])
        self.assertNotIn(t,str(r))
    def test_review_negative(self):
        for t in ("password dummy","a\x00b","a"*16385,"\ud800"):
            self.assertFalse(reviewed_text_plan(t)["ok"])
