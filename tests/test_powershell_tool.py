import json
import os
from pathlib import Path
import stat
import subprocess
import tempfile
import unittest


REPO_ROOT = Path(__file__).resolve().parent.parent
POWERSHELL_SH = REPO_ROOT / "tools" / "powershell.sh"


def make_executable(path: Path, content: str) -> None:
    path.write_text(content, encoding="utf-8", newline="\n")
    path.chmod(path.stat().st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)


class TestPowerShellTool(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.bin_dir = self.root / "bin"
        self.bin_dir.mkdir()
        self.log_file = self.root / "calls.log"
        self.index_file = self.root / "index.json"

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def make_env(self, extra: dict[str, str] | None = None) -> dict[str, str]:
        env = os.environ.copy()
        env.pop("HULL_POWERSHELL_IMAGE", None)
        env["HULL_TOOLCHAINS_INDEX"] = str(self.index_file)
        env["PATH"] = f"{self.bin_dir}:{env.get('PATH', '/usr/bin:/bin')}"
        env["CALLS_LOG"] = str(self.log_file)
        if extra:
            env.update(extra)
        return env

    def install_stubs(self, existing_images: list[str], *, curl_fails: bool = True) -> None:
        images_file = self.root / "existing_images.txt"
        images_file.write_text("\n".join(existing_images) + ("\n" if existing_images else ""), encoding="utf-8")
        make_executable(
            self.bin_dir / "podman",
            f"""#!/bin/sh
printf 'podman %s\\n' "$*" >> "$CALLS_LOG"
if [ "$1" = "image" ] && [ "$2" = "exists" ]; then
  if grep -Fxq "$3" "{images_file}"; then
    exit 0
  fi
  exit 1
fi
if [ "$1" = "run" ]; then
  exit 0
fi
exit 1
""",
        )
        make_executable(
            self.bin_dir / "curl",
            f"""#!/bin/sh
printf 'curl %s\\n' "$*" >> "$CALLS_LOG"
exit {1 if curl_fails else 0}
""",
        )

    def run_tool(self, extra_env: dict[str, str] | None = None) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            ["bash", str(POWERSHELL_SH), str(REPO_ROOT)],
            env=self.make_env(extra_env),
            capture_output=True,
            text=True,
            check=False,
        )

    def test_explicit_override_present(self) -> None:
        self.install_stubs(["localhost/custom-pwsh:1.0.0"])
        res = self.run_tool({"HULL_POWERSHELL_IMAGE": "localhost/custom-pwsh:1.0.0"})
        self.assertEqual(res.returncode, 0, msg=res.stderr)
        calls = self.log_file.read_text(encoding="utf-8")
        self.assertIn("podman run --rm --pull=never --network=none", calls)
        self.assertIn("--env PSSA_VERSION=1.24.0", calls)
        self.assertIn("localhost/custom-pwsh:1.0.0", calls)
        self.assertIn("Import-Module PSScriptAnalyzer -RequiredVersion $env:PSSA_VERSION", calls)
        self.assertNotIn("curl ", calls)

    def test_explicit_override_missing_fails_closed(self) -> None:
        self.install_stubs([])
        res = self.run_tool({"HULL_POWERSHELL_IMAGE": "localhost/missing:1.0.0"})
        self.assertNotEqual(res.returncode, 0)
        self.assertIn("HULL_POWERSHELL_IMAGE is not available locally", res.stderr)
        calls = self.log_file.read_text(encoding="utf-8")
        self.assertNotIn("curl ", calls)

    def test_toolchain_index_discovery_present(self) -> None:
        self.index_file.write_text(
            json.dumps(
                {
                    "toolchains": [
                        {
                            "name": "powershell",
                            "version": "1.0.0",
                            "images": [{"reference": "localhost/powershell:1.0.0", "image_id": "sha256:" + "a" * 64}],
                        }
                    ]
                }
            ),
            encoding="utf-8",
        )
        self.install_stubs(["localhost/powershell:1.0.0"])
        res = self.run_tool()
        self.assertEqual(res.returncode, 0, msg=res.stderr)
        calls = self.log_file.read_text(encoding="utf-8")
        self.assertIn("podman run --rm --pull=never --network=none", calls)
        self.assertIn("--env PSSA_VERSION=1.24.0", calls)
        self.assertIn("localhost/powershell:1.0.0", calls)
        self.assertNotIn("curl ", calls)

    def test_toolchain_index_missing_image_falls_back_and_fails_offline(self) -> None:
        self.index_file.write_text(
            json.dumps(
                {
                    "toolchains": [
                        {
                            "name": "powershell",
                            "images": [{"reference": "localhost/powershell:1.0.0"}],
                        }
                    ]
                }
            ),
            encoding="utf-8",
        )
        self.install_stubs([], curl_fails=True)
        res = self.run_tool()
        self.assertNotEqual(res.returncode, 0)
        self.assertIn("cannot fetch or verify PSScriptAnalyzer", res.stderr)

    def test_toolchain_index_malformed_falls_back_gracefully(self) -> None:
        self.index_file.write_text("{not-json", encoding="utf-8")
        self.install_stubs([], curl_fails=True)
        res = self.run_tool()
        self.assertNotEqual(res.returncode, 0)
        self.assertIn("cannot fetch or verify PSScriptAnalyzer", res.stderr)


if __name__ == "__main__":
    unittest.main()
