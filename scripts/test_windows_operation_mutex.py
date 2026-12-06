import os
import subprocess
import sys
import unittest
import uuid

from windows_operation_mutex import HOST_MUTEXES, operation_mutex


@unittest.skipUnless(os.name == "nt", "Uses the Windows kernel mutex namespace")
class OperationMutexTests(unittest.TestCase):
    def setUp(self):
        self.name = r"Local\RatRaceMutexTest-" + uuid.uuid4().hex
        self.environment = dict(os.environ, RR_TEST_MUTEX=self.name)

    def powershell(self, script):
        return subprocess.run(
            ["powershell.exe", "-NoProfile", "-Command", script],
            env=self.environment, text=True, capture_output=True, timeout=20,
        )

    def test_backup_excludes_dotnet_deployment_and_releases_after_failure(self):
        probe = (
            "$m=New-Object Threading.Mutex($false,$env:RR_TEST_MUTEX); "
            "if (!$m.WaitOne(0)) { exit 19 }; $m.ReleaseMutex(); $m.Dispose()"
        )
        with self.assertRaisesRegex(ValueError, "test failure"):
            with operation_mutex(self.name):
                self.assertEqual(self.powershell(probe).returncode, 19)
                raise ValueError("test failure")
        self.assertEqual(self.powershell(probe).returncode, 0)

    def test_dotnet_deployment_excludes_backup(self):
        python = sys.executable.replace("'", "''")
        code = (
            "import os; from windows_operation_mutex import operation_mutex; "
            "with_operation = operation_mutex(os.environ['RR_TEST_MUTEX']); "
            "with_operation.__enter__(); with_operation.__exit__(None, None, None)"
        ).replace("'", "''")
        script = (
            "$m=New-Object Threading.Mutex($false,$env:RR_TEST_MUTEX); "
            "if (!$m.WaitOne(0)) { exit 17 }; "
            f"try {{ & '{python}' -c '{code}'; exit $LASTEXITCODE }} "
            "finally { $m.ReleaseMutex(); $m.Dispose() }"
        )
        self.environment["PYTHONPATH"] = os.path.dirname(__file__)
        result = self.powershell(script)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("OperationBusy", result.stderr)
        with operation_mutex(self.name):
            pass

    def test_operational_mutex_names_match_handoff(self):
        self.assertEqual(HOST_MUTEXES["staging"], r"Global\RatRaceStagingBackup")
        self.assertEqual(HOST_MUTEXES["live"], r"Global\RatRaceLiveMaintenance")
