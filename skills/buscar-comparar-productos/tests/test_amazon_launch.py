import unittest, sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"tools"))
import amazon_visual as a
class TestLaunch(unittest.TestCase):
    def test_explicit_esr_profile(self):
        self.assertEqual(a.firefox_command("https://www.amazon.es/dp/B00JX1ZS5O"),["firefox-esr","-P","default-esr","--new-tab","https://www.amazon.es/dp/B00JX1ZS5O"])
    def test_no_unverified_offer(self):
        import buscar
        base=dict(nombre="Hub USB",nombre_ficha="Hub USB",precio_eur=9.99,stock=True)
        for change in ({"stock":None},{"stock":False},{"precio_eur":None,"precio_indice_eur":9.99},{"nombre_ficha":None},{"error_detalle":"HTTP_403"},{}):
            r=buscar.assess(dict(base,**change),15,profile="general")
            self.assertEqual(r["oferta_actual_verificada"],not change)
    def test_amazon_only_never_queries_other_shops(self):
        import buscar as b
        from unittest.mock import patch
        from types import SimpleNamespace
        a=SimpleNamespace(tienda='Amazon',perfil='general',producto='hub USB',presupuesto=15,destino='Toledo',visual_fallback=False,max_fichas_por_tienda=2)
        with patch.object(b,'get',return_value=(None,'HTTP_403')) as g:
            r=b.run(a)
        self.assertEqual(g.call_count,1)
        self.assertEqual({x['tienda'] for x in r['cobertura_tiendas']},{'Amazon'})
    def test_blocked_detail_without_title_can_render(self):
        import buscar as b
        x=dict(nombre='Hub',url='https://www.amazon.es/dp/B00JX1ZS5O',tienda='Amazon',estado='CANDIDATO_PENDIENTE',incumplimientos=[],pendientes=['PRECIO'],error_detalle='PROTECCION_WEB')
        r=dict(fecha_utc='now',presupuesto_total_eur=15,destino='Toledo',candidatos_en_listados=1,fichas_directas_comprobadas=1,comprables_verificados=0,cobertura_tiendas=[],ofertas=[x])
        for p in ('general','portatil-gaming'):
            self.assertIn('PROTECCION_WEB',b.md(dict(r,perfil=p)))
