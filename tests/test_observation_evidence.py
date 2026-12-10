"""Observation dates and declared external purposes are not proof of activation."""
import hashlib,json,unittest
from unittest.mock import patch
import test_client_skill_catalog as fixtures
import recuperacion_capacidades as rc
import catalog_mcp_readonly as adapter

class ObservationEvidenceTests(unittest.TestCase):
    setUp=fixtures.ClientSkillIndexTests.setUp
    manual=fixtures.ClientSkillIndexTests.manual
    snapshot=fixtures.ClientSkillIndexTests.snapshot
    query=fixtures.ClientSkillIndexTests.query
    def test_retained_project_and_external_classification(self):
        uri="skill://user/"+"a"*32+"/project/SKILL.md"
        ext="skills://plugins/fixture/template"
        desc="Reusable template for reports"
        d={"scope":"single_client_observation","observed_at":"2026-12-10","skills":[
            {"uri":uri,"description":"Previous personal manual","observed_at":"2026-12-09","announced":False},
            {"uri":ext,"description":desc,"declared_function":{"type":"artifact_template","description_sha256":hashlib.sha256(desc.encode()).hexdigest()}}]}
        self.path.write_text(json.dumps(d))
        with patch("pathlib.Path.home",return_value=self.home):
            a=adapter.search({"query":uri,"kind":"manual","limit":1})
            b=adapter.search({"query":ext,"kind":"manual","limit":1})
        self.assertEqual(a["client_catalog"]["observed_count"],1)
        self.assertEqual(a["client_catalog"]["retained_count"],1)
        self.assertEqual(a["client_catalog"]["indexed_count"],2)
        self.assertFalse(a["results"][0]["client_announced"])
        self.assertEqual(a["results"][0]["observed_at"],"2026-12-09")
        self.assertEqual(a["results"][0]["functional_type"],"unclassified_manual")
        self.assertEqual(b["results"][0]["functional_type"],"artifact_template")
        self.assertEqual(b["results"][0]["functional_basis"],"advertised_description")
        self.assertFalse(b["results"][0]["authorization_granted"])
        self.assertEqual(b["functional_counts"]["artifact_template"],1)
    def test_invalid_claims_rejected_atomically(self):
        uri="skills://plugins/fixture/template"
        desc="Reusable template"
        for extra in (
            {"observed_at":"2026-12-08","announced":True},
            {"observed_at":"2026-12-11","announced":False},
            {"observed_at":"2026-02-31","announced":False},
            {"declared_function":{"type":"artifact_template","description_sha256":"a"*64}},
            {"declared_function":{"type":"project_manual","description_sha256":hashlib.sha256(desc.encode()).hexdigest()}}):
            self.path.write_text(json.dumps({"scope":"single_client_observation","observed_at":"2026-12-10","skills":[{"uri":uri,"description":desc,**extra}]}))
            rows=[]
            with self.assertRaises(ValueError):rc.merge_client_skills(rows,self.path)
            self.assertEqual(rows,[])
