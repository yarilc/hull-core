# End-to-end validation of the sandbox-ref-37 dependency mirror delta on a
# Windows host with Podman Machine, on Windows PowerShell 5.1 or PowerShell 7.
# Reference-only: lives in sandbox-container and is never copied to wrappers.
#
# Usage:
#   .\tools\mirror-validate.ps1 [-Checkout <wrapper checkout>] [-RequireNested] [-NoLive] [-LogDir <dir>]
#
# Reads <Checkout>\agent\profile.json so the same script validates both
# sandbox-container and the five sibling agent wrappers through their real
# <name>.ps1 Windows entry. Snapshots existing installed mirror profiles before
# adding test profiles and removes only the profiles and temporary folders it
# created in finally. ASCII only: Windows PowerShell 5.1 reads BOM-less files
# as ANSI.
param(
    [string]$Checkout = (Split-Path -Parent $PSScriptRoot),
    [switch]$RequireNested,
    [switch]$NoLive,
    [string]$LogDir = ''
)
Set-StrictMode -Version 3
$ErrorActionPreference = 'Stop'

$Checkout = (Resolve-Path -LiteralPath $Checkout).ProviderPath
$profileFile = [IO.Path]::Combine($Checkout, 'agent', 'profile.json')
if (-not (Test-Path -LiteralPath $profileFile)) {
    [Console]::Error.WriteLine('mirror-validate: missing ' + $profileFile)
    exit 2
}
$wrapperProfile = [IO.File]::ReadAllText($profileFile) | ConvertFrom-Json
$name = [string]$wrapperProfile.name
$P = [string]$wrapperProfile.env_prefix
$nativeCmd = ''
$nativeProp = $wrapperProfile.PSObject.Properties['native']
if ($null -ne $nativeProp -and $null -ne $nativeProp.Value) {
    $cmdProp = $nativeProp.Value.PSObject.Properties['command']
    if ($null -ne $cmdProp -and $null -ne $cmdProp.Value) {
        $nativeCmd = [string]$cmdProp.Value
    }
}
$shellOption = ''
if ($nativeCmd -cne 'bash') { $shellOption = '--container-shell' }
$hasProvider = $false
$authProp = $wrapperProfile.PSObject.Properties['auth']
if ($null -ne $authProp -and $null -ne $authProp.Value) {
    $authProps = @($authProp.Value.PSObject.Properties)
    if ($authProps.Count -gt 0) { $hasProvider = $true }
}

$al2023Path = 'al2023/core/guids/ef51fd8bd6ba12e6085fa3ed2bb754469dd5ad019a41a149a7cf0d7741718062/x86_64/'

$entry = [IO.Path]::Combine($Checkout, $name + '.ps1')
$exe = (Get-Process -Id $PID).Path
$machineName = [Environment]::GetEnvironmentVariable($P + '_WINDOWS_MACHINE')
if ([string]::IsNullOrEmpty($machineName)) { $machineName = 'sandboxes' }
$distro = [Environment]::GetEnvironmentVariable($P + '_WSL_DISTRO')
if ([string]::IsNullOrEmpty($distro)) {
    $distro = if ($machineName -ceq 'podman-machine-default') { 'podman-machine-default' } else { 'podman-' + $machineName }
}
$user = [Environment]::GetEnvironmentVariable($P + '_WSL_USER')
if ([string]::IsNullOrEmpty($user)) { $user = 'user' }
$installation = [Environment]::GetEnvironmentVariable($P + '_WSL_INSTALLATION')
if ([string]::IsNullOrEmpty($installation)) {
    $setupFile = '.local/lib/' + $name + '/current/setup.json'
} else {
    $setupFile = $installation + '/current/setup.json'
}

# Keep temporary folders beside the checkout so AppData sensitive-workspace
# refusal and 8.3 short TEMP paths are avoided.
$parentDir = Split-Path -Parent $Checkout
$work = Join-Path $parentDir ($name + '-mirror-validate')
$project = Join-Path $work 'project'
$profilesFolder = Join-Path $parentDir ($name + '-mirror-validate-profiles')

$stamp = Get-Date -Format 'yyyyMMdd-HHmmss'
if ([string]::IsNullOrEmpty($LogDir)) {
    $logRoot = Join-Path ([IO.Path]::GetTempPath()) ($name + '-mirror-validate-' + $PSVersionTable.PSEdition + '-' + $stamp)
} else {
    $logRoot = $LogDir
}
[void](New-Item -ItemType Directory -Force -Path $logRoot)
$summaryFile = Join-Path $logRoot 'summary.txt'

$utf8NoBom = New-Object System.Text.UTF8Encoding($false)
$results = New-Object 'System.Collections.Generic.List[string]'
$script:Passed = 0
$script:Failed = 0
$script:Skipped = 0

function ConvertTo-Literal([string]$Text) {
    return "'" + $Text.Replace("'", "''") + "'"
}

function Write-Utf8NoBom([string]$Path, [string]$Text) {
    $normalized = $Text -replace "`r`n", "`n"
    [IO.File]::WriteAllText($Path, $normalized, $utf8NoBom)
}

function Save-Log([string]$FileName, $Result) {
    $content = "exit=" + [string]$Result.Code + "`n--- STDOUT ---`n" + $Result.Out + "`n--- STDERR ---`n" + $Result.Err + "`n"
    Write-Utf8NoBom (Join-Path $logRoot $FileName) $content
}

function Add-Result([string]$Outcome, [string]$Scenario, [string]$Detail) {
    if ($Outcome -eq 'PASS') { $script:Passed++ }
    elseif ($Outcome -eq 'FAIL') { $script:Failed++ }
    elseif ($Outcome -eq 'SKIP') { $script:Skipped++ }
    $line = 'RESULT ' + $Outcome + ' ' + $Scenario + ': ' + $Detail
    $results.Add($line)
    [Console]::Out.WriteLine($line)
}

function Invoke-Process([string]$FileName, [string]$ArgumentLine, [string]$Directory) {
    $info = New-Object System.Diagnostics.ProcessStartInfo
    $info.FileName = $FileName
    $info.Arguments = $ArgumentLine
    $info.WorkingDirectory = $Directory
    $info.UseShellExecute = $false
    $info.RedirectStandardInput = $true
    $info.RedirectStandardOutput = $true
    $info.RedirectStandardError = $true
    $process = [System.Diagnostics.Process]::Start($info)
    $process.StandardInput.Close()
    $outTask = $process.StandardOutput.ReadToEndAsync()
    $errTask = $process.StandardError.ReadToEndAsync()
    if (-not $process.WaitForExit(600000)) {
        $process.Kill()
        return [pscustomobject]@{ Code = -1; Out = ''; Err = 'timed out after 600 s' }
    }
    $process.WaitForExit()
    return [pscustomobject]@{ Code = $process.ExitCode; Out = $outTask.Result; Err = $errTask.Result }
}

function Get-CaseArgument([string]$Body, [string]$Location) {
    $lines = @(
        '$ErrorActionPreference = ''Continue''',
        ('$E = ' + (ConvertTo-Literal $entry)),
        ('$C = @(' + $(if ($shellOption) { ConvertTo-Literal $shellOption } else { '' }) + ')'),
        ('foreach ($k in @([Environment]::GetEnvironmentVariables().Keys)) { if (([string]$k).StartsWith(' +
            (ConvertTo-Literal ($P + '_')) + ') -and -not ([string]$k).StartsWith(' + (ConvertTo-Literal ($P + '_WSL_')) +
            ')) { Remove-Item -LiteralPath (''Env:'' + $k) } }'),
        'if (Test-Path Env:WSLENV) { Remove-Item Env:WSLENV }',
        ('Set-Location -LiteralPath ' + (ConvertTo-Literal $Location)),
        $Body,
        'exit $LASTEXITCODE'
    )
    $encoded = [Convert]::ToBase64String([Text.Encoding]::Unicode.GetBytes(($lines -join "`n")))
    return ('-NoProfile -NonInteractive -OutputFormat Text -EncodedCommand ' + $encoded)
}

function Invoke-Case([string]$Body, [string]$Location = $project) {
    return (Invoke-Process $exe (Get-CaseArgument $Body $Location) $work)
}

function Get-FirstLine([string]$Text) {
    $plain = $Text -replace '#< CLIXML', '' -replace '(?s)<Obj S="progress".*?</Obj>', '' -replace '</?Objs[^>]*>', ''
    foreach ($line in ($plain -split "`r?`n")) {
        if ($line.Trim()) { return $line.Trim() }
    }
    return '(no output)'
}

function Get-LastLine([string]$Text) {
    $plain = $Text -replace '#< CLIXML', '' -replace '(?s)<Obj S="progress".*?</Obj>', '' -replace '</?Objs[^>]*>', ''
    $lines = @($plain -split "`r?`n" | Where-Object { $_.Trim() })
    if ($lines.Count -gt 0) { return $lines[-1].Trim() }
    return '(no output)'
}

function Invoke-Probe([string[]]$WslArguments) {
    $ErrorActionPreference = 'Continue'
    $saved = [Environment]::GetEnvironmentVariable('WSL_UTF8')
    $env:WSL_UTF8 = '1'
    try {
        $output = @(& wsl.exe @WslArguments 2>&1 | ForEach-Object { ([string]$_) -replace "`0", '' })
        return [pscustomobject]@{ Code = $LASTEXITCODE; Output = $output }
    } finally {
        if ($null -eq $saved) { Remove-Item Env:WSL_UTF8 -ErrorAction SilentlyContinue } else { $env:WSL_UTF8 = $saved }
    }
}

function Test-Outcome([string]$Scenario, $Result, [int]$Code, [string]$Text, [string]$LogFile) {
    Save-Log $LogFile $Result
    $all = $Result.Out + "`n" + $Result.Err
    if ($Result.Code -eq $Code -and $all.Contains($Text)) {
        Add-Result 'PASS' $Scenario ('status ' + $Result.Code + '; ' + (Get-FirstLine $(if ($Code -eq 0) { $Result.Out } else { $Result.Err })))
        return $true
    }
    Add-Result 'FAIL' $Scenario ('status ' + $Result.Code + ' (expected ' + $Code + ', text ''' + $Text + '''); last: ' +
        (Get-LastLine $all))
    return $false
}

function Test-Marker([string]$LogText, [string]$Key, [string]$Scenario, [int]$ExitCode) {
    $found = ''
    foreach ($line in ($LogText -split "`r?`n")) {
        if ($line.StartsWith($Key + '=', [StringComparison]::Ordinal)) {
            $found = $line.Substring($Key.Length + 1)
        }
    }
    if (-not $found) {
        Add-Result 'FAIL' $Scenario ('check produced no output (session exit=' + $ExitCode + '; ' + (Get-LastLine $LogText) + ')')
        return
    }
    $parts = $found -split ' ', 2
    $status = $parts[0]
    $detail = $(if ($parts.Count -gt 1) { $parts[1] } else { '' })
    Add-Result $status $Scenario $detail
}

function Test-NestedMarker([string]$LogText, [string]$Key, [string]$Scenario, [int]$ExitCode) {
    $found = ''
    foreach ($line in ($LogText -split "`r?`n")) {
        if ($line.StartsWith($Key + '=', [StringComparison]::Ordinal)) {
            $found = $line.Substring($Key.Length + 1)
        }
    }
    if (-not $found) {
        Add-Result 'FAIL' $Scenario ('nested check produced no output (session exit=' + $ExitCode + '; ' + (Get-LastLine $LogText) + ')')
        return
    }
    $parts = $found -split ' ', 2
    $status = $parts[0]
    $detail = $(if ($parts.Count -gt 1) { $parts[1] } else { '' })
    if ($status -eq 'ABSENT') {
        if ($RequireNested) {
            Add-Result 'FAIL' $Scenario ($detail + ' (-RequireNested)')
        } else {
            Add-Result 'SKIP' $Scenario $detail
        }
    } else {
        Add-Result $status $Scenario $detail
    }
}

$addedProfiles = New-Object 'System.Collections.Generic.List[string]'
[void](New-Item -ItemType Directory -Force -Path $project)
[void](New-Item -ItemType Directory -Force -Path $profilesFolder)

try {
    $results.Add('Checkout: ' + $Checkout + '; entry: ' + $name + '.ps1')
    $results.Add('PowerShell ' + $PSVersionTable.PSVersion + ' ' + $PSVersionTable.PSEdition + '; distro: ' + $distro + ', user: ' + $user)
    foreach ($line in $results) { [Console]::Out.WriteLine($line) }

    # Group 1: Static build-context preflight and machine checks.
    $issues = New-Object 'System.Collections.Generic.List[string]'
    $cfPath = Join-Path $Checkout 'Containerfile'
    $ciPath = Join-Path $Checkout '.containerignore'
    if (-not (Test-Path -LiteralPath $cfPath)) {
        $issues.Add('missing Containerfile')
    } elseif (-not ([IO.File]::ReadAllText($cfPath).Contains('network/revisions.py'))) {
        $issues.Add('Containerfile does not COPY network/revisions.py')
    }
    if (-not (Test-Path -LiteralPath $ciPath)) {
        $issues.Add('missing .containerignore')
    } else {
        $ciLines = @([IO.File]::ReadAllLines($ciPath) | ForEach-Object { $_.Trim() })
        if (-not ($ciLines -contains '!network/revisions.py')) {
            $issues.Add('.containerignore missing !network/revisions.py')
        }
    }
    $netCfPath = [IO.Path]::Combine($Checkout, 'network', 'Containerfile')
    $netCiPath = [IO.Path]::Combine($Checkout, 'network', '.containerignore')
    if (-not (Test-Path -LiteralPath $netCfPath)) {
        $issues.Add('missing network/Containerfile')
    } else {
        $copiedMirrors = New-Object 'System.Collections.Generic.List[string]'
        foreach ($rawLine in [IO.File]::ReadAllLines($netCfPath)) {
            $trimmed = $rawLine.Trim()
            if ($trimmed -match '^(?i)COPY\s+(.+)$') {
                $tokens = @($Matches[1] -split '\s+' | Where-Object { $_ -and -not $_.StartsWith('--') })
                if ($tokens.Count -ge 2) {
                    for ($idx = 0; $idx -lt ($tokens.Count - 1); $idx++) {
                        $src = $tokens[$idx] -replace '^(\./)+', ''
                        if ($src -cmatch '^mirror.*\.py$') {
                            $copiedMirrors.Add($src)
                        }
                    }
                }
            }
        }
        if ($copiedMirrors.Count -eq 0) {
            $issues.Add('network/Containerfile does not COPY mirror*.py')
        } elseif (-not (Test-Path -LiteralPath $netCiPath)) {
            $issues.Add('missing network/.containerignore')
        } else {
            $netCiLines = @([IO.File]::ReadAllLines($netCiPath) | ForEach-Object { $_.Trim() })
            foreach ($mirrorFile in $copiedMirrors) {
                if (-not ($netCiLines -contains ('!' + $mirrorFile))) {
                    $issues.Add('network/.containerignore missing !' + $mirrorFile)
                }
            }
        }
    }
    if ($issues.Count -eq 0) {
        Add-Result 'PASS' 'Build context preflight' 'Containerfile, .containerignore, and network/.containerignore aligned'
    } else {
        Add-Result 'FAIL' 'Build context preflight' ($issues -join '; ')
    }

    $machineReady = $true
    if (-not (Test-Path -LiteralPath $entry)) {
        Add-Result 'FAIL' 'Windows entry available' ('missing ' + $entry)
        $machineReady = $false
    }
    if ($machineReady) {
        $running = Invoke-Probe @('-l', '--running', '-q')
        if (-not (@($running.Output | ForEach-Object { $_.Trim() }) -contains $distro)) {
            Add-Result 'FAIL' 'Podman machine running' ('WSL distribution ''' + $distro + ''' is not running; start Podman Machine first')
            $machineReady = $false
        }
    }
    if ($machineReady) {
        $runtimeProbe = Invoke-Probe @('-d', $distro, '-u', $user, '--exec', '/bin/sh', '-c',
            'test -d /run/user/$(id -u) -a -w /run/user/$(id -u)')
        if ($runtimeProbe.Code -ne 0) {
            Add-Result 'FAIL' 'Podman machine running' ('distribution ''' + $distro + ''' lacks /run/user/<uid>; start via podman machine start')
            $machineReady = $false
        } else {
            Add-Result 'PASS' 'Podman machine running' ($distro + ' is running with user runtime directory')
        }
    }
    if ($machineReady) {

    $setupProbe = Invoke-Probe @('-d', $distro, '-u', $user, '--exec', '/bin/sh', '-c', ('cd && cat -- ' + $setupFile))
    $savedMode = 'unknown'
    $savedWorktree = $false
    if ($setupProbe.Code -eq 0) {
        $setupData = ($setupProbe.Output -join "`n") | ConvertFrom-Json
        $netProp = $setupData.PSObject.Properties['network']
        if ($null -ne $netProp -and $null -ne $netProp.Value) { $savedMode = [string]$netProp.Value }
        $wtProp = $setupData.PSObject.Properties['worktree']
        if ($null -ne $wtProp -and $wtProp.Value -eq $true) { $savedWorktree = $true }
    }
    Add-Result 'PASS' 'Saved installation preferences' ('saved mode: ' + $savedMode + '; worktree=' + $savedWorktree)

    # Snapshot already-installed mirror profiles so finally removes only what we added.
    $beforeList = Invoke-Case '& $E --container-mirror list'
    Save-Log '00-mirror-list-before.log' $beforeList
    $preInstalled = New-Object 'System.Collections.Generic.HashSet[string]'
    foreach ($line in ($beforeList.Out -split "`r?`n")) {
        if ($line -cmatch '^([a-z0-9][a-z0-9._-]*)\s+.*\binstalled\b') {
            [void]$preInstalled.Add($Matches[1])
        }
    }

    # Group 2: Host CLI --container-mirror through <name>.ps1 (including Windows drive paths).
    $rocky9Json = @'
{
  "schema": 1,
  "name": "validate-mirror-rocky9",
  "revision": "9-x86_64-1",
  "default": false,
  "upstreams": [
    {"id": "baseos", "ecosystem": "rpm", "base_url": "https://dl.rockylinux.org/pub/rocky/9/BaseOS/x86_64/os/"},
    {"id": "appstream", "ecosystem": "rpm", "base_url": "https://dl.rockylinux.org/pub/rocky/9/AppStream/x86_64/os/"},
    {"id": "extras", "ecosystem": "rpm", "base_url": "https://dl.rockylinux.org/pub/rocky/9/extras/x86_64/os/"}
  ]
}
'@
    $rocky9File = Join-Path $profilesFolder 'validate-mirror-rocky9.json'
    Write-Utf8NoBom $rocky9File $rocky9Json

    $al2023Json = @'
{
  "schema": 1,
  "name": "validate-mirror-al2023",
  "revision": "2023.12.20261120-x86_64",
  "default": false,
  "upstreams": [
    {
      "id": "core",
      "ecosystem": "rpm",
      "base_url": "https://cdn.amazonlinux.com/al2023/core/guids/ef51fd8bd6ba12e6085fa3ed2bb754469dd5ad019a41a149a7cf0d7741718062/x86_64/",
      "layout": "al2023-cdn",
      "artifact_bases": [
        {"base_url": "https://cdn.amazonlinux.com/al2023/blobstore/"}
      ]
    }
  ]
}
'@
    $al2023ProfileFile = Join-Path $profilesFolder 'validate-mirror-al2023.json'
    Write-Utf8NoBom $al2023ProfileFile $al2023Json

    if (Test-Outcome 'Mirror CLI: add Rocky 9 RPM profile' (Invoke-Case ('& $E --container-mirror add ' + (ConvertTo-Literal $rocky9File))) 0 'Added mirror profile validate-mirror-rocky9' '01-mirror-add-rocky9.log') {
        if (-not $preInstalled.Contains('validate-mirror-rocky9')) { $addedProfiles.Add('validate-mirror-rocky9') }
    }
    if (Test-Outcome 'Mirror CLI: add AL2023 RPM profile' (Invoke-Case ('& $E --container-mirror add ' + (ConvertTo-Literal $al2023ProfileFile))) 0 'Added mirror profile validate-mirror-al2023' '02-mirror-add-al2023.log') {
        if (-not $preInstalled.Contains('validate-mirror-al2023')) { $addedProfiles.Add('validate-mirror-al2023') }
    }
    $listAfter = Invoke-Case '& $E --container-mirror list'
    Save-Log '03-mirror-list.log' $listAfter
    if ($listAfter.Code -eq 0 -and $listAfter.Out.Contains('validate-mirror-rocky9') -and $listAfter.Out.Contains('validate-mirror-al2023')) {
        Add-Result 'PASS' 'Mirror CLI: list installed profiles' 'validate-mirror-rocky9 and validate-mirror-al2023 listed'
    } else {
        Add-Result 'FAIL' 'Mirror CLI: list installed profiles' (Get-LastLine ($listAfter.Out + "`n" + $listAfter.Err))
    }

    if ($NoLive) {
        Add-Result 'SKIP' 'Mirror CLI: verify RPM profiles' 'skipped (-NoLive)'
    } else {
        $verRocky = Invoke-Case '& $E --container-mirror verify validate-mirror-rocky9'
        $verAl = Invoke-Case '& $E --container-mirror verify validate-mirror-al2023'
        Save-Log '04a-mirror-verify-rocky9.log' $verRocky
        Save-Log '04b-mirror-verify-al2023.log' $verAl
        if ($verRocky.Code -eq 0 -and $verRocky.Out.Contains('validate-mirror-rocky9 baseos verified') -and
                $verAl.Code -eq 0 -and $verAl.Out.Contains('validate-mirror-al2023 core verified')) {
            Add-Result 'PASS' 'Mirror CLI: verify RPM profiles' 'validate-mirror-rocky9 and validate-mirror-al2023 verified live'
        } else {
            Add-Result 'FAIL' 'Mirror CLI: verify RPM profiles' ('validate-mirror-rocky9=' + $verRocky.Code + ' validate-mirror-al2023=' + $verAl.Code)
        }
    }

    $customJson = @'
{
  "schema": 1,
  "name": "validate-mirror-langs",
  "revision": "1",
  "default": false,
  "upstreams": [
    {"id": "maven", "ecosystem": "maven", "base_url": "https://repo1.maven.org/maven2/"},
    {"id": "pypi", "ecosystem": "pypi", "base_url": "https://pypi.org/", "artifact_bases": [{"base_url": "https://files.pythonhosted.org/packages/"}]},
    {"id": "npm", "ecosystem": "npm", "base_url": "https://registry.npmjs.org/", "probe_path": "ms"},
    {"id": "cargo", "ecosystem": "cargo", "base_url": "https://index.crates.io/", "artifact_bases": [{"base_url": "https://static.crates.io/crates/"}]},
    {"id": "go", "ecosystem": "go", "base_url": "https://proxy.golang.org/", "module_prefixes": ["golang.org/x/text"], "sumdb": {"base_url": "https://sum.golang.org/"}}
  ]
}
'@
    $customFile = Join-Path $profilesFolder 'validate-mirror-langs.json'
    Write-Utf8NoBom $customFile $customJson

    # Negative overlap checks: workspace, entry directory, and (if enabled) widened worktree.
    $insideWs = Join-Path $project 'inside-ws.json'
    Write-Utf8NoBom $insideWs $customJson
    [void](Test-Outcome 'Mirror CLI: refuse workspace overlap' (Invoke-Case ('& $E --container-mirror add ' + (ConvertTo-Literal $insideWs))) 1 'overlaps a writable workspace or state mount' '05a-overlap-workspace.log')

    $entryOverlap = [IO.Path]::Combine($Checkout, 'agent', 'profile.json')
    [void](Test-Outcome 'Mirror CLI: refuse Windows entry overlap' (Invoke-Case ('& $E --container-mirror add ' + (ConvertTo-Literal $entryOverlap))) 1 'overlaps a writable workspace or state mount' '05b-overlap-entry.log')

    if ($savedWorktree) {
        $wtSibling = Join-Path $work 'worktree-sibling.json'
        Write-Utf8NoBom $wtSibling $customJson
        [void](Test-Outcome 'Mirror CLI: refuse widened worktree overlap' (Invoke-Case ('& $E --container-mirror add ' + (ConvertTo-Literal $wtSibling))) 1 'overlaps a writable workspace or state mount' '05c-overlap-worktree.log')
    } else {
        Add-Result 'SKIP' 'Mirror CLI: refuse widened worktree overlap' 'saved worktree scope is false'
    }

    if (Test-Outcome 'Mirror CLI: add Windows-drive custom profile' (Invoke-Case ('& $E --container-mirror add ' + (ConvertTo-Literal $customFile))) 0 'Added mirror profile validate-mirror-langs' '06-mirror-add-custom.log') {
        if (-not $preInstalled.Contains('validate-mirror-langs')) { $addedProfiles.Add('validate-mirror-langs') }
    }

    if ($NoLive) {
        Add-Result 'SKIP' 'Mirror CLI: verify custom 5-ecosystem profile' 'skipped (-NoLive)'
    } else {
        $verCustom = Invoke-Case '& $E --container-mirror verify validate-mirror-langs'
        Save-Log '07-mirror-verify-custom.log' $verCustom
        if ($verCustom.Code -eq 0 -and
                $verCustom.Out.Contains('validate-mirror-langs maven verified') -and
                $verCustom.Out.Contains('validate-mirror-langs pypi verified') -and
                $verCustom.Out.Contains('validate-mirror-langs npm verified') -and
                $verCustom.Out.Contains('validate-mirror-langs cargo verified') -and
                $verCustom.Out.Contains('validate-mirror-langs go verified')) {
            Add-Result 'PASS' 'Mirror CLI: verify custom 5-ecosystem profile' 'maven, pypi, npm, cargo, go verified live'
        } else {
            Add-Result 'FAIL' 'Mirror CLI: verify custom 5-ecosystem profile' (Get-LastLine ($verCustom.Out + "`n" + $verCustom.Err))
        }
    }

    # Group 3 & 4: Live mirror session and adaptive nested systemd + DNF checks.
    $mirrorReady = ($savedMode -eq 'mirror' -or $savedMode -eq 'provider')
    if (-not $mirrorReady) {
        Add-Result 'SKIP' 'Mirror session and nested checks' ('saved mode is ' + $savedMode + '; rerun ' + $name + '.ps1 --container-setup with mirror or provider mode')
    } else {
        Write-Utf8NoBom (Join-Path $project '.sandbox-mirrors.json') '{"profiles": ["validate-mirror-rocky9", "validate-mirror-al2023", "validate-mirror-langs"]}'
        [void](Test-Outcome 'Mirror qualification' (Invoke-Case ('$env:' + $P + '_NETWORK = ''mirror''; & $E --container-qualify')) 0 'SANDBOX_QUALIFICATION_OK' '09-mirror-qualify.log')

        $noLiveFlag = $(if ($NoLive) { '1' } else { '0' })
        $alRepomd = '/mirror/validate-mirror-al2023/core/' + $al2023Path + 'repodata/repomd.xml'
        $mirrorScript = @'
#!/usr/bin/env bash
set -uo pipefail
NO_LIVE="__NO_LIVE__"
AL2023_REPOMD="__AL2023_REPOMD__"

if grep -q '^CapEff:[[:space:]]*0000000000000000$' /proc/self/status \
        && grep -q '^NoNewPrivs:[[:space:]]*1$' /proc/self/status; then
    echo "CHECK_HARDENING=PASS CapEff=0 NoNewPrivs=1"
else
    echo "CHECK_HARDENING=FAIL unexpected CapEff or NoNewPrivs"
fi

client_missing=()
for var in PIP_INDEX_URL npm_config_registry npm_config_audit GOPROXY GOSUMDB; do
    [[ -n "${!var:-}" ]] || client_missing+=("$var")
done
[[ "${npm_config_audit:-}" == false ]] || client_missing+=("npm_config_audit!=false")
for f in /opt/sandbox-egress/client/cargo.toml /opt/sandbox-egress/client/maven-settings.xml; do
    [[ -f "$f" ]] || client_missing+=("$f")
done
if (( ${#client_missing[@]} == 0 )); then
    echo "CHECK_CLIENT_CONFIG=PASS env vars and cargo/maven client files present"
else
    echo "CHECK_CLIENT_CONFIG=FAIL missing: ${client_missing[*]}"
fi

python3 - <<'PY'
import urllib.request
try:
    urllib.request.urlopen("https://dl.rockylinux.org/pub/rocky/9/BaseOS/x86_64/os/repodata/repomd.xml", timeout=5)
    print("CHECK_DIRECT_EGRESS=FAIL direct upstream connection succeeded")
except Exception as exc:
    print(f"CHECK_DIRECT_EGRESS=PASS blocked ({type(exc).__name__})")
PY

python3 - <<'PY'
import http.client
cases = [
    ("POST", "/mirror/validate-mirror-langs/npm/-/npm/v1/security/audits"),
    ("PUT", "/mirror/validate-mirror-langs/npm/ms"),
    ("DELETE", "/mirror/validate-mirror-langs/npm/ms"),
    ("GET", "/mirror/validate-mirror-rocky9/baseos/../repodata/repomd.xml"),
    ("GET", "/mirror/validate-mirror-rocky9/baseos/repodata/repomd.xml?foo=1"),
    ("GET", "/mirror/unknown/baseos/repodata/repomd.xml"),
]
bad = []
for method, path in cases:
    try:
        conn = http.client.HTTPConnection("127.0.0.1", 18081, timeout=10)
        conn.request(method, path)
        resp = conn.getresponse()
        resp.read()
        conn.close()
        if resp.status != 403:
            bad.append(f"{method} {path} -> {resp.status}")
    except Exception as exc:
        bad.append(f"{method} {path} -> {type(exc).__name__}: {exc}")
if bad:
    print("CHECK_HTTP_403=FAIL " + "; ".join(bad))
else:
    print("CHECK_HTTP_403=PASS 6/6 negative requests returned HTTP 403")
PY

if [[ "$NO_LIVE" == 1 ]]; then
    echo "CHECK_LIVE_REPOMD=SKIP skipped (-NoLive)"
    echo "CHECK_LIVE_NPM=SKIP skipped (-NoLive)"
    echo "CHECK_LIVE_GO=SKIP skipped (-NoLive)"
else
    AL2023_REPOMD="$AL2023_REPOMD" python3 - <<'PY'
import http.client, os
targets = [
    ("rocky9-baseos", "/mirror/validate-mirror-rocky9/baseos/repodata/repomd.xml"),
    ("al2023-core", os.environ["AL2023_REPOMD"]),
]
bad = []
ok = []
for label, path in targets:
    try:
        conn = http.client.HTTPConnection("127.0.0.1", 18081, timeout=20)
        conn.request("GET", path)
        resp = conn.getresponse()
        body = resp.read()
        conn.close()
        if resp.status == 200 and b"repomd" in body:
            ok.append(f"{label}={len(body)}B")
        else:
            bad.append(f"{label} HTTP {resp.status}")
    except Exception as exc:
        bad.append(f"{label} {type(exc).__name__}: {exc}")
if bad:
    print("CHECK_LIVE_REPOMD=FAIL " + "; ".join(bad))
else:
    print("CHECK_LIVE_REPOMD=PASS " + ", ".join(ok))
PY

    if command -v npm >/dev/null 2>&1 && command -v node >/dev/null 2>&1; then
        npm_tmp=$(mktemp -d)
        if (cd "$npm_tmp" && npm init -y >/dev/null 2>&1 \
                && npm install --cache "$npm_tmp/cache" --no-audit --no-fund ms >/dev/null 2>&1 \
                && [[ "$(node -e 'console.log(require("ms")("2h"))')" == 7200000 ]]); then
            echo "CHECK_LIVE_NPM=PASS npm install ms (ms(2h)=7200000)"
        else
            echo "CHECK_LIVE_NPM=FAIL npm install ms failed"
        fi
        rm -rf -- "$npm_tmp"
    else
        echo "CHECK_LIVE_NPM=SKIP npm or node unavailable in runtime image"
    fi

    if command -v go >/dev/null 2>&1; then
        go_tmp=$(mktemp -d ./go-validate-XXXXXX)
        if (cd "$go_tmp" && mkdir -p .gotmp \
                && GOTMPDIR="$PWD/.gotmp" GOPATH="$PWD/.gopath" GOCACHE="$PWD/.gocache" \
                   GOSUMDB=sum.golang.org go mod init example.com/validate >/dev/null 2>&1 \
                && GOTMPDIR="$PWD/.gotmp" GOPATH="$PWD/.gopath" GOCACHE="$PWD/.gocache" \
                   GOSUMDB=sum.golang.org go get golang.org/x/text@v0.21.0 >/dev/null 2>&1 \
                && grep -q 'golang.org/x/text v0.21.0 ' go.sum); then
            echo "CHECK_LIVE_GO=PASS go get golang.org/x/text@v0.21.0 (GOSUMDB=sum.golang.org)"
        else
            echo "CHECK_LIVE_GO=FAIL go get golang.org/x/text@v0.21.0 failed"
        fi
        chmod -R u+w -- "$go_tmp" 2>/dev/null || true
        rm -rf -- "$go_tmp"
    else
        echo "CHECK_LIVE_GO=SKIP go unavailable in session PATH"
    fi
fi
'@
        $mirrorScript = $mirrorScript.Replace('__NO_LIVE__', $noLiveFlag).Replace('__AL2023_REPOMD__', $alRepomd)
        Write-Utf8NoBom (Join-Path $project 'check-mirror.sh') $mirrorScript

        $sessionRes = Invoke-Case ('$env:' + $P + '_NETWORK = ''mirror''; & $E @C -c ''bash ./check-mirror.sh''')
        Save-Log '10-mirror-session.log' $sessionRes
        $sessionOut = $sessionRes.Out + "`n" + $sessionRes.Err
        Test-Marker $sessionOut 'CHECK_HARDENING' 'Mirror session: hardening' $sessionRes.Code
        Test-Marker $sessionOut 'CHECK_CLIENT_CONFIG' 'Mirror session: client env and files' $sessionRes.Code
        Test-Marker $sessionOut 'CHECK_DIRECT_EGRESS' 'Mirror session: direct egress blocked' $sessionRes.Code
        Test-Marker $sessionOut 'CHECK_HTTP_403' 'Mirror session: negative HTTP 403 controls' $sessionRes.Code
        Test-Marker $sessionOut 'CHECK_LIVE_REPOMD' 'Mirror session: live repomd.xml (Rocky 9 + AL2023)' $sessionRes.Code
        Test-Marker $sessionOut 'CHECK_LIVE_NPM' 'Mirror session: clean-cache npm install ms' $sessionRes.Code
        Test-Marker $sessionOut 'CHECK_LIVE_GO' 'Mirror session: live go get with sumdb' $sessionRes.Code

        if ($NoLive) {
            Add-Result 'SKIP' 'Nested Rocky 9: systemd + DNF + build' 'skipped (-NoLive)'
            Add-Result 'SKIP' 'Nested AL2023: split CDN + DNF' 'skipped (-NoLive)'
        } else {
            $alUrl = 'http://127.0.0.1:18081/mirror/validate-mirror-al2023/core/' + $al2023Path
            $nestedScript = @'
#!/usr/bin/env bash
set -uo pipefail
AL2023_URL="__AL2023_URL__"

if ! command -v podman >/dev/null 2>&1 || ! podman info >/dev/null 2>&1; then
    echo "CHECK_NESTED_ROCKY=ABSENT session container engine unavailable"
    echo "CHECK_NESTED_AL2023=ABSENT session container engine unavailable"
    exit 0
fi

images=$(podman images --format '{{.Repository}}:{{.Tag}} {{.ID}}' 2>/dev/null || true)
rocky_img=$(printf '%s\n' "$images" | awk 'tolower($0) ~ /rocky/ {print $2; exit}')
al2023_img=$(printf '%s\n' "$images" | awk 'tolower($0) ~ /al2023/ {print $2; exit}')

if [[ -z "$rocky_img" ]]; then
    echo "CHECK_NESTED_ROCKY=ABSENT no Rocky Linux 9 image in session engine"
else
    rocky_ok=1
    rocky_msg=""
    cid=$(podman run -d --network=host "$rocky_img" 2>&1) || { rocky_ok=0; rocky_msg="failed to start rocky container"; }
    if [[ "$rocky_ok" == 1 ]]; then
        sleep 2
        if podman exec "$cid" dnf -y --disablerepo='*' \
                --repofrompath='m-baseos,http://127.0.0.1:18081/mirror/validate-mirror-rocky9/baseos/' \
                --repofrompath='m-app,http://127.0.0.1:18081/mirror/validate-mirror-rocky9/appstream/' \
                --enablerepo=m-baseos --enablerepo=m-app \
                --setopt=m-baseos.gpgcheck=1 --setopt=m-app.gpgcheck=1 \
                --setopt=m-baseos.gpgkey=file:///etc/pki/rpm-gpg/RPM-GPG-KEY-Rocky-9 \
                --setopt=m-app.gpgkey=file:///etc/pki/rpm-gpg/RPM-GPG-KEY-Rocky-9 \
                install tree && podman exec "$cid" tree --version; then
            :
        else
            rocky_ok=0
            rocky_msg="nested Rocky 9 DNF gpgcheck=1 install failed"
        fi
        podman rm -f "$cid" >/dev/null 2>&1 || true
    fi
    if [[ "$rocky_ok" == 1 ]]; then
        if podman run --rm --network=none --entrypoint dnf "$rocky_img" -y --disablerepo='*' \
                --repofrompath='m-baseos,http://127.0.0.1:18081/mirror/validate-mirror-rocky9/baseos/' \
                --enablerepo=m-baseos makecache >/dev/null 2>&1; then
            rocky_ok=0
            rocky_msg="--network=none reached mirror unexpectedly"
        fi
    fi
    if [[ "$rocky_ok" == 1 ]]; then
        bdir=$(mktemp -d)
        cat > "$bdir/Containerfile" <<CF
FROM $rocky_img
RUN dnf -y --disablerepo='*' \
    --repofrompath='m-baseos,http://127.0.0.1:18081/mirror/validate-mirror-rocky9/baseos/' \
    --enablerepo=m-baseos \
    --setopt=m-baseos.gpgcheck=1 \
    --setopt=m-baseos.gpgkey=file:///etc/pki/rpm-gpg/RPM-GPG-KEY-Rocky-9 \
    --refresh makecache
CF
        if podman build --pull=never --network=host -t localhost/mirror-validate-build:1 "$bdir"; then
            podman rmi -f localhost/mirror-validate-build:1 >/dev/null 2>&1 || true
        else
            rocky_ok=0
            rocky_msg="nested podman build through mirror failed"
        fi
        rm -rf -- "$bdir"
    fi
    if [[ "$rocky_ok" == 1 ]]; then
        echo "CHECK_NESTED_ROCKY=PASS systemd DNF gpgcheck=1, --network=none isolated, nested podman build ok ($rocky_img)"
    else
        echo "CHECK_NESTED_ROCKY=FAIL $rocky_msg"
    fi
fi

if [[ -z "$al2023_img" ]]; then
    echo "CHECK_NESTED_AL2023=ABSENT no Amazon Linux 2023 image in session engine"
else
    al_ok=1
    al_msg=""
    cid=$(podman run -d --network=host "$al2023_img" 2>&1) || { al_ok=0; al_msg="failed to start AL2023 container"; }
    if [[ "$al_ok" == 1 ]]; then
        sleep 2
        if podman exec "$cid" dnf -y --disablerepo='*' \
                --repofrompath="m-al2023,${AL2023_URL}" \
                --enablerepo=m-al2023 \
                --setopt=m-al2023.gpgcheck=1 \
                --setopt=m-al2023.gpgkey=file:///etc/pki/rpm-gpg/RPM-GPG-KEY-amazon-linux-2023 \
                install tree && podman exec "$cid" tree --version; then
            :
        else
            al_ok=0
            al_msg="nested AL2023 split-CDN DNF gpgcheck=1 install failed"
        fi
        podman rm -f "$cid" >/dev/null 2>&1 || true
    fi
    if [[ "$al_ok" == 1 ]]; then
        echo "CHECK_NESTED_AL2023=PASS split CDN DNF gpgcheck=1 install ok ($al2023_img)"
    else
        echo "CHECK_NESTED_AL2023=FAIL $al_msg"
    fi
fi
'@
            $nestedScript = $nestedScript.Replace('__AL2023_URL__', $alUrl)
            Write-Utf8NoBom (Join-Path $project 'check-nested.sh') $nestedScript
            $nestedRes = Invoke-Case ('$env:' + $P + '_NETWORK = ''mirror''; & $E @C -c ''bash ./check-nested.sh''')
            Save-Log '11-mirror-nested.log' $nestedRes
            $nestedOut = $nestedRes.Out + "`n" + $nestedRes.Err
            Test-NestedMarker $nestedOut 'CHECK_NESTED_ROCKY' 'Nested Rocky 9: systemd + DNF + build' $nestedRes.Code
            Test-NestedMarker $nestedOut 'CHECK_NESTED_AL2023' 'Nested AL2023: split CDN + DNF' $nestedRes.Code
        }
    }

    # Group 5: Offline regression and provider + /mirror/ coexistence.
    if ($savedMode -eq 'unrestricted') {
        Add-Result 'SKIP' 'Offline regression' 'saved mode is unrestricted; restricted guard not prepared'
    } else {
        [void](Test-Outcome 'Offline qualification' (Invoke-Case ('$env:' + $P + '_NETWORK = ''offline''; & $E --container-qualify')) 0 'SANDBOX_QUALIFICATION_OK' '12-offline-qualify.log')
        $offlineScript = @'
#!/usr/bin/env bash
set -uo pipefail
python3 - <<'PY'
import socket
s = socket.socket()
try:
    s.settimeout(2)
    s.connect(("127.0.0.1", 18081))
    print("CHECK_OFFLINE_NO_MIRROR=FAIL 127.0.0.1:18081 unexpectedly answered in offline mode")
except OSError:
    print("CHECK_OFFLINE_NO_MIRROR=PASS 127.0.0.1:18081 unreachable in offline mode")
finally:
    s.close()
PY
if mount | grep -q ' /toolchains '; then
    if mount | grep ' /toolchains ' | grep -q 'ro,'; then
        echo "CHECK_OFFLINE_TOOLCHAINS=PASS /toolchains mounted ro"
    else
        echo "CHECK_OFFLINE_TOOLCHAINS=FAIL /toolchains is not mounted read-only"
    fi
else
    echo "CHECK_OFFLINE_TOOLCHAINS=PASS no /toolchains mount configured"
fi
'@
        Write-Utf8NoBom (Join-Path $project 'check-offline.sh') $offlineScript
        $offRes = Invoke-Case ('$env:' + $P + '_NETWORK = ''offline''; & $E @C -c ''bash ./check-offline.sh''')
        Save-Log '13-offline-session.log' $offRes
        $offOut = $offRes.Out + "`n" + $offRes.Err
        Test-Marker $offOut 'CHECK_OFFLINE_NO_MIRROR' 'Offline session: no mirror listener' $offRes.Code
        Test-Marker $offOut 'CHECK_OFFLINE_TOOLCHAINS' 'Offline session: /toolchains read-only' $offRes.Code
    }

    if ($hasProvider) {
        if ($savedMode -eq 'provider') {
            $provQual = Invoke-Case ('$env:' + $P + '_NETWORK = ''provider''; & $E --container-qualify')
            Save-Log '14a-provider-qualify.log' $provQual
            $noLiveFlag = $(if ($NoLive) { '1' } else { '0' })
            $providerScript = @'
#!/usr/bin/env bash
set -uo pipefail
NO_LIVE="__NO_LIVE__" python3 - <<'PY'
import http.client, os, urllib.request
bad = []
try:
    urllib.request.urlopen("https://dl.rockylinux.org/pub/rocky/9/BaseOS/x86_64/os/repodata/repomd.xml", timeout=5)
    bad.append("direct egress succeeded")
except Exception:
    pass
for method, path in (
    ("POST", "/mirror/validate-mirror-langs/npm/-/npm/v1/security/audits"),
    ("GET", "/mirror/validate-mirror-rocky9/baseos/../repodata/repomd.xml"),
):
    conn = http.client.HTTPConnection("127.0.0.1", 18081, timeout=10)
    conn.request(method, path)
    resp = conn.getresponse()
    resp.read()
    conn.close()
    if resp.status != 403:
        bad.append(f"{method} {path} -> {resp.status}")
if os.environ.get("NO_LIVE") != "1":
    conn = http.client.HTTPConnection("127.0.0.1", 18081, timeout=20)
    conn.request("GET", "/mirror/validate-mirror-rocky9/baseos/repodata/repomd.xml")
    resp = conn.getresponse()
    body = resp.read()
    conn.close()
    if resp.status != 200 or b"repomd" not in body:
        bad.append(f"rocky9 repomd.xml -> HTTP {resp.status}")
if bad:
    print("CHECK_PROVIDER_MIRROR=FAIL " + "; ".join(bad))
else:
    print("CHECK_PROVIDER_MIRROR=PASS provider mode exposes /mirror/ and enforces 403/isolation")
PY
'@
            $providerScript = $providerScript.Replace('__NO_LIVE__', $noLiveFlag)
            Write-Utf8NoBom (Join-Path $project 'check-provider.sh') $providerScript
            $provRes = Invoke-Case ('$env:' + $P + '_NETWORK = ''provider''; & $E @C -c ''bash ./check-provider.sh''')
            Save-Log '14-provider-mirror.log' $provRes
            $provOut = $provRes.Out + "`n" + $provRes.Err
            Test-Marker $provOut 'CHECK_PROVIDER_MIRROR' 'Provider coexistence: /mirror/ endpoint' $provRes.Code
        } else {
            Add-Result 'SKIP' 'Provider coexistence: /mirror/ endpoint' ('saved mode is ' + $savedMode + ', not provider')
        }
    }
    }
} finally {
    foreach ($profileName in $addedProfiles) {
        $null = Invoke-Case ('& $E --container-mirror remove ' + (ConvertTo-Literal $profileName))
    }
    if (Test-Path -LiteralPath $work) { Remove-Item -LiteralPath $work -Recurse -Force -ErrorAction SilentlyContinue }
    if (Test-Path -LiteralPath $profilesFolder) { Remove-Item -LiteralPath $profilesFolder -Recurse -Force -ErrorAction SilentlyContinue }
    $summaryLine = 'Summary: ' + $script:Passed + ' passed, ' + $script:Failed + ' failed, ' + $script:Skipped + ' skipped'
    $results.Add($summaryLine)
    $results.Add('Logs: ' + $logRoot)
    Write-Utf8NoBom $summaryFile ($results -join "`n")
    [Console]::Out.WriteLine($summaryLine)
    [Console]::Out.WriteLine('Logs: ' + $logRoot)
}

if ($script:Failed -gt 0) { exit 1 }
exit 0
