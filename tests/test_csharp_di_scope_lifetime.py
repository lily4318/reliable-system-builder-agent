"""Native .NET DI asynchronous scope ownership; original course validation remains separate."""
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import unittest

FIXTURE = Path(__file__).resolve().parent / "fixtures" / "csharp-di-lifetime"

def matching_sdk_major(sdks, runtimes):
    return next((m for m in (10, 9) if re.search(rf"^{m}\.", sdks, re.M)
                 and re.search(rf"^Microsoft\.AspNetCore\.App {m}\.", runtimes, re.M)), None)


class CSharpScopeLifetimeTests(unittest.TestCase):
    def test_sdk_detection_requires_matching_aspnet_runtime(self):
        sdks = "9.0.200 [/sdk]\n10.0.100 [/sdk]\n"
        runtimes = "Microsoft.AspNetCore.App 9.0.3 [/shared]\nMicrosoft.AspNetCore.App 10.0.0 [/shared]\n"
        self.assertEqual(matching_sdk_major(sdks, runtimes), 10)
        self.assertEqual(matching_sdk_major(sdks, runtimes.splitlines()[0]), 9)
        self.assertIsNone(matching_sdk_major("10.0.100 [/sdk]", runtimes.splitlines()[0]))
        self.assertIsNone(matching_sdk_major(sdks, "Microsoft.NETCore.App 10.0.0 [/shared]"))
        self.assertIsNone(matching_sdk_major("100.0.1 [/sdk]", runtimes))
        self.assertIsNone(matching_sdk_major(sdks, "MicrosoftXAspNetCoreXApp 10.0.0 [/shared]"))

    def test_native_async_scope_lifetime(self):
        dotnet = shutil.which("dotnet")
        if not dotnet:
            if os.environ.get("GITHUB_ACTIONS") == "true":
                self.fail("Hosted .NET SDK required")
            self.skipTest("Native .NET SDK not available")
        sdks = subprocess.check_output([dotnet, "--list-sdks"], text=True, timeout=20)
        runtimes = subprocess.check_output([dotnet, "--list-runtimes"], text=True, timeout=20)
        major = matching_sdk_major(sdks, runtimes)
        if major is None:
            if os.environ.get("GITHUB_ACTIONS") == "true":
                self.fail("Matching .NET SDK/runtime required")
            self.skipTest("Matching .NET SDK/runtime unavailable")
        with tempfile.TemporaryDirectory(prefix="di-scope-") as temp:
            work = Path(temp)
            shutil.copytree(FIXTURE, work / "lab")
            feed = work / "offline-feed"
            feed.mkdir()
            project = work / "lab" / "ScopeLifetime.csproj"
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
            out = run(work / "lab" / "bin" / "Release" / framework / "ScopeLifetime.dll")
            self.assertEqual(out.strip().splitlines(), [
                "PASS normal disposal before return",
                "PASS exception disposes exact scope",
                "PASS pre-cancel allocates no scope",
                "PASS in-flight cancellation closes scope",
                "PASS parallel isolation and report-export transfer",
                "PASS recovery and complete disposal ledger",
            ])
            print("DOTNET-DI-LIFETIME-PASS " + framework + " six assertions groups", flush=True)
