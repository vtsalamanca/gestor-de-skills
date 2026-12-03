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
    def test_http_script_marker_is_not_a_block(self):
        import buscar as b
        from test_buscar import FakeResponse, FakeSession, URL
        html='<html><head><title>Hub USB</title><script>var captchaEnabled=false;</script></head><body><h1>Hub USB</h1></body></html>'
        response,err=b.get(FakeSession(FakeResponse(html)),URL)
        self.assertIsNotNone(response)
        self.assertIsNone(err)

    def test_explicit_restriction_stops_next_amazon_request_and_visual(self):
        import buscar as b
        from test_buscar import FakeResponse
        from unittest.mock import patch
        from types import SimpleNamespace
        a=SimpleNamespace(tienda='Amazon',perfil='general',producto='hub USB',presupuesto=15,destino='Toledo',visual_fallback=True,max_fichas_por_tienda=2,min_hz=144,teclado_es=True,debe_contener=[])
        html=''.join('<div data-asin="'+asin+'" data-component-type="s-search-result"><h2 aria-label="Hub USB"></h2><span class="a-offscreen">9,99 €</span></div>' for asin in ('B00JX1ZS5O','B0GQGF9PDZ'))
        for code in ('PROTECCION_WEB','PROTECCION_NO_CONCLUYENTE','HTTP_403','HTTP_429'):
            with self.subTest(code=code), patch.object(b,'get',side_effect=[(FakeResponse(html),None),(None,code)]) as g, patch.object(b,'amazon_verificar_ficha_visual') as v:
                r=b.run(a)
                self.assertEqual(g.call_count,2)
                v.assert_not_called()
                self.assertFalse(r['ofertas_actuales_verificadas'])

    def test_no_catalog_without_challenge_allows_normal_visual(self):
        import buscar as b
        from unittest.mock import patch
        from types import SimpleNamespace
        a=SimpleNamespace(tienda='Amazon',perfil='general',producto='hub USB',presupuesto=15,destino='Toledo',visual_fallback=True,max_fichas_por_tienda=2,min_hz=144,teclado_es=True,debe_contener=[])
        with patch.object(b,'get',return_value=(None,'RED:ReadTimeout')), patch.object(b,'amazon_por_acceso_webs',return_value=([],[],[])) as v:
            b.run(a)
            v.assert_called_once()

    def test_usb_hub_mixed_ports_not_valid(self):
        import buscar as b
        q="hub USB 3.0 4 puertos"
        bad="AISENS - A106-0859 - Hub USB 3.0 Aluminio, 1XUSB3.0 A/H+3XUSB2.0 A/H, Gris, 10Cm"
        good="Hub USB 3.0 4 puertos USB-A"
        self.assertFalse(b.product_candidate_matches(q,bad))
        self.assertTrue(b.product_candidate_matches(q,good))
        self.assertEqual(b.hub_usb3_ports_match(q,good),True)
        self.assertIsNone(b.hub_usb3_ports_match(q,"Hub USB 3.0"))
        r=b.assess(dict(nombre_ficha=bad,stock=True,precio_eur=4.99),15,profile="general",product_query=q)
        self.assertFalse(r["oferta_actual_verificada"])
        r=b.assess(dict(nombre_ficha="Hub USB 3.0",stock=True,precio_eur=8),15,profile="general",product_query=q)
        self.assertFalse(r["oferta_actual_verificada"])

    def test_usb_hub_valid_match_before_cheaper_mixed_title(self):
        import buscar as b
        from test_buscar import FakeResponse
        from unittest.mock import patch
        from types import SimpleNamespace
        a=SimpleNamespace(tienda='Amazon',perfil='general',producto='hub USB 3.0 4 puertos',presupuesto=15,destino='Toledo',visual_fallback=False,max_fichas_por_tienda=1,min_hz=144,teclado_es=True,debe_contener=[])
        titles=[("B0D9K9MV1P","Hub USB 3.0 1XUSB3.0 + 3XUSB2.0",4.99),("B00JX1ZS5O","Hub USB 3.0 4 puertos",9.99)]
        cards=[b.card("Amazon",t,"https://www.amazon.es/dp/"+asin,require_gpu=False,id_producto=asin,precio_indice_eur=p) for asin,t,p in titles]
        with patch.object(b,"parse_amazon_results",return_value=cards), patch.object(b,"get",side_effect=[(FakeResponse("<html>catalog</html>"),None),(None,"HTTP_403")]) as g:
            report=b.run(a)
        self.assertEqual(g.call_args_list[1].args[1],cards[1]["url"])
        self.assertEqual(report["candidatos_en_listados"],2)
        self.assertFalse(report["ofertas_actuales_verificadas"])

    def test_challenge_diagnostic_retains_signal(self):
        import buscar as b
        from test_buscar import FakeResponse, FakeSession, URL
        diagnostic={}
        response,error=b.get(FakeSession(FakeResponse('<html><title>Robot Check</title></html>')),URL,diagnostic=diagnostic)
        self.assertIsNone(response)
        self.assertEqual(error,"PROTECCION_WEB")
        self.assertEqual(diagnostic,{"http_status":200,"senal":"TITULO_DESAFIO"})

    def test_visual_search_reuses_successful_pass(self):
        import amazon_visual as a
        from unittest.mock import Mock
        browser=object.__new__(a.AmazonVisual)
        doc=object()
        browser.open=Mock(return_value=(object(),doc))
        browser._search_document=Mock(return_value=[{"id_producto":"B00JX1ZS5O"}])
        browser._checked_document=Mock(return_value=doc)
        self.assertEqual(len(browser.search("hub USB")),1)
        browser._search_document.assert_called_once_with(doc,"hub USB")
        browser._checked_document.assert_called_once()

    def test_explicit_usb_a_count_excludes_mixed_connector(self):
        import buscar as b
        q="hub USB 3.0 4 puertos USB-A"
        self.assertFalse(b.product_candidate_matches(q,"Mini Hub USB 3.0 de 4 Puertos, 3 Puertos USB-A y 1 USB-C"))
        self.assertTrue(b.hub_usb3_ports_match(q,"Hub USB 3.0 de 4 puertos USB-A"))
        self.assertTrue(b.hub_usb3_ports_match(q,"Hub con 4 puertos USB-A 3.0"))
        self.assertIsNone(b.hub_usb3_ports_match(q,"Hub USB 3.0 de 4 puertos"))
        r=b.assess(dict(nombre_ficha="Hub USB 3.0 de 4 puertos",precio_eur=9.99,stock=True),15,profile="general",product_query=q)
        self.assertFalse(r["oferta_actual_verificada"])
