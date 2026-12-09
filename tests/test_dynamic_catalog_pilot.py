"""Offline candidate tests; no dispatch, private inventory or real arguments."""
import pathlib
import sys
import unittest
ROOT=pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"skills/bibliotecario-memoria/tools"))
import catalog_mcp_readonly as m

def descriptor(name,description="Reviewed read-only diagnostics."):
    return {"name":name,"description":description,
            "inputSchema":{"type":"object","properties":{},"additionalProperties":False},
            "annotations":{"readOnlyHint":True,"destructiveHint":False,"openWorldHint":False}}

HEALTH="debian_host_connection_health"
UPTIME="debian_host_uptime_reviewed"
WRITE="write_file"
class DynamicPilotTests(unittest.TestCase):
    def setUp(self):
        self.tools=[descriptor(HEALTH),descriptor(UPTIME),descriptor(WRITE)]
        self.policy={HEALTH:m.descriptor_digest(self.tools[0]),UPTIME:m.descriptor_digest(self.tools[1])}
    def test_exact_lookup_and_full_contract(self):
        found=m.dynamic_search(HEALTH,self.tools,self.policy,limit=1,complete=True)
        self.assertEqual(found["results"][0]["name"],HEALTH)
        self.assertFalse(found["authorization_granted"])
        ref=found["results"][0]["descriptor_sha256"]
        result=m.dynamic_contract(HEALTH,ref,self.tools,self.policy,complete=True)
        self.assertEqual(result["descriptor"],self.tools[0])
        self.assertFalse(result["execution_enabled"])
    def test_changed_descriptor_excluded_even_same_name(self):
        self.tools[0]["description"]="Changed description"
        found=m.dynamic_search(HEALTH,self.tools,self.policy,complete=True)
        self.assertEqual(found["review_required"],[HEALTH])
        self.assertNotIn(HEALTH,[x["name"] for x in found["results"]])
        with self.assertRaises(ValueError):
            m.dynamic_contract(HEALTH,self.policy[HEALTH],self.tools,self.policy,complete=True)
    def test_write_never_in_scope_even_if_declared_readonly(self):
        with self.assertRaises(ValueError):
            m.dynamic_search(WRITE,self.tools,{WRITE:m.descriptor_digest(self.tools[2])},complete=True)
        with self.assertRaises(ValueError):
            m.dynamic_contract(WRITE,m.descriptor_digest(self.tools[2]),self.tools,self.policy,complete=True)
    def test_require_complete_catalog_and_unique_names(self):
        for tools,complete in ((self.tools,False),(self.tools+[self.tools[0]],True)):
            with self.assertRaises(ValueError):
                m.dynamic_search("salud",tools,self.policy,complete=complete)
    def test_missing_and_annotation_change(self):
        r=m.dynamic_search("salud",self.tools[1:],self.policy,complete=True)
        self.assertEqual(r["review_required"],[HEALTH])
        self.tools[0]["annotations"]["readOnlyHint"]=False
        self.policy[HEALTH]=m.descriptor_digest(self.tools[0])
        self.assertEqual(m.dynamic_search("salud",self.tools,self.policy,complete=True)["review_required"],[HEALTH])
    def test_wrong_hash_and_unknown_name(self):
        for name,digest in ((HEALTH,"0"*64),("unknown_tool","0"*64)):
            with self.assertRaises(ValueError):
                m.dynamic_contract(name,digest,self.tools,self.policy,complete=True)
    def test_kernel_is_not_attached_or_dispatchable(self):
        declarations=m.dynamic_declarations()
        self.assertEqual(len(declarations),2)
        self.assertTrue(all(x["annotations"]["readOnlyHint"] for x in declarations))
        self.assertFalse(any("execute" in x["name"] for x in declarations))
        class Composer:
            ready=True
            def dispatch(self,message):
                return {"jsonrpc":"2.0","id":message.get("id"),"result":{"tools":[]}}
        c=m.attach(Composer())
        r=c.dispatch({"jsonrpc":"2.0","id":1,"method":"tools/list"})
        self.assertEqual([x["name"] for x in r["result"]["tools"]],[m.NAME])
        # Pilot methods never route a call through to a real tool.
        self.assertNotIn("pilot_discover_readonly",[x["name"] for x in r["result"]["tools"]])
    def test_returned_contract_is_independent_copy(self):
        r=m.dynamic_contract(HEALTH,self.policy[HEALTH],self.tools,self.policy,complete=True)
        r["descriptor"]["inputSchema"]["additionalProperties"]=True
        self.assertFalse(self.tools[0]["inputSchema"]["additionalProperties"])
    def test_changed_input_schema_requires_review(self):
        self.tools[0]["inputSchema"]["properties"]["new"]={"type":"string"}
        self.assertEqual(m.dynamic_search(HEALTH,self.tools,self.policy,complete=True)["review_required"],[HEALTH])
    def test_schema_not_closed_or_annotation_not_explicit(self):
        for field in ("annotations","inputSchema"):
            t=descriptor(HEALTH)
            del t[field]
            out=m.dynamic_search(HEALTH,[t],{HEALTH:m.descriptor_digest(t)},complete=True)
            self.assertEqual(out["review_required"],[HEALTH])
            self.assertEqual(out["results"],[])
    def test_strict_query_and_no_fallback(self):
        for q in ("","x\ny","x"*201):
            with self.assertRaises(ValueError):
                m.dynamic_search(q,self.tools,self.policy,complete=True)
        self.assertEqual(m.dynamic_search("xyzzyflorb",self.tools,self.policy,complete=True)["results"],[])
