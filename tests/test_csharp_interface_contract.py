"""Exercise two stores behind the real MVC caller, with compiler and behavior controls."""
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
APP = Path("examples/dotnet-waitlist")
FIXTURE = Path("tests/fixtures/csharp-interface")


class InterfaceContractTests(unittest.TestCase):
    def test_store_substitution_and_required_member(self):
        dotnet = shutil.which("dotnet")
        if not dotnet:
            if os.environ.get("GITHUB_ACTIONS") == "true":
                self.fail("The hosted .NET SDK is required")
            self.skipTest("A .NET 9 or 10 SDK and matching ASP.NET Core runtime are required")
        sdks = subprocess.check_output([dotnet, "--list-sdks"], text=True, timeout=20)
        runtimes = subprocess.check_output([dotnet, "--list-runtimes"], text=True, timeout=20)
        majors = [v for v in (10, 9) if re.search(rf"^{v}\.", sdks, re.M)
                  and re.search(rf"^Microsoft\.AspNetCore\.App {v}\.", runtimes, re.M)]
        if not majors:
            if os.environ.get("GITHUB_ACTIONS") == "true":
                self.fail("No matching hosted SDK and ASP.NET Core runtime")
            self.skipTest("A .NET 9 or 10 SDK and matching ASP.NET Core runtime are required")
        target = f"net{majors[0]}.0"

        with tempfile.TemporaryDirectory(prefix="if53-") as folder:
            work = Path(folder)
            for path in (APP, FIXTURE):
                shutil.copytree(ROOT / path, work / path,
                                ignore=shutil.ignore_patterns("bin", "obj", "__pycache__"))
            feed = work / "offline-feed"
            feed.mkdir()
            env = {**os.environ, "DOTNET_CLI_TELEMETRY_OPTOUT": "1",
                   "DOTNET_NOLOGO": "1", "DOTNET_CLI_UI_LANGUAGE": "en",
                   "DOTNET_CLI_WORKLOAD_UPDATE_NOTIFY_DISABLE": "1",
                   "MSBUILDDISABLENODEREUSE": "1"}
            project = work / FIXTURE / "InterfaceChecks.csproj"
            framework = f"-p:WaitlistTargetFramework={target}"

            def run(*args):
                result = subprocess.run([dotnet, *map(str, args)], cwd=work, env=env,
                                        capture_output=True, text=True, timeout=120)
                return result.returncode, result.stdout + result.stderr

            # The application's SQLite package is already restored by its publish step.
            code, output = run("restore", project, "--source", feed, framework, "-p:NuGetAudit=false")
            self.assertEqual(code, 0, output)
            build = ("build", project, "-c", "Release", "--no-restore", framework,
                     "-p:UseSharedCompilation=false")
            code, output = run(*build)
            self.assertEqual(code, 0, output)
            dll = work / FIXTURE / "bin" / "Release" / target / "InterfaceChecks.dll"
            code, output = run(dll, work / APP / "schema.sql", work / "sample.db")
            self.assertEqual(code, 0, output)
            self.assertEqual(output.strip().splitlines(), [
                "SQLite contract passed", "Memory contract passed",
                "Wrong behavior rejected at waiting cancellation"])

            # Compile against the production interface with one required member missing.
            missing = work / FIXTURE / "IncompleteStore.cs"
            missing.write_text(
                "using Waitlist;\n"
                "sealed class IncompleteStore : IWaitlistStore {\n"
                "    public CancellationResult CancelAndPromote(long id) => new(CancellationStatus.Missing);\n"
                "}\n", encoding="utf-8")
            code, output = run(*build)
            self.assertNotEqual(code, 0, output)
            self.assertRegex(output, r"CS0535[^\n]*IncompleteStore[^\n]*IWaitlistStore\.ReviewEligibility")
