"""Behavioral tests for context lifecycle, with isolated synthetic inputs."""
from contextlib import closing
import copy
import json
import pathlib
import sqlite3
import sys
import tempfile
import unittest

ROOT=pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"skills/bibliotecario-memoria/tools"))
import ciclo_vida_contexto as c
from contexto_operativo import digest, size, snapshot
from knowledge_status import pending

def record(n,kind,text,ordinal=0):
    return dict(revision=n,ordinal=ordinal,kind=kind,text=text,
                sha256=digest(dict(kind=kind,text=text)))

def snap(*records):
    return dict(work="fixture",revision=max(r["revision"] for r in records),
                records=list(records),pending_truncated=False,historical_unreviewed=0)

def review(s,a,b):
    return dict(work=s["work"],revision=s["revision"],
                retire=[dict(source=c.ref(a),replacement=c.ref(b))])

NOW="2026-12-04T00:00:00+00:00"
def entry(kind,at="2026-08-01T00:00:00+00:00",**kw):
    d=dict(id="fixture",last_activity=at,**{"class":kind},hold=False)
    d.update(kw);return d

class ContextTests(unittest.TestCase):
    def test_exact_duplicate_only(self):
        s=snap(record(1,"constraint","Presupuesto cero"),record(2,"constraint","Presupuesto cero"),
               record(3,"constraint","Presupuesto de un euro"),record(4,"open","Prueba pendiente"))
        p=c.active(s)
        self.assertEqual(p["exact_duplicates"],1)
        self.assertEqual(p["required_count"],3)
        self.assertEqual(p["required_missing"],0)
        self.assertEqual({r["text"] for r in p["records"]},{"Presupuesto cero","Presupuesto de un euro","Prueba pendiente"})
        self.assertFalse(p["authorization_granted"])

    def test_archive_not_active(self):
        s=snap(record(1,"verified_result","Antigua evidencia"),
               record(2,"failure","Antiguo error"),
               record(3,"verified_result","Resultado de hoy"))
        p=c.active(s)
        self.assertEqual(p["archive_count"],2)
        self.assertEqual(len(p["records"]),1)
        self.assertNotIn("Antigua evidencia",json.dumps(p))
        self.assertEqual(p["state"],"ready_for_review")

    def test_budget_and_page(self):
        s=snap(*[record(i,"constraint",f"Condicion {i} "+"x"*160) for i in range(1,21)])
        p=c.active(s,1000)
        self.assertLessEqual(size(p),1000)
        self.assertGreater(p["required_missing"],0)
        self.assertEqual(p["state"],"incomplete")
        seen=[];offset=0
        while offset is not None:
            page=c.essential_page(s,offset,3)
            seen.extend(page["records"])
            offset=page["next_offset"]
        self.assertEqual(len(seen),20)
        self.assertEqual(len({(r["revision"],r["ordinal"]) for r in seen}),20)

    def test_current_phase_first(self):
        rs=[record(i,"constraint",f"Condicion {i} "+"x"*180) for i in range(1,21)]
        rs.extend([record(21,"open","Pendiente actual"),record(22,"verified_result","Resultado actual")])
        p=c.active(snap(*rs),1000)
        self.assertEqual(p["records"][0]["kind"],"open")
        self.assertEqual(p["records"][1]["kind"],"verified_result")
        self.assertEqual(p["state"],"incomplete")

    def test_explicit_replacement(self):
        a,b=record(1,"constraint","Temporal A"),record(2,"constraint","Nueva B")
        s=snap(a,b)
        original=copy.deepcopy(s)
        p=c.active(s,reviews=review(s,a,b))
        self.assertEqual(p["required_count"],1)
        self.assertEqual(p["records"][0]["text"],"Nueva B")
        self.assertEqual(s,original)
        self.assertFalse(p["authorization_granted"])

    def test_stale_wrong_hash_scope_and_pending(self):
        a,b=record(1,"constraint","Temporal"),record(2,"constraint","Actual")
        s=snap(a,b)
        for mutation in ("revision","scope","hash"):
            r=review(s,a,b)
            if mutation=="revision":r["revision"]=1
            if mutation=="scope":r["work"]="other"
            if mutation=="hash":r["retire"][0]["source"]["sha256"]="0"*64
            with self.assertRaises(ValueError):c.active(s,reviews=r)
        p=record(1,"open","Trabajo pendiente")
        with self.assertRaises(ValueError):c.active(snap(p,b),reviews=review(snap(p,b),p,b))

    def test_replacement_chain_rejected(self):
        a,b,d=record(1,"constraint","A"),record(2,"constraint","B"),record(3,"constraint","C")
        s=snap(a,b,d)
        r=review(s,a,b);r["retire"].append(dict(source=c.ref(b),replacement=c.ref(d)))
        with self.assertRaises(ValueError):c.active(s,reviews=r)

    def test_redacted_essential_incomplete(self):
        s=snap(record(1,"constraint","token: secreto-ficticio"))
        p=c.active(s)
        self.assertEqual(p["required_missing"],1)
        self.assertEqual(p["state"],"incomplete")
        self.assertNotIn("secreto-ficticio",json.dumps(p))

    def test_pending_uncertainty(self):
        s=snap(record(1,"decision","Una decision"))
        for key in ("pending_truncated","historical_unreviewed"):
            t=copy.deepcopy(s);t[key]=True
            self.assertEqual(c.active(t)["state"],"incomplete")

    def test_exact_detail_and_redaction(self):
        a,b=record(1,"constraint","Condicion"),record(2,"constraint","token: ficticio")
        s=snap(a,b)
        self.assertEqual(c.record_detail(s,1,0,a["sha256"])["record"]["text"],"Condicion")
        self.assertEqual(c.record_detail(s,2,0,b["sha256"])["state"],"local_review_required")
        with self.assertRaises(ValueError):c.record_detail(s,1,0,b["sha256"])

    def test_explicit_header_only(self):
        s=snap(record(1,"verified_result","Título: Prueba\nSubtítulo: Resultado\nResumen: Comprobado\n\nDetalle reservado"))
        p=c.active(s)
        self.assertEqual(p["records"][0]["heading"]["summary"],"Comprobado")
        self.assertNotIn("Detalle reservado",json.dumps(p))

    def test_canonical_pending_not_reopened(self):
        with tempfile.TemporaryDirectory() as d:
            db=pathlib.Path(d)/"fixture.sqlite"
            with closing(sqlite3.connect(db)) as conn, conn:
                conn.executescript("CREATE TABLE jobs(id TEXT PRIMARY KEY,revision INT); CREATE TABLE checkpoints(job_id TEXT,revision INT,content TEXT);")
                conn.execute("INSERT INTO jobs VALUES ('fixture',2)")
                conn.execute("INSERT INTO checkpoints VALUES ('fixture',1,?)",(json.dumps([dict(kind="next_action",text="Antes pendiente")]),))
                conn.execute("INSERT INTO checkpoints VALUES ('fixture',2,?)",(json.dumps([dict(kind="verified_result",text="Terminado")]),))
            s=snapshot(db,"fixture",pending)
            p=c.active(s)
            self.assertNotIn("Antes pendiente",json.dumps(p))
            self.assertFalse(any(r["kind"]=="open" for r in p["records"]))

class RetentionTests(unittest.TestCase):
    def test_preserve_knowledge_hold_and_unknown(self):
        for kind in ("knowledge","protected"):
            self.assertEqual(c.retention(entry(kind),NOW)["state"],"keep")
        self.assertEqual(c.retention(entry("experience",hold=True),NOW)["state"],"keep")
        self.assertEqual(c.retention(entry("unclassified"),NOW)["state"],"review")

    def test_age_thresholds(self):
        cases=[("purchase_catalog","2026-12-03T00:00:00+00:00","keep"),
               ("purchase_catalog","2026-12-02T00:00:00+00:00","exclude_stale_from_active"),
               ("temporary","2026-11-27T00:00:00+00:00","review"),
               ("experience","2026-11-04T00:00:00+00:00","review"),
               ("sensitive_knowledge","2026-05-01T00:00:00+00:00","verify_freshness")]
        for kind,at,expected in cases:
            self.assertEqual(c.retention(entry(kind,at),NOW)["state"],expected)

    def test_removal_requires_all_evidence(self):
        e=entry("experience",reviewed=True,no_dependencies=True,closed=True,no_unique_evidence=True,value="none")
        self.assertEqual(c.retention(e,NOW)["state"],"propose_removal_review")
        for key in ("reviewed","no_dependencies","closed","no_unique_evidence","value"):
            other=dict(e);del other[key]
            self.assertEqual(c.retention(other,NOW)["state"],"review")
        self.assertFalse(c.retention(e,NOW)["deletion_authorized"])

    def test_redundant_requires_verified_replacement(self):
        e=entry("redundant",reviewed=True,no_dependencies=True,closed=True,no_unique_evidence=True,value="none")
        self.assertEqual(c.retention(e,NOW)["state"],"review")
        e["replacement_verified"]=True
        e["replacement_at"]="2026-12-01T00:00:00+00:00"
        self.assertEqual(c.retention(e,NOW)["state"],"review")
        e["replacement_at"]="2026-08-01T00:00:00+00:00"
        self.assertEqual(c.retention(e,NOW)["state"],"propose_removal_review")

    def test_source_expiry_and_actual_verification(self):
        e=entry("volatile",expires_at="2026-12-05T00:00:00+00:00")
        self.assertEqual(c.retention(e,NOW)["state"],"keep")
        e["expires_at"]="2026-12-01T00:00:00+00:00"
        self.assertEqual(c.retention(e,NOW)["state"],"exclude_stale_from_active")
        k=entry("sensitive_knowledge",last_verified_at="2026-12-03T00:00:00+00:00")
        self.assertEqual(c.retention(k,NOW)["state"],"keep")
        k["environment_changed"]=True
        self.assertEqual(c.retention(k,NOW)["state"],"verify_freshness")
    def test_temporary_must_be_reproducible(self):
        e=entry("temporary",reviewed=True,no_dependencies=True,closed=True,no_unique_evidence=True,value="none")
        self.assertEqual(c.retention(e,NOW)["state"],"review")
        e["reproducible"]=True
        self.assertEqual(c.retention(e,NOW)["state"],"propose_removal_review")

    def test_invalid_times(self):
        for at in ("2027-01-01T00:00:00+00:00","2026-08-01T00:00:00"):
            with self.assertRaises(ValueError):c.retention(entry("experience",at),NOW)

    def test_actual_db_readonly_fixture(self):
        with tempfile.TemporaryDirectory() as d:
            p=pathlib.Path(d)/"fixture.sqlite"
            with closing(sqlite3.connect(p)) as conn, conn:
                conn.executescript("CREATE TABLE jobs(id TEXT,status TEXT); CREATE TABLE memories(id TEXT,job_id TEXT,last_activity TEXT,consolidated INT,content TEXT);")
                conn.execute("INSERT INTO jobs VALUES ('j','closed')")
                conn.execute("INSERT INTO memories VALUES ('m','j','2026-08-01T00:00:00+00:00',1,'private payload')")
            before=p.read_bytes();r=c.retention_inventory(p,NOW)
            self.assertEqual(r["deletions_performed"],0)
            self.assertEqual(r["items"][0]["state"],"review")
            self.assertEqual(p.read_bytes(),before)
            self.assertNotIn("private payload",json.dumps(r))

class CatalogTests(unittest.TestCase):
    def test_pagination_all_skills(self):
        root=ROOT/"skills";items=[];offset=0
        while offset is not None:
            p=c.catalog(root,offset,3)
            items.extend(p["items"]);offset=p["next_offset"]
        self.assertEqual(len(items),len(list(root.glob("*/SKILL.md"))))
        self.assertEqual(len(items),len({i["id"] for i in items}))
        self.assertTrue(all(not x["installed_verified"] and len(x["summary"])<=300 for x in items))

    def test_reference_headers_and_missing(self):
        p=c.reference_catalog(ROOT/"skills","bibliotecario-memoria",0,20)
        self.assertTrue(any(x["heading_complete"] and "ciclo-vida-contexto.md" in x["manual"] for x in p["items"]))
        with self.assertRaises(ValueError):c.reference_catalog(ROOT/"skills","../other")

if __name__=="__main__":unittest.main()
