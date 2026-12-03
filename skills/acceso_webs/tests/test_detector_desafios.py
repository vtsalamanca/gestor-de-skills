import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"tools"))
from detector_desafios import challenge_evidence, challenge_title

class TestChallenges(unittest.TestCase):
    def test_inactive_code_is_not_evidence(self):
        for html in (
            '<script>captcha; access denied; checking your browser</script><h1>Hub USB</h1>',
            '<!-- captcha --><title>Hub USB</title>',
            '<template><form action="/errors/validateCaptcha"></form></template><h1>Product</h1>',
            '<div hidden>Verify you are human</div><h1>Product</h1>',
            '<h1>Book about CAPTCHA</h1>',
        ):
            with self.subTest(html=html):
                self.assertIsNone(challenge_evidence(html))
    def test_structural_challenges(self):
        for html in (
            '<title>Robot Check</title>',
            '<html>Just a moment...</html>',
            '<h1>Access denied</h1>',
            '<form action="/errors/validateCaptcha"><input name="field-keywords"></form>',
            '<h1>Type the characters you see in this image</h1>',
            '<div>Verifica que eres humano</div>',
            '<!--' + 'x'*11000 + '--><h1>Robot Check</h1>',
        ):
            with self.subTest(html=html):
                self.assertTrue(challenge_evidence(html))
    def test_title_not_substring(self):
        self.assertFalse(challenge_title("Book about CAPTCHA"))
        self.assertTrue(challenge_title("Robot Check"))
    def test_empty_not_access_proof(self):
        self.assertIsNone(challenge_evidence(""))
    def test_challenge_route_is_structural(self):
        from detector_desafios import challenge_url
        self.assertTrue(challenge_url("https://example.test/errors/validateCaptcha"))
        self.assertFalse(challenge_url("https://example.test/products/captcha-book"))
        self.assertFalse(challenge_url("https://example.test/product?captcha=false"))
