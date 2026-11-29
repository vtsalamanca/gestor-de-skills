import unittest,json,hashlib,datetime as dt
from unittest.mock import patch
import test_laboratorio_doctor as baseline
doctor=baseline.doctor
class Doctor26(unittest.TestCase):
 def setUp(self):baseline.DoctorTests.setUp(self)
 def write_fixture(self):baseline.DoctorTests.write_fixture(self)
 def setup_capture(self):
  raw=('a\t'+'a'*64+'\n'+'b\t'+'b'*64+'\n').encode();desc=b'a\tone\nb\ttwo\n'
  (self.audit/'contratos-mcp.tsv').write_bytes(raw);(self.audit/'herramientas-expuestas.tsv').write_bytes(desc)
  self.now=dt.datetime(2026,11,29,10,tzinfo=dt.timezone.utc)
  self.capture={'total':2,'tools':[{'name':'a'},{'name':'b'}],'captured_at':self.now.isoformat(),'input_sha256':hashlib.sha256(desc).hexdigest(),'contract_capture_sha256':hashlib.sha256(raw).hexdigest()}
  (self.audit/'inventario-mcp.json').write_text(json.dumps(self.capture))
 def test_capture(self):
  self.setup_capture();self.assertEqual(doctor.check_inventory(self.home,self.now)['status'],'ok')
  (self.audit/'contratos-mcp.tsv').write_text('corrupted');self.assertEqual(doctor.check_inventory(self.home,self.now)['status'],'error')
 def test_historical_mismatch(self):
  self.setup_capture();self.report['tools']=[{'name':'a'},{'name':'c'}];self.write_fixture()
  self.assertEqual(doctor.check_inventory(self.home,self.now)['status'],'warning')
 def test_stale_capture(self):
  self.setup_capture();self.assertEqual(doctor.check_inventory(self.home,self.now+dt.timedelta(days=8))['status'],'warning')
 def events(self):
  self.job='viviendas-laboratorio.service';self.now=dt.datetime(2026,11,29,10,tzinfo=dt.timezone.utc)
  b={'_UID':str(doctor.UID),'_EXE':'/usr/lib/systemd/systemd','_COMM':'systemd','_SYSTEMD_USER_UNIT':'init.scope','USER_UNIT':self.job,'_BOOT_ID':'a'*32,'USER_INVOCATION_ID':'b'*32}
  return [dict(b,MESSAGE_ID='7d4958e842da4a758f6c1cdc7b36dcc5',__REALTIME_TIMESTAMP=str(int((self.now.timestamp()-100)*1e6))),dict(b,MESSAGE_ID='39f53479d3a045ac8e11786248231fbf',JOB_RESULT='done',__REALTIME_TIMESTAMP=str(int((self.now.timestamp()-50)*1e6)))]
 def test_historical_completion(self):
  e=self.events();body='\n'.join(map(json.dumps,e))
  with patch.object(doctor,'command',side_effect=[(0,'Result=success\nExecMainStatus=0\nActiveState=inactive'),(0,body)]):self.assertEqual(doctor.check_job_completion(self.job,self.now)['status'],'ok')
 def test_spoofed_or_failed_history(self):
  e=self.events();e[1]['_EXE']='/tmp/fake'
  with patch.object(doctor,'command',return_value=(0,'\n'.join(map(json.dumps,e)))):self.assertEqual(doctor.historical_completion(self.job,self.now)['status'],'warning')
  e=self.events();e[1]['JOB_RESULT']='failed'
  with patch.object(doctor,'command',return_value=(0,'\n'.join(map(json.dumps,e)))):self.assertEqual(doctor.historical_completion(self.job,self.now)['status'],'warning')
 def test_housing_and_postflight(self):
  self.assertIn('viviendas-laboratorio.timer',doctor.TIMERS);self.assertIn('viviendas-laboratorio.service',doctor.AUDIT_JOBS)
  with patch.object(doctor,'command',return_value=(0,'DropInPaths=/tmp/30-readonly-audit.conf\nExecStopPost=/tmp/postflight_daily.py')):self.assertEqual(doctor.check_postflight('viviendas-laboratorio.service')['status'],'ok')
  with patch.object(doctor,'command',return_value=(0,'DropInPaths=')):self.assertEqual(doctor.check_postflight('viviendas-laboratorio.service')['status'],'warning')
 def daily_fixture(self,short,audit):
  p=self.home/'.local/state/control-laboratorio/daily-audit'/(short+'.json');p.parent.mkdir(parents=True,exist_ok=True)
  self.now=dt.datetime(2026,11,29,10,tzinfo=dt.timezone.utc)
  d=dict(job=short,day='2026-11-29',observed_at='2026-11-29T09:00:00+00:00',origin='systemd_poststop',audit_state='observed',service_result='success',audit=audit)
  p.write_text(json.dumps(d));p.chmod(0o600);return p
 def test_daily_incomplete_housing(self):
  self.daily_fixture('viviendas',{'housing':{'sources':37,'completed':1,'state':'incomplete','fresh':True,'matrix_matches_active':True}})
  r=doctor.check_daily_evidence(self.home,'viviendas-laboratorio.service',self.now);self.assertEqual(r['status'],'warning');self.assertIn('1/37',r['detail'])
 def test_daily_report_evidence(self):
  p=self.daily_fixture('buscar-curro',{'daily_reports':[{'job':'buscar-curro','day':'2026-11-29','ledger_state':'succeeded','report_verified':True}]})
  self.assertEqual(doctor.check_daily_evidence(self.home,'buscar-curro-laboratorio.service',self.now)['status'],'ok')
  d=json.loads(p.read_text());d['origin']='manual';p.write_text(json.dumps(d))
  self.assertEqual(doctor.check_daily_evidence(self.home,'buscar-curro-laboratorio.service',self.now)['status'],'warning')
 def test_receipt_unsafe(self):
  p=self.daily_fixture('viviendas',{});p.chmod(0o644)
  self.assertEqual(doctor.check_daily_evidence(self.home,'viviendas-laboratorio.service',self.now)['status'],'warning')
