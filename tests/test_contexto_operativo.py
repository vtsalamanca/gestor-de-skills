import pathlib,sys,unittest,tempfile,sqlite3,json
from contextlib import closing
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/"skills/bibliotecario-memoria/tools"))
import contexto_operativo as co
import knowledge_status as ks
class ContextoTests(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
  self.db=pathlib.Path(self.tmp.name)/"db.sqlite"
  with closing(sqlite3.connect(self.db)) as c,c:
   c.executescript("CREATE TABLE jobs(id TEXT PRIMARY KEY,revision INT);CREATE TABLE checkpoints(job_id TEXT,revision INT,content TEXT);")
   c.execute("INSERT INTO jobs VALUES ('one',2),('other',1)")
   for w,n,rows in [("one",1,[{"kind":"constraint","text":"Presupuesto cero"},{"kind":"next_action","text":"historia no vigente"}]),("one",2,[{"kind":"verified_result","text":"prueba aprobada"},{"kind":"next_action","text":"integrar siguiente modulo"},{"kind":"decision","text":"token: no-exportar"}]),("other",1,[{"kind":"constraint","text":"otro proyecto"}])]:
    c.execute("INSERT INTO checkpoints VALUES (?,?,?)",(w,n,json.dumps(rows)))
 def snap(self):return co.snapshot(self.db,"one",ks.pending)
 def test_scope(self):self.assertEqual({r["text"] for r in self.snap()["records"]},{"Presupuesto cero","prueba aprobada","integrar siguiente modulo","token: no-exportar"})
 def test_reference_only(self):
  p=co.compact(self.snap());self.assertTrue(all("text" not in r for r in p["records"]));self.assertTrue(p["requires_current_permission_check"])
 def test_redacted(self):
  p=co.compact(self.snap(),6000,True);self.assertEqual(p["redacted"],1);self.assertNotIn("no-exportar",json.dumps(p))
 def test_budget(self):
  p=co.compact(self.snap(),500,True);self.assertLessEqual(co.size(p),500);self.assertEqual(p["state"],"incomplete")
 def test_match(self):
  s=self.snap();e=co.handoff(co.compact(s),"chatgpt","codex")
  r=co.reconcile(e,self.snap(),"codex");self.assertEqual(r["state"],"recovery_required");self.assertFalse(r["permissions_transferred"])
  self.assertTrue(r["incomplete"])
  ks.transition(self.db,"one",1,1,"resolved",2,0,"fixture-review-history")
  s=self.snap();e=co.handoff(co.compact(s),"chatgpt","codex")
  self.assertEqual(co.reconcile(e,s,"codex")["state"],"references_match")
 def test_tamper(self):
  s=self.snap();e=co.handoff(co.compact(s),"chatgpt","codex");e["body"]["sender"]="goose"
  with self.assertRaises(ValueError):co.reconcile(e,s,"codex")
 def test_missing_essential(self):
  s=self.snap();p=co.compact(s);p["records"]=p["records"][1:];e=co.handoff(p,"chatgpt","codex")
  self.assertEqual(co.reconcile(e,s,"codex")["state"],"recovery_required")
 def test_stale(self):
  s=self.snap();e=co.handoff(co.compact(s),"chatgpt","codex")
  with closing(sqlite3.connect(self.db)) as c,c:c.execute("UPDATE jobs SET revision=3 WHERE id='one'")
  self.assertTrue(co.reconcile(e,self.snap(),"codex")["stale"])
 def test_extra_content(self):
  p=co.compact(self.snap());p["private"]="extra"
  with self.assertRaises(ValueError):co.handoff(p,"chatgpt","codex")
 def test_unknown(self):
  with self.assertRaises(ValueError):co.snapshot(self.db,"missing",ks.pending)
 def test_snapshot_race(self):
  n=0
  def changing(*a,**kw):
   nonlocal n
   n+=1;v=ks.pending(*a,**kw);v["historical_unreviewed_count"]+=n;return v
  with self.assertRaises(ValueError):co.snapshot(self.db,"one",changing)
 def test_wrong_destination(self):
  s=self.snap();e=co.handoff(co.compact(s),"chatgpt","codex")
  with self.assertRaises(ValueError):co.reconcile(e,s,"goose")
if __name__=="__main__":unittest.main()

class PreviewTests(unittest.TestCase):
 def test_explicit_header(self):
  t='Título: Prueba\nSubtítulo: Lectura\nResumen: Resultado comprobado\n\nDetalle reservado'
  self.assertEqual(co.headings(t)['title'],'Prueba')
  self.assertIsNone(co.headings('Histórico sin formato'))
  self.assertIsNone(co.headings(t.replace('Lectura','token: ficticio')))
  self.assertIsNone(co.headings(t.replace('Prueba','x'*81)))
 def test_preview_budget_and_no_detail(self):
  t='Título: Prueba\nSubtítulo: Lectura\nResumen: Verificado\n\nDetalle reservado'
  r=dict(revision=1,ordinal=0,kind='verified_result',sha256='a'*64,text=t)
  s=dict(work='x',revision=1,records=[r],pending_truncated=False,historical_unreviewed=0)
  p=co.preview(s,2000)
  self.assertEqual(p['state'],'orientation_only')
  self.assertEqual(p['records'][0]['heading']['title'],'Prueba')
  self.assertNotIn('Detalle reservado',json.dumps(p))
  self.assertLessEqual(co.size(co.preview(s,500)),500)
  with self.assertRaises(ValueError):co.handoff(p,'chatgpt','codex')
  self.assertEqual(s['records'][0]['text'],t)
