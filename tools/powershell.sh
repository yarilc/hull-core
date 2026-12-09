#!/usr/bin/env bash
# Check the PowerShell files of a checkout: PSScriptAnalyzer at warning level
# on every tracked or new *.ps1 file, then the shim logic tests
# (tests/windows/shim_tests.ps1) when the checkout has them.
#
# Usage: bash tools/powershell.sh <checkout>
#
# Reference-only: this tool lives in hull-core and is never copied. It
# checks the reference or any wrapper checkout the same way, on PowerShell 7 in
# the image built from tools/powershell.Containerfile. Building that image once
# needs the network; the checks run with --network=none and the checkout
# mounted read-only at its own path. Windows PowerShell 5.1 is validated on a
# Windows host with tools/windows-validate.ps1.
set -Eeuo pipefail
here=$(CDPATH='' cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)
[[ $# -eq 1 ]] || { printf 'usage: bash tools/powershell.sh <checkout>\n' >&2; exit 2; }
command -v git >/dev/null || { printf 'git is required\n' >&2; exit 2; }
command -v podman >/dev/null || { printf 'podman is required\n' >&2; exit 2; }
checkout=$(CDPATH='' cd -- "$1" && pwd -P) || { printf 'not a directory: %s\n' "$1" >&2; exit 2; }
files=()
while IFS= read -r -d '' file; do
    [[ -f "$checkout/$file" ]] && files+=("$file")
done < <(git -C "$checkout" ls-files -z --cached --others --exclude-standard -- '*.ps1')
((${#files[@]})) || { printf 'no *.ps1 files in %s\n' "$checkout" >&2; exit 2; }

# Pinned analyzer. When no registered powershell toolchain image (or explicit
# HULL_POWERSHELL_IMAGE override) is available, the package is fetched on the
# host and verified twice: before the fallback build and inside it.
pssa_version=1.24.0
pssa_sha256=e86c97d44bb1bc8a1de35e753b85ea1d938f6f9f881639a181507e079bca4556
pssa_url=https://www.powershellgallery.com/api/v2/package/PSScriptAnalyzer/$pssa_version

discover_toolchain_image() {
    local index_path=${HULL_TOOLCHAINS_INDEX:-/toolchains/index.json}
    [[ -f "$index_path" && -r "$index_path" ]] || return 1
    command -v python3 >/dev/null || return 1
    python3 -I - "$index_path" <<'PY' 2>/dev/null
import json
import sys

try:
    with open(sys.argv[1], encoding="utf-8") as fh:
        data = json.load(fh)
except Exception:
    sys.exit(1)

entries = data.get("toolchains") if isinstance(data, dict) else data
if not isinstance(entries, list):
    sys.exit(1)

for entry in entries:
    if not isinstance(entry, dict) or entry.get("name") != "powershell":
        continue
    images = entry.get("images")
    if isinstance(images, list) and images and isinstance(images[0], dict):
        ref = images[0].get("reference")
        if isinstance(ref, str) and ref.strip():
            print(ref.strip())
            sys.exit(0)
sys.exit(1)
PY
}

image=''
if [[ -n "${HULL_POWERSHELL_IMAGE+x}" ]]; then
    image=$HULL_POWERSHELL_IMAGE
    if [[ -z "$image" ]]; then
        printf 'HULL_POWERSHELL_IMAGE is set but empty\n' >&2
        exit 1
    fi
    if ! podman image exists "$image"; then
        printf 'HULL_POWERSHELL_IMAGE is not available locally in podman: %s\n' "$image" >&2
        exit 1
    fi
else
    toolchain_image=$(discover_toolchain_image) || toolchain_image=''
    if [[ -n "$toolchain_image" ]] && podman image exists "$toolchain_image"; then
        image=$toolchain_image
    else
        # The fallback image tag follows the recipe and the pin, so a change builds a new image.
        recipe=$here/powershell.Containerfile
        image=localhost/hull-tools-powershell:$( { cat "$recipe"; printf '%s %s\n' "$pssa_version" "$pssa_sha256"; } \
            | sha256sum | cut -c1-12)
        if ! podman image exists "$image"; then
            command -v curl >/dev/null || { printf 'curl is required to fetch PSScriptAnalyzer once\n' >&2; exit 2; }
            context=$(mktemp -d)
            status=0
            if curl -fsSL --proto '=https' -o "$context/pssa.nupkg" "$pssa_url" \
                && printf '%s  %s\n' "$pssa_sha256" "$context/pssa.nupkg" | sha256sum --check --quiet -; then
                podman build --format docker --network=none --build-arg "PSSA_VERSION=$pssa_version" \
                    --build-arg "PSSA_SHA256=$pssa_sha256" --tag "$image" --file "$recipe" "$context" >&2 || status=$?
            else
                printf 'cannot fetch or verify PSScriptAnalyzer %s\n' "$pssa_version" >&2
                status=1
            fi
            rm -rf -- "$context"
            ((status == 0)) || exit "$status"
        fi
    fi
fi

# shellcheck disable=SC2016 # PowerShell code, expanded by pwsh.
check='
$ErrorActionPreference = "Stop"
Import-Module PSScriptAnalyzer -RequiredVersion $env:PSSA_VERSION
$failed = $false
foreach ($file in @($env:PS_FILES -split "`n" | Where-Object { $_ })) {
    foreach ($finding in @(Invoke-ScriptAnalyzer -Path $file -Severity Warning, Error)) {
        $failed = $true
        [Console]::Out.WriteLine(("{0}:{1}:{2}: {3}: {4}" -f $file, $finding.Line, $finding.Column, $finding.RuleName, $finding.Message))
    }
}
if (Test-Path -LiteralPath "tests/windows/shim_tests.ps1") {
    & pwsh -NoProfile -NonInteractive -File "tests/windows/shim_tests.ps1"
    if ($LASTEXITCODE -ne 0) { $failed = $true }
}
if ($failed) { exit 1 }
'
exec podman run --rm --pull=never --network=none --volume "$checkout:$checkout:ro" --workdir "$checkout" \
    --env "PSSA_VERSION=$pssa_version" \
    --env "PS_FILES=$(printf '%s\n' "${files[@]}")" "$image" pwsh -NoProfile -NonInteractive -Command "$check"
