"""Regresión sin acceder a proyectos o bases personales."""
import importlib.util
import json
from pathlib import Path
import sqlite3
from contextlib import closing
import tempfile
import unittest

MODULE=Path(__file__).resolve().parents[1]/'skills/bibliotecario-memoria/tools/knowledge_status.py'
spec=importlib.util.spec_from_file_location('knowledge_test',MODULE)
m=importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)

class TestKnowledgeStatus(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory()
  self.db=Path(self.tmp.name)/'data.db'
  with closing(sqlite3.connect(self.db)) as c:
   c.executescript("""CREATE TABLE jobs(id TEXT PRIMARY KEY, revision INT);
   CREATE TABLE checkpoints(job_id TEXT, revision INT,content TEXT);""")
   c.execute("INSERT INTO jobs VALUES ('w',4)")
   c.executemany("INSERT INTO checkpoints VALUES ('w',?,?)",[
    (2,json.dumps([{"kind":"next_action","text":"Probar FTS5"}])),
    (3,json.dumps([{"kind":"verified_result","text":"FTS5 ejecutado"}])),
    (4,json.dumps([{"kind":"next_action","text":"Homologar Firefox"},{"kind":"failure","text":"Todavía bloqueado"}]))])
   c.commit()
 def tearDown(self):self.tmp.cleanup()
 def test_legacy_read_no_schema_mutation(self):
  self.assertEqual(m.pending(self.db,'w')['open_count'],1)
  self.assertEqual(m.pending(self.db,'w')['historical_unreviewed_count'],1)
  with closing(sqlite3.connect(self.db)) as c:self.assertFalse(c.execute("select name from sqlite_master where name='knowledge_action_status'").fetchone())
 def test_proven_close_idempotent(self):
  op='cerrar-fts5-fixture'
  self.assertEqual(m.transition(self.db,'w',2,0,'resolved',3,0,op)['status'],'saved')
  self.assertEqual(m.transition(self.db,'w',2,0,'resolved',3,0,op)['status'],'duplicate')
  p=m.pending(self.db,'w')
  self.assertEqual(p['open_count'],1)
  self.assertIn('Homologar',p['pending_actions'][0]['text'])
 def test_no_proof_wrong_kind_or_early(self):
  with self.assertRaises(ValueError):m.transition(self.db,'w',2,0,'resolved',2,0,'bad-wrong-kind')
  with self.assertRaises(ValueError):m.transition(self.db,'w',2,0,'resolved',1,0,'bad-early')
  self.assertEqual(m.pending(self.db,'w')['open_count'],1)
  self.assertEqual(m.pending(self.db,'w')['historical_unreviewed_count'],1)
 def test_conflicting_operation_and_terminal(self):
  op='cerrar-probado'
  m.transition(self.db,'w',2,0,'resolved',3,0,op)
  with self.assertRaises(ValueError):m.transition(self.db,'w',2,0,'blocked',4,1,op)
  with self.assertRaises(ValueError):m.transition(self.db,'w',2,0,'blocked',4,1,'otro-op')
 def test_supersedes_with_new_action_only(self):
  with self.assertRaises(ValueError):
   m.transition(self.db,'w',2,0,'superseded',2,0,'no-self-supersedes')
  with self.assertRaises(ValueError):
   m.transition(self.db,'w',2,0,'superseded',3,0,'bad-supersedes')
  result=m.transition(self.db,'w',2,0,'superseded',4,0,'reemplazo-justificado')
  self.assertEqual(result['status'],'saved')
  self.assertEqual(m.pending(self.db,'w')['historical_unreviewed_count'],0)
 def test_blocked_is_not_resolved(self):
  m.transition(self.db,'w',4,0,'blocked',4,1,'incidencia-firefox')
  p=m.pending(self.db,'w')
  self.assertEqual(p['blocked_count'],1)
  self.assertEqual(p['open_count'],0)
 def test_pages_no_writes(self):
  with closing(sqlite3.connect(self.db)) as c:
   c.executescript("ALTER TABLE jobs ADD COLUMN title TEXT; ALTER TABLE jobs ADD COLUMN status TEXT; UPDATE jobs SET title='Fixture',status='active'; INSERT INTO jobs VALUES ('z',0,'Empty','closed');")
   c.commit()
  before=self.db.read_bytes()
  a=m.overview(self.db,1,0)
  b=m.overview(self.db,1,a['next_offset'])
  self.assertEqual(a['total_jobs'],2)
  self.assertEqual(a['jobs'][0]['pending']['open_count'],1)
  self.assertEqual(b['jobs'][0]['pending']['open_count'],0)
  self.assertIsNone(b['next_offset'])
  self.assertEqual(before,self.db.read_bytes())
 def test_information_checkpoint_does_not_hide_unreviewed_work(self):
  with closing(sqlite3.connect(self.db)) as c,c:
   c.execute("UPDATE jobs SET revision=5 WHERE id='w'")
   c.execute("INSERT INTO checkpoints VALUES ('w',5,?)",(json.dumps([{"kind":"verified_result","text":"Resultado no relacionado"}]),))
  p=m.pending(self.db,'w',limit=1)
  self.assertEqual(p["open_count"],0)
  self.assertTrue(p["review_required"])
  self.assertEqual(p["historical_unreviewed_count"],2)
  self.assertEqual(p["review_actions"][0]["revision"],4)
  self.assertEqual(p["review_actions"][0]["status"],"historical_unreviewed")
  self.assertTrue(p["review_truncated"])
  self.assertEqual(p["next_review_offset"],1)
  older=m.pending(self.db,'w',limit=1,review_offset=p["next_review_offset"])
  self.assertEqual(older["review_actions"][0]["revision"],2)
  self.assertFalse(older["review_truncated"])
  self.assertIsNone(older["next_review_offset"])
  m.transition(self.db,'w',4,0,'open',5,0,'review-open-fixture')
  p=m.pending(self.db,'w')
  self.assertEqual(p["open_count"],1)
  self.assertEqual(p["review_actions"][0]["revision"],2)
 def test_new_action_remains_open_across_checkpoints_atomically(self):
  with closing(sqlite3.connect(self.db)) as c,c:
   c.executescript("ALTER TABLE checkpoints ADD COLUMN id TEXT; ALTER TABLE checkpoints ADD COLUMN at TEXT;")
   c.execute("INSERT INTO checkpoints VALUES ('w',5,?,'new-action','2026-12-10')",(json.dumps([{"kind":"next_action","text":"Pendiente declarado"}]),))
   self.assertEqual(m.declare_checkpoint_actions(c,'new-action'),1)
   c.execute("UPDATE jobs SET revision=5 WHERE id='w'")
  with closing(sqlite3.connect(self.db)) as c,c:
   c.execute("INSERT INTO checkpoints VALUES ('w',6,?,'result','2026-12-10')",(json.dumps([{"kind":"verified_result","text":"Otro resultado"}]),))
   self.assertEqual(m.declare_checkpoint_actions(c,'result'),0)
   c.execute("UPDATE jobs SET revision=6 WHERE id='w'")
  p=m.pending(self.db,'w')
  self.assertEqual(p["open_count"],1)
  self.assertEqual(p["pending_actions"][0]["revision"],5)
  self.assertEqual(p["historical_unreviewed_count"],2)
  with closing(sqlite3.connect(self.db)) as c,c:
   c.execute("BEGIN")
   with self.assertRaises(ValueError):m.declare_checkpoint_actions(c,'new-action')
  with closing(sqlite3.connect(self.db)) as c:
   self.assertEqual(c.execute("SELECT count(*) FROM knowledge_action_events").fetchone()[0],1)
 def test_invalid_page(self):
  for kwargs in ({'offset':-1},{'limit':0},{'action_limit':0}):
   with self.assertRaises(ValueError):m.overview(self.db,**kwargs)

if __name__=='__main__':unittest.main()
