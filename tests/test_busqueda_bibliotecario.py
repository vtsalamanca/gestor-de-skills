"""Pruebas sintéticas contra la copia canónica de búsqueda; no abre memoria personal."""
from pathlib import Path
import importlib.util
import sqlite3
import sys
import tempfile
import types
import unittest

MODULE=Path(__file__).resolve().parents[1]/'skills/bibliotecario-memoria/tools/busqueda_fts5.py'

class TestFTS(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.db=Path(self.tmp.name)/'fixture.sqlite3'
        c=sqlite3.connect(self.db)
        c.executescript("""CREATE TABLE jobs(id TEXT,title TEXT,status TEXT,revision INT,updated TEXT);
                           CREATE TABLE events(job_id TEXT, detail TEXT);""")
        c.executemany('INSERT INTO jobs VALUES (?,?,?,?,?)',[
            ('a','Gestor de Skills — registro','active',2,'2026-11-20'),
            ('b','Nota incidental','active',3,'2026-11-23'),
            ('c','Buscar-Curro — empleo','active',5,'2026-11-21'),
            ('d','Goose — interfaz','active',4,'2026-11-23')])
        c.executemany('INSERT INTO events VALUES (?,?)',[
            ('b','Gestor de Skills mencionado de paso'),
            ('c','InfoJobs candidatura'),
            ('d','InfoJobs comparación')])
        c.commit();c.close()
        c=sqlite3.connect(self.db)
        c.execute("INSERT INTO jobs VALUES (?,?,?,?,?)",('e','Acceso web y llavero seguro','active',9,'2026-11-22'))
        c.execute("INSERT INTO events VALUES (?,?)",('e','GeckoDriver fallo en Firefox'))
        c.commit();c.close()
        index=sqlite3.connect(Path(self.tmp.name)/'proyectos_indice.sqlite3')
        index.execute("CREATE TABLE work_aliases(alias TEXT,work_id TEXT,confirmed INT,source TEXT)")
        index.execute("INSERT INTO work_aliases VALUES (?,?,?,?)",('browserlearn','e',1,'explicit'))
        index.commit();index.close()
        self.old=sys.modules.get('bibliotecario')
        sys.modules['bibliotecario']=types.SimpleNamespace(DB=self.db,BASE=Path(self.tmp.name))
        spec=importlib.util.spec_from_file_location('busqueda_fts_fixture',MODULE)
        self.module=importlib.util.module_from_spec(spec)
        aliases=MODULE.with_name('vinculos_contexto.py')
        alias_spec=importlib.util.spec_from_file_location('vinculos_contexto',aliases)
        alias_module=importlib.util.module_from_spec(alias_spec)
        alias_spec.loader.exec_module(alias_module)
        self.old_alias=sys.modules.get('vinculos_contexto')
        sys.modules['vinculos_contexto']=alias_module
        spec.loader.exec_module(self.module)
    def tearDown(self):
        if self.old is None:sys.modules.pop('bibliotecario',None)
        else:sys.modules['bibliotecario']=self.old
        if self.old_alias is None:sys.modules.pop('vinculos_contexto',None)
        else:sys.modules['vinculos_contexto']=self.old_alias
        self.tmp.cleanup()
    def test_title_over_event(self):
        self.assertEqual(self.module.find('gestor de skills')[0]['id'],'a')
    def test_scoped_project(self):
        self.assertEqual([j['id'] for j in self.module.find('InfoJobs',scope='Buscar-Curro')],['c'])
    def test_scope_alias_proven(self):
        self.assertEqual([j['id'] for j in self.module.find('GeckoDriver',scope='BrowserLearn')],['e'])
    def test_alias_is_searchable_by_name(self):
        matches=self.module.find('BrowserLearn')
        self.assertEqual([j['id'] for j in matches],['e'])
    def test_unknown_alias_not_guessed(self):
        self.assertEqual(self.module.find('GeckoDriver',scope='Other-Unrelated'),[])
    def test_scoped_concept_fallback(self):
        self.assertEqual([x["id"] for x in self.module.find("navegador",scope="browserlearn")],["e"])

    def test_unscoped_concept_not_expanded(self):
        self.assertEqual(self.module.find("navegador"),[])

    def test_scoped_multi_record(self):
        self.assertEqual([x["id"] for x in self.module.find("llavero geckodriver",scope="browserlearn")],["e"])

    def test_unknown_concept_not_inferred(self):
        self.assertEqual(self.module.find("navegador astronomia",scope="browserlearn"),[])

    def test_partial_unique_title_not_expanded(self):
        self.assertEqual(self.module.find("navegador",scope="llavero"),[])

    def test_full_title_expands(self):
        self.assertEqual([x["id"] for x in self.module.find("navegador",scope="Acceso web y llavero seguro")],["e"])

    def test_ambiguous_scope_not_expanded(self):
        self.assertEqual(self.module.find("navegador",scope="e"),[])

    def test_no_scope_guessing(self):
        self.assertEqual(self.module.find('InfoJobs',scope='Unknown'),[])
    def test_literal_fts_injection_resistance(self):
        self.assertEqual(self.module.find('" OR *'),[])
    def test_read_only_db(self):
        connection=sqlite3.connect(self.db)
        before=connection.execute('select name from sqlite_master order by name').fetchall()
        self.module.find('Skills')
        after=connection.execute('select name from sqlite_master order by name').fetchall()
        connection.close()
        self.assertEqual(before,after)
if __name__=='__main__':unittest.main()
