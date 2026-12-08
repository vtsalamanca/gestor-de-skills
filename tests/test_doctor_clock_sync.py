"""NTP health contract: synthetic, read-only tests."""
import importlib.util
from pathlib import Path
import unittest
from unittest.mock import patch

SRC=Path(__file__).resolve().parents[1]/"skills/control-laboratorio/tools/laboratorio_doctor.py"
SPEC=importlib.util.spec_from_file_location("doctor_clock_test",SRC)
D=importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(D)

class ClockSyncTests(unittest.TestCase):
    def assert_state(self,rc,body,status):
        with patch.object(D,"command",return_value=(rc,body)) as cmd:
            result=D.check_clock()
            self.assertEqual(result["status"],status)
            cmd.assert_called_once_with(["timedatectl","show","-p","NTP","-p","NTPSynchronized"])
            return result
    def test_synchronized(self):
        r=self.assert_state(0,"NTP=yes\nNTPSynchronized=yes","ok")
        self.assertIn("not measured",r["detail"])
    def test_ntp_disabled(self):
        self.assert_state(0,"NTP=no\nNTPSynchronized=yes","error")
    def test_not_synchronized(self):
        self.assert_state(0,"NTP=yes\nNTPSynchronized=no","error")
    def test_incomplete(self):
        self.assert_state(0,"NTP=yes","warning")
    def test_unknown_value(self):
        self.assert_state(0,"NTP=yes\nNTPSynchronized=unknown","warning")
    def test_command_error(self):
        self.assert_state(1,"","warning")

if __name__=="__main__":
    unittest.main()
