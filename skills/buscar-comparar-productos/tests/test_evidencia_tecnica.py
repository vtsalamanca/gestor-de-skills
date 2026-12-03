import json
import sys
import unittest
from pathlib import Path
from types import SimpleNamespace
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"tools"))
import buscar
import evidencia_tecnica as e
import amazon_comparar as a

class EvidenceTests(unittest.TestCase):
    def obs(self,identity="Marca X1 ES",result="cumple",kind="fabricante",attribute="receptor compartido",url="https://example.com/x1"):
        return dict(identidad=identity,resultado=result,tipo=kind,atributo=attribute,url=url,
                    evidencia="Un receptor para ambos dispositivos",consultado_utc="2026-12-03T22:00:00+00:00")
    def test_scoped_table_bullets_and_recommendations(self):
        html='<div id="feature-bullets"><ul><li>Puerto USB-A 3.0</li></ul></div><div id="productDetails_techSpec_section_1"><table><tr><th>Conexiones</th><td>4 puertos USB-A 3.0</td></tr></table><div class="related-products"><p>16 USB-C</p></div><p style="display:none">1000 W</p><script>hidden=true</script></div><p>Otro producto</p>'
        lines=e.extract(html,"Modelo")["caracteristicas_ficha"]
        self.assertIn("Conexiones 4 puertos USB-A 3.0",lines)
        self.assertIn("Puerto USB-A 3.0",lines)
        self.assertFalse(any("16 USB-C" in x or "1000 W" in x or "hidden" in x or "Otro" in x for x in lines))
    def test_structured_data_exact_selected_variant(self):
        x={"@type":"Product","name":"Modelo ES","mpn":"M-ES","brand":{"name":"Marca"},"additionalProperty":[{"name":"Receptor","value":"1 para ambos"}]}
        y={"@type":"Product","name":"Modelo US","mpn":"M-US","description":"No tiene Ñ"}
        html='<script type="application/ld+json">'+json.dumps([x,y])+'</script>'
        out=e.extract(html,"Modelo ES")
        self.assertEqual(out["identidad_tecnica"]["mpn"],"M-ES")
        self.assertEqual(out["caracteristicas_ficha"],["Receptor: 1 para ambos"])
        self.assertFalse(e.extract(html,None)["identidad_tecnica"])
    def test_ambiguous_duplicate_product_no_merge(self):
        x={"@type":"Product","name":"Modelo ES","mpn":"X","description":"dato X"}
        y=dict(x,mpn="Y",description="dato Y")
        out=e.extract('<script type="application/ld+json">'+json.dumps([x,y])+'</script>',"Modelo ES")
        self.assertEqual(out["identidad_tecnica"],{})
        self.assertEqual(out["caracteristicas_ficha"],[])
    def test_exact_identity_and_conflict(self):
        k="receptor compartido"
        different=self.obs(identity="Marca X1 US",result="incumple")
        v=e.reconcile([k],[self.obs(),different],"Marca X1 ES")[k]
        self.assertEqual(v["estado"],"CUMPLE")
        self.assertEqual(len(v["fuentes"]),1)
        v=e.reconcile([k],[self.obs(),self.obs(result="incumple",kind="tienda")],"Marca X1 ES")[k]
        self.assertEqual(v["estado"],"CONFLICTO")
    def test_secondary_source_alone_not_certification(self):
        k="receptor compartido"
        v=e.reconcile([k],[self.obs(kind="distribuidor_especializado"),self.obs(url="http://example.com")],"Marca X1 ES")[k]
        self.assertEqual(v["estado"],"PENDIENTE")
        self.assertEqual(len(v["fuentes"]),1)
    def test_missing_merchant_stock_not_repaired_by_manufacturer(self):
        u="https://www.amazon.es/dp/B000000001"
        row={"url":u,"nombre":"Marca X1 ES","stock":None,"precio_eur":None,"estado":"CANDIDATO_PENDIENTE","pendientes":["REQUISITO_NO_VERIFICADO:receptor compartido"],"oferta_actual_verificada":False}
        report={"ofertas":[row],"contraste_tecnico_pendiente":e.review_tasks([row])}
        data=[{"url_tienda":u,"identidad":"Marca X1 ES","identidad_comprobada":True,"base_identidad":"Modelo exacto español",
               "atributos":["receptor compartido"],"fuentes":[self.obs()]}]
        out=e.revise_report(report,data)
        self.assertEqual(out["ofertas"],report["ofertas"])
        self.assertIsNone(out["revision_tecnica_externa"][0]["stock_tienda_observado"])
        self.assertFalse(out["revision_tecnica_externa"][0]["oferta_original_verificada"])
        self.assertTrue(out["revision_tecnica_externa"][0]["requiere_validacion_final"])
    def test_mixed_ports_detail(self):
        q="hub USB 3.0 4 puertos USB-A"
        self.assertIs(buscar.hub_usb3_ports_match(q,"3 puertos USB 2.0 y 1 puerto USB 3.0"),False)
        self.assertIs(buscar.hub_usb3_ports_match(q,"2*USB 2.0 Ports+3.0 Port+Type-C Power/Data Port"),None)
    def test_shared_preselection_all_shops(self):
        args=SimpleNamespace(producto="impresora láser",perfil="general",presupuesto=170,debe_contener=["wifi","dúplex"])
        for shop in ("Amazon","El Corte Inglés","MediaMarkt","PcComponentes","Fnac"):
            poor={"tienda":shop,"nombre":"Impresora láser USB","url":"https://example.com/1","precio_indice_eur":40}
            good=dict(poor,nombre="Impresora láser wifi dúplex",url="https://example.com/2",precio_indice_eur=150)
            self.assertLess(buscar.selection_rank(good,args),buscar.selection_rank(poor,args))
    def test_rating_sample_size_and_price_band(self):
        good={"nombre":"Impresora wifi","url":"https://example.com/1","precio_indice_eur":102,"valoracion_indice":4.6,"opiniones_indice":200}
        weak=dict(good,url="https://example.com/2",precio_indice_eur=101,valoracion_indice=5,opiniones_indice=1)
        self.assertGreater(e.opinion_score(good),e.opinion_score(weak))
        self.assertLess(a.rank_candidate(good,"impresora",200,buscar,["wifi"]),a.rank_candidate(weak,"impresora",200,buscar,["wifi"]))
if __name__=="__main__":unittest.main()
