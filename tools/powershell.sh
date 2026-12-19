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

# Pinned inputs for the fallback image, verified on the host and in the build.
pwsh_version=7.6.11
pwsh_sha256_x64=8c0150127a24e1d2058b725d205fde9c64217934f9ff7bb1b5e14ccc68a2d798
pwsh_sha256_arm64=92e565d57588b625d3f086b94101bc5b1250cc22d07f50b02b1f7313fee7ebb0
pssa_version=1.25.0
pssa_sha256=14e634c828eb98efb9f40b2918ba90f139ed5eccdf663a2a747736d996995d60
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
        # A change to the recipe or any archive pin builds a new image.
        recipe=$here/powershell.Containerfile
        image=localhost/hull-tools-powershell:$( {
            cat "$recipe"
            printf '%s\n' "$pwsh_version" "$pwsh_sha256_x64" "$pwsh_sha256_arm64" "$pssa_version" "$pssa_sha256"
        } | sha256sum | cut -c1-12)
        if ! podman image exists "$image"; then
            command -v curl >/dev/null || { printf 'curl is required to fetch the PowerShell lint archives\n' >&2; exit 2; }
            context=$(mktemp -d)
            trap 'rm -rf -- "$context"' EXIT
            if ! curl -fsSL --proto '=https' -o "$context/pssa.nupkg" "$pssa_url" \
                || ! printf '%s  %s\n' "$pssa_sha256" "$context/pssa.nupkg" | sha256sum --check --quiet -; then
                printf 'cannot fetch or verify PSScriptAnalyzer %s\n' "$pssa_version" >&2
                exit 1
            fi
            # Use the builder's architecture when Podman runs remotely.
            arch=$(podman info --format '{{.Host.Arch}}')
            case "$arch" in
                amd64) pwsh_arch=x64; pwsh_sha256=$pwsh_sha256_x64 ;;
                arm64) pwsh_arch=arm64; pwsh_sha256=$pwsh_sha256_arm64 ;;
                *) printf 'PowerShell lint image does not support Podman architecture %s\n' "$arch" >&2; exit 1 ;;
            esac
            pwsh_url="https://github.com/PowerShell/PowerShell/releases/download/v$pwsh_version/powershell-$pwsh_version-linux-$pwsh_arch.tar.gz"
            if ! curl -fsSL --proto '=https' -o "$context/powershell.tar.gz" "$pwsh_url" \
                || ! printf '%s  %s\n' "$pwsh_sha256" "$context/powershell.tar.gz" | sha256sum --check --quiet -; then
                printf 'cannot fetch or verify PowerShell %s for %s\n' "$pwsh_version" "$arch" >&2
                exit 1
            fi
            podman build --format docker --network=none --arch "$arch" --build-arg "PWSH_SHA256=$pwsh_sha256" \
                --build-arg "PSSA_VERSION=$pssa_version" --build-arg "PSSA_SHA256=$pssa_sha256" \
                --tag "$image" --file "$recipe" "$context" >&2
            rm -rf -- "$context"
            trap - EXIT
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
