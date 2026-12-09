import pathlib
import sys
import unittest
from unittest.mock import patch

ROOT=pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"skills/bibliotecario-memoria/tools"))
import catalog_mcp_readonly as m


def section():
    return {"results":[{"kind":"tool","id":"lab-connect","title":"LAB-CONNECT",
                        "ref":"catalog.md:1","summary":"private description",
                        "command":"never return this", "live_verified":True}],
            "scope":"tool","candidate_count":1}


def result():
    return {"manuals":section(),"tools":section(),"coverage":{"catalog":{"status":"read","entries":1}},
            "counts":{"manual":1,"tool":1},"sources":{},"complete_selected_sources":True}


class FakeComposer:
    ready=True
    def dispatch(self,message):
        return {"jsonrpc":"2.0","id":message.get("id"),"result":{"tools":[]}}


class CatalogMcpTests(unittest.TestCase):
    def test_strict_schema_and_invalid_inputs(self):
        d=m.declaration()
        self.assertTrue(d["annotations"]["readOnlyHint"])
        self.assertFalse(d["inputSchema"]["additionalProperties"])
        with patch.object(m,"catalog_query") as query:
            for args in (None, {}, {"query":"x","command":"ls"}, {"query":"x","limit":True},
                         {"query":"x","limit":6},{"query":"x","kind":"unknown"},
                         {"query":"x","kind":"manual","source":"mcp_inventory"},
                         {"query":"x","kind":"manual","group":"host"},
                         {"query":"x","source":None},{"query":"x"*201},{"query":"x\ny"}):
                with self.subTest(args=args), self.assertRaises(ValueError):
                    m.search(args)
            query.assert_not_called()

    def test_bounded_projection_and_no_authority(self):
        with patch.object(m,"catalog_query",return_value=result()) as query:
            out=m.search({"query":"LocalSend","limit":1})
        query.assert_called_once_with("LocalSend","all",1,None,None)
        self.assertFalse(out["authorization_granted"])
        self.assertEqual(out["execution"],"disabled")
        row=out["tools"]["results"][0]
        self.assertNotIn("summary",row)
        self.assertNotIn("command",row)
        self.assertFalse(row["live_verified"])
        self.assertEqual(row["ref"],"catalog.md:1")

    def test_composition_and_ready_guard(self):
        c=m.attach(FakeComposer())
        request={"jsonrpc":"2.0","id":1,"method":"tools/list"}
        self.assertEqual(c.dispatch(request)["result"]["tools"][0]["name"],m.NAME)
        request.update(method="tools/call",params={"name":m.NAME,"arguments":{"query":"x"}})
        with patch.object(m,"catalog_query",return_value=result()) as query:
            self.assertFalse(c.dispatch(request)["result"]["isError"])
            c.ready=False
            self.assertTrue(c.dispatch(request)["result"]["isError"])
            query.assert_called_once()
        request["params"]["name"]="other"
        self.assertEqual(c.dispatch(request)["result"],{"tools":[]})

    def test_canonical_metadata_without_private_catalog(self):
        from recuperacion_capacidades import catalog_rows, discover_catalog
        rows,_=catalog_rows(ROOT/"skills",None)
        section=discover_catalog("LocalSend",rows,"manual",source="canonical_skill")
        actual={**section,"coverage":{"canonical_skill":{"status":"read","entries":len(rows)}},
                "counts":{"manual":len(rows),"tool":0},"sources":{},
                "complete_selected_sources":True}
        with patch.object(m,"catalog_query",return_value=actual):
            r=m.search({"query":"LocalSend","kind":"manual","source":"canonical_skill"})
        self.assertEqual(r["results"][0]["id"],"conectividad-local")
        self.assertFalse(r["results"][0]["live_verified"])
