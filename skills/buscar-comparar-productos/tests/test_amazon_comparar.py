"""Coverage, pagination, ten finalists and explicit incomplete results."""
import sys
import unittest
from pathlib import Path
from types import SimpleNamespace
from email.utils import formatdate
from urllib.parse import parse_qs,urlsplit,urlencode
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"tools"))
import buscar
import amazon_comparar as compare

QUERY="hub USB 3.0 4 puertos"
def args(**kw):
    d=dict(tienda="Amazon",perfil="general",producto=QUERY,presupuesto=20,
        destino="Toledo",visual_fallback=False,min_hz=144,teclado_es=True,
        debe_contener=[],comparacion_amazon=True,finalistas_amazon=10,
        max_paginas_amazon=20,max_intentos_amazon=20,max_segundos_amazon=240)
    d.update(kw)
    return SimpleNamespace(**d)

def card(i,title=None):
    asin=f"B{i:09d}"
    title=title or f"Hub USB 3.0 4 puertos modelo {i}"
    return f'<div data-asin="{asin}" data-component-type="s-search-result"><h2 aria-label="{title}"></h2><span class="a-offscreen">{i+1},00 €</span></div>'

def next_link(n):
    return '<a class="s-pagination-next" href="/s?'+urlencode({"k":QUERY,"page":n}).replace("&","&amp;")+'">Siguiente</a>'

END='<span class="s-pagination-next s-pagination-disabled">Siguiente</span>'
class Response:
    def __init__(self,url,body,status=200):
        self.url=url; self.text=body; self.status_code=status; self.headers={"Date":formatdate(usegmt=True)}
class Session:
    def __init__(self,pages,blocked=None,unavailable=()):
        self.headers={}; self.pages=pages; self.blocked=blocked; self.unavailable=set(unavailable); self.calls=[]
    def get(self,url,timeout,allow_redirects=True):
        self.calls.append(url)
        path=urlsplit(url).path
        if path=="/s":
            n=int(parse_qs(urlsplit(url).query).get("page",["1"])[0])
            return Response(url,self.pages[n-1])
        i=int(path.split("/")[-1][1:])
        if self.blocked==i:
            return Response(url,'<title>Robot Check</title>')
        stock="No disponible" if i in self.unavailable else "En stock"
        return Response(url,f'<title>Hub USB 3.0 4 puertos modelo {i}</title><span class="apex-pricetopay-value"><span class="a-offscreen">9,99€</span></span><div id="availability">{stock}</div>')

class ComparadorTests(unittest.TestCase):
    def pages(self):
        return [
            "".join(card(i) for i in range(1,7))+card(30,"Hub USB 3.0 1XUSB3.0 + 3XUSB2.0")+next_link(2),
            "".join(card(i) for i in range(6,14))+next_link(3),
            "".join(card(i) for i in range(14,17))+END
        ]
    def test_three_pages_ten_finalists_replacement_and_dedupe(self):
        s=Session(self.pages(),unavailable=(1,3))
        r=buscar.run(args(),s)
        c=r["cobertura_comparacion"]
        self.assertEqual(c["paginas_extraidas"],3)
        self.assertEqual(c["productos_unicos"],17)
        self.assertEqual(c["descartados_listado"],1)
        self.assertEqual(c["fichas_intentadas"],12)
        self.assertEqual(c["finalistas_verificados"],10)
        self.assertEqual(c["fichas_no_consultadas_compatibles_o_dudosas"],4)
        self.assertTrue(c["comparacion_completa"])
        self.assertEqual(len(set(s.calls)),len(s.calls))
        self.assertEqual(len(r["ofertas_actuales_verificadas"]),10)
        self.assertIn("COMPARACIÓN COMPLETA",buscar.md(r))
    def test_restriction_stops_at_first_challenge(self):
        s=Session(self.pages(),blocked=3)
        r=buscar.run(args(),s)
        c=r["cobertura_comparacion"]
        self.assertEqual(c["finalistas_verificados"],2)
        self.assertEqual(c["fichas_intentadas"],3)
        self.assertFalse(c["comparacion_completa"])
        self.assertEqual(c["fin_verificacion"],"RESTRICCION")
        self.assertEqual(len(s.calls),6)
    def test_blocked_candidate_and_unvisited_finalists_are_visible(self):
        s=Session(self.pages(),blocked=3)
        r=buscar.run(args(finalistas_amazon=5),s)
        pending=r["candidatos_pendientes_revision"]
        ids={x["id_producto"]:x for x in pending}
        blocked=ids["B000000003"]
        self.assertEqual(blocked["estado"],"CANDIDATO_PENDIENTE")
        self.assertEqual(blocked["motivo_revision"],"PROTECCION_WEB")
        self.assertIsNone(blocked["precio_eur"])
        self.assertIsNone(blocked["stock"])
        self.assertTrue(blocked["ficha_intentada"])
        self.assertFalse(ids["B000000004"]["ficha_intentada"])
        self.assertEqual(ids["B000000004"]["motivo_revision"],"RESTRICCION")
        self.assertNotIn("B000000030",ids)
        self.assertIn("B000000003",{x["id_producto"] for x in r["pendientes_destacados"]})
        self.assertIn("https://www.amazon.es/dp/B000000003",buscar.md(r))
        self.assertIn("Pendientes de verificación",buscar.md(r))
        self.assertEqual(len(s.calls),6)
    def test_pending_candidates_do_not_count_as_verified_or_discarded(self):
        s=Session(self.pages(),unavailable=(1,3))
        r=buscar.run(args(finalistas_amazon=5),s)
        verified={x["id_producto"] for x in r["ofertas_actuales_verificadas"]}
        pending={x["id_producto"] for x in r["candidatos_pendientes_revision"]}
        rejected={x["id_producto"] for x in r["ofertas"] if x["estado"]=="DESCARTADO"}
        self.assertEqual(len(verified),5)
        self.assertFalse(verified & pending)
        self.assertFalse(rejected & pending)
        self.assertEqual(len(pending),9)
        self.assertEqual(r["cobertura_comparacion"]["pendientes_revision_total"],9)
    def test_wrong_identity_cannot_supply_discard_evidence(self):
        class WrongIdentity(Session):
            def get(self,url,timeout,allow_redirects=True):
                if "/s?" in url:
                    return super().get(url,timeout,allow_redirects)
                return Response("https://www.amazon.es/dp/B000000999",
                    '<title>Hub USB 3.0 1XUSB3.0 + 3XUSB2.0</title><div id="availability">Agotado</div>')
        r=buscar.run(args(finalistas_amazon=5),WrongIdentity([card(1)+END]))
        row=r["ofertas"][0]
        self.assertEqual(row["estado"],"CANDIDATO_PENDIENTE")
        self.assertFalse(row["incumplimientos"])
        self.assertIsNone(row["stock"])
        self.assertFalse(row["oferta_actual_verificada"])
        self.assertEqual(r["candidatos_pendientes_revision"][0]["motivo_revision"],"IDENTIDAD_DUDOSA")
    def test_page_limit_incomplete_even_with_ten(self):
        s=Session(self.pages())
        c=buscar.run(args(max_paginas_amazon=2),s)["cobertura_comparacion"]
        self.assertEqual(c["finalistas_verificados"],10)
        self.assertEqual(c["fin_catalogo"],"LIMITE_PAGINAS")
        self.assertFalse(c["comparacion_completa"])
    def test_unknown_pagination_is_not_complete(self):
        s=Session(["".join(card(i) for i in range(1,13))])
        c=buscar.run(args(),s)["cobertura_comparacion"]
        self.assertEqual(c["fin_catalogo"],"PAGINACION_NO_ACREDITADA")
        self.assertFalse(c["comparacion_completa"])
    def test_repeated_page_detected(self):
        s=Session([card(1)+next_link(2),card(1)+END])
        c=buscar.run(args(),s)["cobertura_comparacion"]
        self.assertEqual(c["fin_catalogo"],"PAGINA_REPETIDA")
        self.assertEqual(c["paginas_extraidas"],1)
    def test_missing_card_is_partial(self):
        html="".join(card(i) for i in range(1,13))+'<div data-asin="B000000099" data-component-type="s-search-result"></div>'+END
        c=buscar.run(args(),Session([html]))["cobertura_comparacion"]
        self.assertEqual(c["paginas_extraccion_parcial"],1)
        self.assertEqual(c["finalistas_verificados"],10)
        self.assertFalse(c["comparacion_completa"])
    def test_503_does_not_trigger_browser(self):
        class ServiceUnavailable:
            headers={}
            def get(self,url,timeout,allow_redirects=True):
                return Response(url,"Service unavailable",503)
        def fail(): raise AssertionError("Browser must not start")
        r=compare.run(args(visual_fallback=True),buscar,ServiceUnavailable(),fail)
        self.assertEqual(r["cobertura_comparacion"]["fin_catalogo"],"RESTRICCION")
        self.assertEqual(r["cobertura_comparacion"]["fichas_intentadas"],0)
    def test_checkpoint_survives_interrupted_second_page(self):
        import tempfile,json
        class Interrupt(Session):
            def get(self,url,timeout,allow_redirects=True):
                if "page=2" in url:
                    raise KeyboardInterrupt
                return super().get(url,timeout,allow_redirects)
        with tempfile.TemporaryDirectory() as d:
            output=str(Path(d)/"result")
            with self.assertRaises(KeyboardInterrupt):
                buscar.run(args(salida=output),Interrupt(self.pages()))
            partial=json.loads(Path(output+".partial.json").read_text())
            self.assertEqual(partial["estado"],"PARCIAL_NO_CERTIFICADO")
            self.assertEqual(partial["productos_unicos"],7)
            self.assertEqual(partial["operacion_en_curso"]["pagina"],2)
            self.assertFalse(partial["finalistas_verificados"])
    def test_rank_affordable_compatible_before_expensive(self):
        q="hub USB 3.0 4 puertos USB-A"
        items=[
            dict(id_producto="expensive",nombre="Hub USB 3.0 de 4 puertos USB-A",precio_indice_eur=29),
            dict(id_producto="ambiguous",nombre="Hub USB 3.0 de 4 puertos",precio_indice_eur=8),
            dict(id_producto="cheap_bad",nombre="Hub USB de 4 puertos",precio_indice_eur=2),
            dict(id_producto="exact",nombre="Hub USB 3.0 de 4 puertos USB-A",precio_indice_eur=12)]
        ordered=sorted(items,key=lambda c:compare.rank_candidate(c,q,15,buscar))
        self.assertEqual([x["id_producto"] for x in ordered],["exact","ambiguous","cheap_bad","expensive"])
    def test_keyboard_rank_prefers_required_attributes_over_price(self):
        q="teclado ratón inalámbrico retroiluminado español"
        must=["retroiluminado","inalámbrico","ratón","español","slim","receptor compartido"]
        items=[
            dict(id_producto="cheap",nombre="Kit teclado español y ratón USB",precio_indice_eur=10),
            dict(id_producto="remote",nombre="Ratón de aire para TV Box mini teclado inalámbrico retroiluminado",precio_indice_eur=11),
            dict(id_producto="stickers",nombre="Teclado ratón inalámbrico retroiluminado slim con pegatinas español",precio_indice_eur=15),
            dict(id_producto="good",nombre="Combo teclado y ratón inalámbricos retroiluminados, QWERTY Español, ultradelgado, un único receptor USB",precio_indice_eur=49),
            dict(id_producto="unknown",nombre="Teclado y mouse inalámbricos iluminados ultra-slim, QWERTY español",precio_indice_eur=None),
        ]
        ordered=sorted(items,key=lambda c:compare.rank_candidate(c,q,55,buscar,must))
        self.assertEqual([x["id_producto"] for x in ordered[:2]],["good","unknown"])
        self.assertEqual(len(ordered),5)
    def test_automatic_pool_passes_requirements_to_rank(self):
        class PrinterSession(Session):
            def get(self,url,timeout,allow_redirects=True):
                if "/s?" in url:
                    return super().get(url,timeout,allow_redirects)
                self.calls.append(url)
                return Response(url,'<title>Impresora láser WIFI dúplex</title><span class="apex-pricetopay-value"><span class="a-offscreen">9,99€</span></span><div id="availability">En stock</div>')
        s=PrinterSession([card(1,"Impresora láser USB")+card(2,"Impresora láser WIFI dúplex")+END])
        r=buscar.run(args(producto="impresora láser",debe_contener=["wifi","dúplex"],finalistas_amazon=1),s)
        self.assertEqual(s.calls[1],"https://www.amazon.es/dp/B000000002")
        self.assertEqual(r["cobertura_comparacion"]["finalistas_verificados"],1)
    def test_lexical_mismatch_not_definitive_exclusion(self):
        s=Session([card(1,"Wireless backlit keyboard and mouse")+END])
        r=buscar.run(args(producto="teclado ratón inalámbrico retroiluminado español",finalistas_amazon=1,max_intentos_amazon=1,debe_contener=["español"]),s)
        self.assertEqual(r["cobertura_comparacion"]["descartados_listado"],0)
        self.assertEqual(r["cobertura_comparacion"]["finalistas_verificados"],0)
        self.assertEqual(r["candidatos_pendientes_revision"][0]["estado"],"CANDIDATO_PENDIENTE")
    def test_generic_mandatory_attributes_rank_before_low_price(self):
        q="impresora láser"
        items=[dict(id_producto="cheap",nombre="Impresora láser USB",precio_indice_eur=40),
               dict(id_producto="good",nombre="Impresora láser WIFI dúplex",precio_indice_eur=150)]
        ordered=sorted(items,key=lambda c:compare.rank_candidate(c,q,170,buscar,["wifi","dúplex"]))
        self.assertEqual(ordered[0]["id_producto"],"good")
    def test_resume_catalogue_revalidates_details_without_repeating_pages(self):
        import tempfile,json
        with tempfile.TemporaryDirectory() as d:
            base=str(Path(d)/"result")
            s=Session(self.pages())
            first=buscar.run(args(salida=base,max_intentos_amazon=2),s)
            Path(base+".json").write_text(json.dumps(first))
            second=Session([])
            r=buscar.run(args(reanudar_amazon=base,salida=str(Path(d)/"next")),second)
            self.assertTrue(r["cobertura_comparacion"]["reanudacion_catalogo"])
            self.assertEqual(r["cobertura_comparacion"]["finalistas_verificados"],10)
            self.assertEqual(len(second.calls),10)
            self.assertFalse(any("/s?" in u for u in second.calls))
            self.assertTrue(set(s.calls)&set(second.calls))
            with self.assertRaises(ValueError):
                buscar.run(args(reanudar_amazon=base,presupuesto=21),Session([]))
    def test_two_day_catalogue_lifetime_and_stale_stock(self):
        import json, tempfile
        from datetime import datetime, timedelta, timezone
        with tempfile.TemporaryDirectory() as d:
            base=str(Path(d)/"result")
            first=buscar.run(args(salida=base,max_intentos_amazon=2),Session(self.pages()))
            partial=json.loads(Path(base+".partial.json").read_text())
            def set_age(hours):
                stamp=(datetime.now(timezone.utc)-timedelta(hours=hours)).isoformat()
                for suffix,obj in [(".json",first),(".partial.json",partial)]:
                    obj["fecha_utc"]=stamp
                    Path(base+suffix).write_text(json.dumps(obj))
                return stamp
            stamp=set_age(47.99)
            old_ids={x["id_producto"] for x in first["ofertas_actuales_verificadas"]}
            unavailable={int(i[1:]) for i in old_ids}
            second=Session([],unavailable=unavailable)
            r=buscar.run(args(reanudar_amazon=base,salida=str(Path(d)/"next")),second)
            self.assertEqual(r["fecha_utc"],stamp)
            self.assertNotEqual(r["fecha_revision_utc"],stamp)
            self.assertTrue(second.calls)
            self.assertFalse(any("/s?" in u for u in second.calls))
            self.assertFalse(old_ids & {x["id_producto"] for x in r["ofertas_actuales_verificadas"]})
            set_age(48.01)
            third=Session([])
            with self.assertRaisesRegex(ValueError,"REANUDACION_NO_ACREDITADA"):
                buscar.run(args(reanudar_amazon=base),third)
            self.assertEqual(third.calls,[])


    def test_primary_features_are_scoped_and_can_verify_ports(self):
        html='<div id="feature-bullets"><ul><li><span>4 puertos USB-A 3.0</span></li></ul></div><div id="recommendations"><li>1 USB 3.0 y 3 USB 2.0</li></div>'
        features=compare.primary_features(html)
        self.assertEqual(features,["4 puertos USB-A 3.0"])
        row=buscar.assess(dict(nombre_ficha="Hub USB 3.0",precio_eur=9.0,stock=True,caracteristicas_ficha=features),15,
            profile="general",product_query="hub USB 3.0 4 puertos USB-A")
        self.assertTrue(row["oferta_actual_verificada"])
        row=buscar.assess(dict(nombre_ficha="Hub USB 3.0",precio_eur=9.0,stock=True,caracteristicas_ficha=["4 puertos USB-A 3.0","1 USB 3.0 y 3 USB 2.0"]),15,
            profile="general",product_query="hub USB 3.0 4 puertos USB-A")
        self.assertFalse(row["oferta_actual_verificada"])
    def test_readable_but_ambiguous_spec_does_not_open_browser(self):
        class Readable(Session):
            def get(self,url,timeout,allow_redirects=True):
                if "/s?" in url:
                    return super().get(url,timeout,allow_redirects)
                self.calls.append(url)
                return Response(url,'<title>Hub USB 3.0 de 4 puertos</title><span class="apex-pricetopay-value"><span class="a-offscreen">9,99€</span></span><div id="availability">En stock</div>')
        def fail(): raise AssertionError("Browser cannot add missing specifications")
        s=Readable([card(1,"Hub USB 3.0 de 4 puertos")+END])
        r=compare.run(args(producto="hub USB 3.0 4 puertos USB-A",visual_fallback=True),buscar,s,fail)
        self.assertEqual(len(s.calls),2)
        self.assertEqual(r["cobertura_comparacion"]["finalistas_verificados"],0)
        self.assertIn("NUMERO_PUERTOS_USB3_NO_VERIFICADO",r["ofertas"][0]["pendientes"])
    def test_default_five_finalists_replacement(self):
        a=args()
        del a.finalistas_amazon
        s=Session(self.pages(),unavailable=(1,3))
        r=buscar.run(a,s)
        c=r["cobertura_comparacion"]
        self.assertEqual(c["paginas_extraidas"],3)
        self.assertEqual(c["objetivo_finalistas"],5)
        self.assertEqual(c["finalistas_verificados"],5)
        self.assertEqual(c["fichas_intentadas"],7)
        self.assertTrue(c["comparacion_completa"])
    def test_cli_default_five_and_explicit_ten(self):
        from unittest.mock import patch
        import tempfile
        # The real CLI parser is tested without network by patching run.
        with tempfile.TemporaryDirectory() as d:
            for extra,target in [([],5),(["--finalistas-amazon","10"],10)]:
                with patch.object(buscar,"run",side_effect=RuntimeError("captured")) as fn:
                    with self.assertRaises(RuntimeError):
                        buscar.main(["--tienda","Amazon","--perfil","general","--producto",QUERY,"--salida",str(Path(d)/"result")]+extra)
                    self.assertEqual(fn.call_args.args[0].finalistas_amazon,target)
    def test_next_link_validation(self):
        u="https://www.amazon.es/s?"+urlencode({"k":QUERY})
        self.assertIsNotNone(compare.pagination(next_link(2),u,QUERY)[0])
        self.assertIsNone(compare.valid_next(u,"https://otro.example/s?page=2",QUERY))
        self.assertIsNone(compare.valid_next(u,"/s?k=otro&page=2",QUERY))
        self.assertIsNone(compare.pagination(next_link(3),u,QUERY)[0])
        self.assertEqual(compare.pagination(END,u,QUERY)[1],"ULTIMA_PAGINA_ACREDITADA")
    def test_catalogue_challenge_never_launches_browser_or_detail(self):
        s=Session(['<title>Robot Check</title>'])
        def fail(): raise AssertionError("Browser must not start")
        r=compare.run(args(visual_fallback=True),buscar,s,fail)
        self.assertEqual(len(s.calls),1)
        self.assertEqual(r["cobertura_comparacion"]["fin_catalogo"],"RESTRICCION")
    def test_visual_pagination_and_ten(self):
        s=Session(["<html>no cards</html>"])
        calls=[]
        class Browser:
            last_page_stats={"truncated":False,"read_errors":0}
            def search_page(self,url,q):
                n=int(parse_qs(urlsplit(url).query).get("page",["1"])[0])
                calls.append(("page",n))
                items=[dict(id_producto=f"B{i:09d}",nombre=f"Hub USB 3.0 4 puertos modelo {i}",url=f"https://www.amazon.es/dp/B{i:09d}",precio_indice_eur=9.0) for i in range(n*6-5,n*6+1)]
                nxt="https://www.amazon.es/s?"+urlencode({"k":QUERY,"page":2}) if n==1 else None
                return items,nxt,"SIGUIENTE" if nxt else "ULTIMA_PAGINA_ACREDITADA"
            def detail(self,url,title):
                calls.append(("detail",url))
                return dict(nombre_ficha=title,precio_eur=9.0,stock=True)
            def close_own_tab(self): return True
        r=compare.run(args(visual_fallback=True),buscar,s,Browser)
        self.assertEqual(r["cobertura_comparacion"]["paginas_extraidas"],2)
        self.assertEqual(r["cobertura_comparacion"]["finalistas_verificados"],10)
        self.assertTrue(r["cobertura_comparacion"]["comparacion_completa"])
        self.assertEqual(len(s.calls),1)
        self.assertEqual(len(calls),12)

if __name__=="__main__":
    unittest.main()
