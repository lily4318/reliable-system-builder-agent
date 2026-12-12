"""Native C# independent async read batch; no external calls or packages."""
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

from test_csharp_di_scope_lifetime import matching_sdk_major

FIXTURE = Path(__file__).resolve().parent / "fixtures" / "csharp-async-read-batch"


class CSharpAsyncReadBatchTests(unittest.TestCase):
    def test_native_async_read_batch(self):
        dotnet = shutil.which("dotnet")
        if not dotnet:
            if os.environ.get("GITHUB_ACTIONS") == "true":
                self.fail("Hosted .NET SDK required")
            self.skipTest("Native .NET SDK unavailable")
        sdks = subprocess.check_output([dotnet, "--list-sdks"], text=True, timeout=20)
        runtimes = subprocess.check_output([dotnet, "--list-runtimes"], text=True, timeout=20)
        major = matching_sdk_major(sdks, runtimes)
        if major is None:
            if os.environ.get("GITHUB_ACTIONS") == "true":
                self.fail("Matching .NET SDK/runtime required")
            self.skipTest("Matching .NET SDK/runtime unavailable")
        with tempfile.TemporaryDirectory(prefix="async-read-") as temp:
            work = Path(temp)
            shutil.copytree(FIXTURE, work / "lab")
            feed = work / "offline-feed"
            feed.mkdir()
            project = work / "lab" / "AsyncReadBatch.csproj"
            framework = f"net{major}.0"
            env = {**os.environ, "DOTNET_CLI_TELEMETRY_OPTOUT": "1", "DOTNET_NOLOGO": "1",
                   "DOTNET_CLI_UI_LANGUAGE": "en", "MSBUILDDISABLENODEREUSE": "1"}
            def run(*args):
                p = subprocess.run([dotnet, *map(str, args)], cwd=work, env=env,
                                   capture_output=True, text=True, timeout=120)
                self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
                return p.stdout
            run("restore", project, "--source", feed, f"-p:TargetFramework={framework}", "-p:NuGetAudit=false")
            run("build", project, "-c", "Release", "--no-restore", f"-p:TargetFramework={framework}",
                "-p:UseSharedCompilation=false")
            out = run(work / "lab" / "bin" / "Release" / framework / "AsyncReadBatch.dll")
            self.assertEqual(out.strip().splitlines(), [
                "PASS ordered result after all reads",
                "PASS synchronous and asynchronous faults observed",
                "PASS cooperative cancellation waits for remaining work",
                "PASS fault takes precedence over cancellation",
                "PASS pre-cancel invalid and empty boundary",
                "PASS independent report read transfer and recovery",
            ])
            print("DOTNET-ASYNC-READ-BATCH-PASS " + framework + " six assertion groups", flush=True)
