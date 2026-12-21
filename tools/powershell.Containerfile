# PowerShell check image for tools/powershell.sh. Reference-only: never copied.
# PowerShell 7.6 LTS on Ubuntu 24.04 (.NET 10 runtime-deps), packaged like the
# powershell toolchain. The build rechecks both downloaded archives offline.
FROM mcr.microsoft.com/dotnet/runtime-deps@sha256:77715ec065db6f182bcccc57fe46b35d526b81d31c0bb0ff951ade2d2adcd414
ARG PWSH_SHA256
ARG PSSA_VERSION
ARG PSSA_SHA256
ENV POWERSHELL_TELEMETRY_OPTOUT=1

RUN --mount=type=bind,source=powershell.tar.gz,target=/tmp/powershell.tar.gz,ro \
    --mount=type=bind,source=pssa.nupkg,target=/tmp/pssa.nupkg,ro \
    set -eu; \
    printf '%s  /tmp/powershell.tar.gz\n%s  /tmp/pssa.nupkg\n' \
        "$PWSH_SHA256" "$PSSA_SHA256" | sha256sum --check -; \
    mkdir -p /opt/microsoft/powershell/7; \
    tar -xzf /tmp/powershell.tar.gz -C /opt/microsoft/powershell/7; \
    chmod +x /opt/microsoft/powershell/7/pwsh; \
    ln -s /opt/microsoft/powershell/7/pwsh /usr/bin/pwsh; \
    pwsh -NoProfile -NonInteractive -Command ' \
    $ErrorActionPreference = "Stop"; \
    $modulePath = "/usr/local/share/powershell/Modules/PSScriptAnalyzer/" + $env:PSSA_VERSION; \
    [System.IO.Compression.ZipFile]::ExtractToDirectory("/tmp/pssa.nupkg", $modulePath); \
    Import-Module PSScriptAnalyzer -RequiredVersion $env:PSSA_VERSION; \
    $null = Invoke-ScriptAnalyzer -ScriptDefinition "Write-Output 1" -Severity Warning,Error'
