from __future__ import annotations

import json
import os
from pathlib import Path
import re
import stat
import subprocess
import tempfile
import unittest


REPO_ROOT = Path(__file__).resolve().parent.parent
POWERSHELL_SH = REPO_ROOT / "tools" / "powershell.sh"
# Files that pin PSScriptAnalyzer: the reference check (which also passes the
# pin to its fallback image) and the two shared CI workflows.
PIN_FILES = (
    POWERSHELL_SH,
    REPO_ROOT / ".github" / "workflows" / "ci.yml",
    REPO_ROOT / "toolchain-kit" / ".github" / "workflows" / "ci.yml",
)
KIT_BUILD_SH = REPO_ROOT.parent / "powershell-toolchain" / "build.sh"


def reference_pin(path: Path) -> tuple[str, str]:
    """Return the (version, sha256) a reference file pins, or raise ValueError."""
    text = path.read_text(encoding="utf-8")
    version = re.findall(r"^\s*pssa_version=(\S+)$", text, re.MULTILINE)
    sha256 = re.findall(r"^\s*pssa_sha256=([0-9a-f]{64})$", text, re.MULTILINE)
    if len(version) != 1 or len(sha256) != 1:
        raise ValueError(f"{path}: expected one pssa_version and one pssa_sha256 assignment")
    return version[0], sha256[0]


def kit_pin(build_sh: Path) -> tuple[str, str]:
    """Return the (version, sha256) the powershell toolchain kit ships, or raise ValueError."""
    text = build_sh.read_text(encoding="utf-8")
    version = re.findall(r"^PSSA_VERSION='([^']+)'$", text, re.MULTILINE)
    sha256 = re.findall(r"^PSSA_SHA256='([0-9a-f]{64})'$", text, re.MULTILINE)
    if len(version) != 1 or len(sha256) != 1:
        raise ValueError(f"{build_sh}: cannot read one PSSA_VERSION and one PSSA_SHA256 assignment")
    return version[0], sha256[0]


def kit_mismatch(build_sh: Path) -> str | None:
    """Describe how the reference pin differs from the kit's, or return None."""
    pin = reference_pin(POWERSHELL_SH)
    kit = kit_pin(build_sh)
    if pin == kit:
        return None
    return (
        f"PSScriptAnalyzer pin {pin[0]} ({pin[1]}) differs from {kit[0]} ({kit[1]}) "
        f"shipped by the powershell toolchain kit in {build_sh}"
    )


def make_executable(path: Path, content: str) -> None:
    path.write_text(content, encoding="utf-8", newline="\n")
    path.chmod(path.stat().st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)


class TestPowerShellTool(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory(prefix="powershell-tool-", dir=os.environ.get("HULL_TEST_TMPDIR"))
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
        self.assertIn(f"--env PSSA_VERSION={reference_pin(POWERSHELL_SH)[0]}", calls)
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
        self.assertIn(f"--env PSSA_VERSION={reference_pin(POWERSHELL_SH)[0]}", calls)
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


class TestAnalyzerPin(unittest.TestCase):
    """The analyzer pin is one value and follows the powershell toolchain kit."""

    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory(prefix="analyzer-pin-", dir=os.environ.get("HULL_TEST_TMPDIR"))
        self.root = Path(self.tmp.name)

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def write_kit(self, version: str, sha256: str) -> Path:
        build_sh = self.root / "build.sh"
        build_sh.write_text(
            f"#!/usr/bin/env bash\nPSSA_VERSION='{version}'\nPSSA_SHA256='{sha256}'\n", encoding="utf-8"
        )
        return build_sh

    def test_reference_files_pin_one_analyzer(self) -> None:
        pins = {path: reference_pin(path) for path in PIN_FILES}
        expected = pins[POWERSHELL_SH]
        for path, pin in pins.items():
            name = path.relative_to(REPO_ROOT) if path.is_relative_to(REPO_ROOT) else path
            with self.subTest(path=str(name)):
                self.assertEqual(pin, expected, f"{name} pins {pin}, tools/powershell.sh pins {expected}")

    def test_pin_matches_sibling_powershell_kit(self) -> None:
        if not KIT_BUILD_SH.is_file():
            self.skipTest(f"no sibling powershell-toolchain checkout: {KIT_BUILD_SH} is missing")
        self.assertIsNone(kit_mismatch(KIT_BUILD_SH))

    def test_missing_sibling_kit_skips_with_reason(self) -> None:
        global KIT_BUILD_SH
        saved, KIT_BUILD_SH = KIT_BUILD_SH, self.root / "powershell-toolchain" / "build.sh"
        try:
            with self.assertRaisesRegex(unittest.SkipTest, "no sibling powershell-toolchain checkout"):
                self.test_pin_matches_sibling_powershell_kit()
        finally:
            KIT_BUILD_SH = saved

    def test_kit_with_other_analyzer_is_reported(self) -> None:
        build_sh = self.write_kit("1.24.0", "e" * 64)
        message = kit_mismatch(build_sh)
        self.assertIsNotNone(message)
        self.assertIn(reference_pin(POWERSHELL_SH)[0], message)
        self.assertIn("1.24.0", message)
        self.assertIn(str(build_sh), message)

    def test_kit_with_same_analyzer_matches(self) -> None:
        self.assertIsNone(kit_mismatch(self.write_kit(*reference_pin(POWERSHELL_SH))))

    def test_unreadable_kit_pin_fails_instead_of_skipping(self) -> None:
        build_sh = self.root / "build.sh"
        build_sh.write_text('#!/usr/bin/env bash\nPSSA_VERSION="${1:-1.25.0}"\n', encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "cannot read one PSSA_VERSION"):
            kit_mismatch(build_sh)

    def test_reference_file_with_two_pins_is_rejected(self) -> None:
        path = self.root / "ci.yml"
        path.write_text(
            "  pssa_version=1.25.0\n  pssa_version=1.24.0\n  pssa_sha256=" + "a" * 64 + "\n", encoding="utf-8"
        )
        with self.assertRaisesRegex(ValueError, "expected one pssa_version"):
            reference_pin(path)


if __name__ == "__main__":
    unittest.main()
