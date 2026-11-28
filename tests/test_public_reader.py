import unittest,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"skills/acceso_webs/tools"))
from selector_metodos import recomendar
class PublicReader(unittest.TestCase):
 def test_guard(self):
  m="M25_LECTOR_PUBLICO_EXTERNO";c={"lector_publico_externo":True}
  self.assertEqual(recomendar("CACHE_ANTIGUA",c)["metodo"],m)
  for s in ("HTTP_401","HTTP_429","CAPTCHA_PENDIENTE","ERROR_CONECTOR"):
   self.assertNotEqual(recomendar(s,c)["metodo"],m)
  self.assertNotEqual(recomendar("CACHE_ANTIGUA",{})["metodo"],m)
