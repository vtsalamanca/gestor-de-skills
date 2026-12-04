import sys, unittest
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
from amazon_visual import AmazonVisual

class TestContinuidad(unittest.TestCase):
    def test_paginacion_tardia(self):
        v=object.__new__(AmazonVisual)
        v.open=lambda u:(None,object())
        v._checked_document=lambda:object()
        pages=iter([False,True])
        def extract(doc,query,meta):
            if next(pages):
                meta['links'].add('https://www.amazon.es/s?k=usb&page=2')
            return [{'id_producto':'B012345678'}]
        v._search_document=extract
        with patch('amazon_visual.time.sleep'):
            items,nxt,status=v.search_page('https://www.amazon.es/s?k=usb','usb')
        self.assertEqual(status,'SIGUIENTE')
        self.assertTrue(nxt.endswith('page=2'))

    def test_sin_paginacion_conserva_resultados(self):
        v=object.__new__(AmazonVisual)
        v.open=lambda u:(None,object())
        v._checked_document=lambda:object()
        rows=[{'id_producto':'B012345678'}]
        results=iter([rows,[]])
        v._search_document=lambda *a:next(results)
        with patch('amazon_visual.time.sleep'):
            self.assertEqual(v.search_page('https://www.amazon.es/s?k=usb','usb'),(rows,None,'PAGINACION_NO_ACREDITADA'))
