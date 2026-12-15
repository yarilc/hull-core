# End-to-end host smoke test for hull-core on Windows (PowerShell 5.1 and 7).
#
# Run on a Windows host after `.\hull-core.ps1 --hull-setup` (or `--hull-install`):
#   .\tests\smoke-windows.ps1 [-Checkout <dir>] [-Command <path>] [-Machine <name>] [-Output <file>]
#
# Uses a single Podman Machine lease (launcher/windows/machine.ps1) so all cases
# share one running WSL Podman machine and release it cleanly on exit. Creates
# only disposable folders beside the checkout and removes temporary host and
# guest data afterwards without modifying operator configuration or existing
# skills.
# ASCII only: Windows PowerShell 5.1 reads files without a BOM as ANSI.
param(
    [string]$Checkout = (Split-Path -Parent $PSScriptRoot),
    [string]$Command = '',
    [string]$Machine = '',
    [string]$Output = ''
)
Set-StrictMode -Version 3
$ErrorActionPreference = 'Stop'

$Checkout = (Resolve-Path -LiteralPath $Checkout).ProviderPath
$versionPath = [IO.Path]::Combine($Checkout, 'VERSION')
$machineHelper = [IO.Path]::Combine($Checkout, 'launcher', 'windows', 'machine.ps1')
if (-not [IO.File]::Exists($versionPath) -or -not [IO.File]::Exists($machineHelper)) {
    [Console]::Error.WriteLine('smoke-windows: ' + $Checkout + ' does not look like a hull-core checkout.')
    exit 2
}

$onWindows = [Environment]::OSVersion.Platform -eq [PlatformID]::Win32NT
if (-not $onWindows) {
    [Console]::Error.WriteLine('smoke-windows: run this smoke test natively on Windows (PowerShell 5.1 or 7).')
    exit 2
}

$script:Prefix = 'hull-core-smoke'
$entryName = 'hull-core.ps1'
$entryPath = if ([string]::IsNullOrEmpty($Command)) { [IO.Path]::Combine($Checkout, $entryName) } else { $Command }
$exe = (Get-Process -Id $PID).Path
$expectedVersion = 'hull-core ' + ([IO.File]::ReadAllText($versionPath, [Text.Encoding]::UTF8)).Trim()
$runId = [string]$PID + '-' + [guid]::NewGuid().ToString('N').Substring(0, 8)

$localData = [Environment]::GetEnvironmentVariable('LOCALAPPDATA')
if ([string]::IsNullOrEmpty($localData)) { $localData = [Environment]::GetFolderPath('LocalApplicationData') }
$installedEntry = if (-not [string]::IsNullOrEmpty($localData)) {
    [IO.Path]::GetFullPath([IO.Path]::Combine($localData, 'Programs', 'hull-core', $entryName))
} else {
    ''
}

if ([string]::IsNullOrEmpty($Output)) {
    $Output = [IO.Path]::Combine([IO.Path]::GetTempPath(),
        'hull-core-smoke-windows-' + $PSVersionTable.PSEdition + '.txt')
} else {
    $Output = $ExecutionContext.SessionState.Path.GetUnresolvedProviderPathFromPSPath($Output)
}

$script:ReportLines = New-Object 'System.Collections.Generic.List[string]'
$script:PassCount = 0
$script:FailCount = 0
$script:SkipCount = 0

function Write-LogLine([string]$Line) {
    $script:ReportLines.Add($Line)
    [Console]::Out.WriteLine($Line)
}

function Add-Result([string]$Outcome, [string]$Scenario, [string]$Detail) {
    switch ($Outcome) {
        'PASS' { $script:PassCount++ }
        'FAIL' { $script:FailCount++ }
        'SKIP' { $script:SkipCount++ }
    }
    Write-LogLine ('RESULT ' + $Outcome + ' ' + $Scenario + ': ' + $Detail)
}

function Save-Report {
    $utf8NoBom = New-Object Text.UTF8Encoding($false)
    [IO.File]::WriteAllText($Output, (($script:ReportLines -join "`n") + "`n"), $utf8NoBom)
}

function Get-Setting([string]$Name) {
    $value = [Environment]::GetEnvironmentVariable($Name)
    if ([string]::IsNullOrEmpty($value)) { return $null }
    return $value
}

function Exit-Entry([string]$Message) {
    Add-Result 'FAIL' 'prerequisite' ($script:Prefix + ': ' + $Message)
    $total = $script:PassCount + $script:FailCount + $script:SkipCount
    Write-LogLine ('=== SUMMARY pass=' + $script:PassCount + ' fail=' + $script:FailCount +
        ' skip=' + $script:SkipCount + ' total=' + $total + ' ===')
    Write-LogLine ('Report saved to: ' + $Output)
    Save-Report
    exit 1
}

. $machineHelper

$machineOverride = if (-not [string]::IsNullOrEmpty($Machine)) { $Machine } else { Get-Setting 'HULL_CORE_WINDOWS_MACHINE' }
$distroOverride = Get-Setting 'HULL_CORE_WSL_DISTRO'
$userOverride = Get-Setting 'HULL_CORE_WSL_USER'
$installOverride = Get-Setting 'HULL_CORE_WSL_INSTALLATION'
$machineName = Resolve-MachineName ([string]$machineOverride) ([string]$distroOverride)

function ConvertTo-Literal([string]$Text) {
    return "'" + $Text.Replace("'", "''") + "'"
}

function ConvertTo-Base64([string]$Text) {
    return [Convert]::ToBase64String([Text.Encoding]::UTF8.GetBytes($Text))
}

function Get-CleanText([string]$Text) {
    if ([string]::IsNullOrEmpty($Text)) { return '' }
    $plain = $Text -replace '#< CLIXML', '' -replace '(?s)<Obj S="progress".*?</Obj>', '' -replace '</?Objs[^>]*>', ''
    return $plain
}

function Get-FirstLine([string]$Text) {
    $plain = Get-CleanText $Text
    foreach ($line in ($plain -split "`r?`n")) {
        if ($line.Trim()) { return $line.Trim() }
    }
    return '(no output)'
}

function Get-LastLine([string]$Text) {
    $plain = Get-CleanText $Text
    $lines = @($plain -split "`r?`n" | Where-Object { $_.Trim() })
    if ($lines.Count -gt 1) { return ' | last: ' + $lines[-1].Trim() }
    return ''
}

function Invoke-HostProcess([string]$FileName, [string]$ArgumentLine, [string]$Directory) {
    $info = New-Object System.Diagnostics.ProcessStartInfo
    $info.FileName = $FileName
    $info.Arguments = $ArgumentLine
    $info.WorkingDirectory = $Directory
    $info.UseShellExecute = $false
    $info.RedirectStandardInput = $true
    $info.RedirectStandardOutput = $true
    $info.RedirectStandardError = $true
    $process = [System.Diagnostics.Process]::Start($info)
    try {
        $process.StandardInput.Close()
        $outTask = $process.StandardOutput.ReadToEndAsync()
        $errTask = $process.StandardError.ReadToEndAsync()
        if (-not $process.WaitForExit(600000)) {
            $process.Kill()
            return [pscustomobject]@{ Code = -1; Out = ''; Err = 'timed out after 600 s' }
        }
        $process.WaitForExit()
        return [pscustomobject]@{
            Code = $process.ExitCode
            Out = $outTask.Result
            Err = $errTask.Result
        }
    } finally {
        $process.Dispose()
    }
}

function Invoke-Case([string]$Body, [string]$Location) {
    $lines = @(
        '$ErrorActionPreference = ''Continue''',
        ('$E = ' + (ConvertTo-Literal $entryPath)),
        'foreach ($k in @([Environment]::GetEnvironmentVariables().Keys)) { if (([string]$k).StartsWith(''HULL_CORE_'') -and -not ([string]$k).StartsWith(''HULL_CORE_WSL_'') -and -not ([string]$k).StartsWith(''HULL_CORE_WINDOWS_'')) { Remove-Item -LiteralPath (''Env:'' + $k) } }',
        'if (Test-Path Env:WSLENV) { Remove-Item Env:WSLENV }',
        ('$env:HULL_CORE_WINDOWS_MACHINE = ' + (ConvertTo-Literal $machineName)),
        ('Set-Location -LiteralPath ' + (ConvertTo-Literal $Location)),
        $Body,
        'exit $LASTEXITCODE'
    )
    $encoded = [Convert]::ToBase64String([Text.Encoding]::Unicode.GetBytes(($lines -join "`n")))
    return Invoke-HostProcess $exe ('-NoProfile -NonInteractive -OutputFormat Text -EncodedCommand ' + $encoded) $Location
}

function Invoke-PythonCase([string]$PythonCode, [string]$Location, [string]$EnvSetup = '') {
    $b64 = ConvertTo-Base64 $PythonCode
    $bashCmd = 'python3 -c ''import base64; exec(base64.b64decode("' + $b64 + '"))'''
    $prefix = if ([string]::IsNullOrEmpty($EnvSetup)) { '' } else { $EnvSetup + '; ' }
    return Invoke-Case ($prefix + '& $E -c ' + (ConvertTo-Literal $bashCmd)) $Location
}

function Invoke-WslRaw([string[]]$WslArguments) {
    $prevAction = $ErrorActionPreference
    $ErrorActionPreference = 'Continue'
    $savedUtf8 = [Environment]::GetEnvironmentVariable('WSL_UTF8')
    $savedWslEnv = [Environment]::GetEnvironmentVariable('WSLENV')
    $env:WSL_UTF8 = '1'
    if (Test-Path Env:WSLENV) { Remove-Item Env:WSLENV }
    try {
        $output = @(& wsl.exe @WslArguments 2>&1 | ForEach-Object { ([string]$_) -replace "`0", '' })
        return [pscustomobject]@{ Code = $LASTEXITCODE; Text = ($output -join "`n") }
    } finally {
        if ($null -eq $savedUtf8) {
            if (Test-Path Env:WSL_UTF8) { Remove-Item Env:WSL_UTF8 }
        } else {
            $env:WSL_UTF8 = $savedUtf8
        }
        if ($null -ne $savedWslEnv) { $env:WSLENV = $savedWslEnv }
        $ErrorActionPreference = $prevAction
    }
}

function Invoke-WslBash([string]$DistroName, [string]$UserName, [string]$BashScript) {
    $b64 = ConvertTo-Base64 $BashScript
    return Invoke-WslRaw @('-d', $DistroName, '-u', $UserName, '--exec', '/bin/bash', '-c',
        ('bash <(printf %s ' + $b64 + ' | base64 -d)'))
}

function Invoke-WslEnterBash([string]$DistroName, [string]$UserName, [string]$WorkDirWin, [string]$BashScript) {
    $b64 = ConvertTo-Base64 $BashScript
    $enterScript = [IO.Path]::Combine($Checkout, 'launcher', 'windows', 'enter.sh')
    $enterWsl = Get-WslPath $DistroName $UserName $enterScript
    return Invoke-WslRaw @('-d', $DistroName, '-u', $UserName, '--cd', $WorkDirWin, '--exec',
        '/bin/bash', $enterWsl, 'hull-core', '/bin/bash', '-c',
        ('bash <(printf %s ' + $b64 + ' | base64 -d)'))
}

function Get-WslPath([string]$DistroName, [string]$UserName, [string]$WinPath) {
    $full = [IO.Path]::GetFullPath($WinPath)
    $drive = $full.Substring(0, 1).ToLowerInvariant()
    $fallback = '/mnt/' + $drive + $full.Substring(2).Replace('\', '/')
    $scriptText = 'wslpath -a -u ' + (ConvertTo-BashSingleQuote $full)
    $probe = Invoke-WslBash $DistroName $UserName $scriptText
    if ($probe.Code -eq 0) {
        $resolved = $probe.Text.Trim()
        if ($resolved.StartsWith('/', [StringComparison]::Ordinal)) { return $resolved }
    }
    return $fallback
}

function ConvertTo-BashSingleQuote([string]$Text) {
    return "'" + $Text.Replace("'", "'`"'`"'") + "'"
}

$checkoutParent = Split-Path -Parent $Checkout
$work = [IO.Path]::Combine($checkoutParent, 'hull-core-smoke-windows-' + $runId)
$projectA = [IO.Path]::Combine($work, 'a', 'project')
$projectB = [IO.Path]::Combine($work, 'b', 'project')
$projectSpaces = [IO.Path]::Combine($work, 's', 'project with spaces')
$wtMain = [IO.Path]::Combine($work, 'wt', 'main')
$wtLinked = [IO.Path]::Combine($work, 'wt', 'linked')
$shareProbe = [IO.Path]::Combine($work, 'share-xdg')

foreach ($dir in @($projectA, $projectB, $projectSpaces, $wtMain, $shareProbe)) {
    [void][IO.Directory]::CreateDirectory($dir)
}

$lease = $null
$distro = ''
$wslUser = ''
$agentsCreatedDir = $false
$agentsCreatedFile = ''
$agentsHostDir = ''
$isoStateWin = ''
$guestCleanupWslPaths = New-Object 'System.Collections.Generic.List[string]'

try {
    do {
    Write-LogLine '=== hull-core Windows smoke test ==='
    Write-LogLine ('Date: ' + [DateTime]::UtcNow.ToString('yyyy-MM-ddTHH:mm:ssZ'))
    Write-LogLine ('Host: PowerShell ' + $PSVersionTable.PSVersion + ' ' + $PSVersionTable.PSEdition + ' (' + [Environment]::OSVersion.VersionString + ')')
    Write-LogLine ('Checkout: ' + $Checkout)
    Write-LogLine ('Command: ' + $entryPath)
    Write-LogLine ('Machine: ' + $machineName)
    Write-LogLine ('Report: ' + $Output)

    # --- Phase 1: Offline checks (must not require or start the machine) ---

    $r = Invoke-Case '& $E --hull-help' $projectA
    if ($r.Code -eq 0 -and $r.Out.Contains('Windows entry') -and $r.Out.Contains('HULL_CORE_AGENTS_DIR') -and
        $r.Out.Contains('HULL_CACHE_DIR') -and $r.Out.Contains('HULL_SCRATCH_DIR')) {
        Add-Result 'PASS' 'help-offline' 'status 0; mentions Windows entry, HULL_CORE_AGENTS_DIR, HULL_CACHE_DIR, HULL_SCRATCH_DIR'
    } else {
        Add-Result 'FAIL' 'help-offline' ('status ' + $r.Code + '; out=' + (Get-FirstLine $r.Out) + '; err=' + (Get-FirstLine $r.Err))
    }

    $r = Invoke-Case '& $E --hull-version' $projectA
    $gotVersion = $r.Out.Trim()
    if ($r.Code -eq 0 -and $gotVersion -ceq $expectedVersion) {
        Add-Result 'PASS' 'version-offline' ('status 0; version=' + $gotVersion)
    } else {
        Add-Result 'FAIL' 'version-offline' ('status ' + $r.Code + '; got=' + $gotVersion + ' expected=' + $expectedVersion + '; err=' + (Get-FirstLine $r.Err))
    }

    $r = Invoke-Case '& $E --hull-toolchain help' $projectA
    if ($r.Code -eq 0 -and $r.Out.ToLowerInvariant().Contains('toolchain')) {
        Add-Result 'PASS' 'toolchain-help-offline' ('status 0; ' + (Get-FirstLine $r.Out))
    } else {
        Add-Result 'FAIL' 'toolchain-help-offline' ('status ' + $r.Code + '; err=' + (Get-FirstLine $r.Err))
    }

    $r = Invoke-Case '& $E --hull-cache help' $projectA
    if ($r.Code -eq 0 -and $r.Out.Contains('--hull-cache') -and $r.Out.Contains('--older-than')) {
        Add-Result 'PASS' 'cache-help-offline' ('status 0; ' + (Get-FirstLine $r.Out))
    } else {
        Add-Result 'FAIL' 'cache-help-offline' ('status ' + $r.Code + '; err=' + (Get-FirstLine $r.Err))
    }

    if (-not [string]::IsNullOrEmpty($installedEntry) -and [IO.File]::Exists($installedEntry)) {
        $rInst = Invoke-Case ('& ' + (ConvertTo-Literal $installedEntry) + ' --hull-version') $projectA
        $instVer = $rInst.Out.Trim()
        if ($rInst.Code -eq 0 -and $instVer -ceq $expectedVersion) {
            Add-Result 'PASS' 'installed-command-version' ($installedEntry + ' matches VERSION (' + $instVer + ')')
        } else {
            Add-Result 'FAIL' 'installed-command-version' ($installedEntry + ' returned ''' + $instVer + ''', expected ''' + $expectedVersion + ''' (rerun --hull-install)')
        }
    } else {
        Add-Result 'SKIP' 'installed-command-version' 'per-user installed command is not present under %LOCALAPPDATA%\Programs\hull-core'
    }

    # --- Phase 2: Verify host tools, NTFS ACLs, and acquire single machine lease ---

    if (-not (Test-PodmanExecutable)) { Exit-Entry 'podman.exe was not found on PATH' }
    if ($null -eq (Get-Command -Name 'wsl.exe' -CommandType Application -ErrorAction SilentlyContinue)) {
        Exit-Entry 'wsl.exe was not found on PATH'
    }

    $hostSandboxWin = Confirm-PrivateSandboxConfigRoot
    if ([string]::IsNullOrEmpty($hostSandboxWin) -or -not [IO.Directory]::Exists($hostSandboxWin)) {
        Exit-Entry ('host sandbox root does not exist: ' + $hostSandboxWin + '; run .\hull-core.ps1 --hull-setup first')
    }
    Add-Result 'PASS' 'host-sandbox-ntfs-acl' ($hostSandboxWin + ' passes strict user-only NTFS ACL and non-reparse-point checks')
    $agentsHostDir = [IO.Path]::Combine($hostSandboxWin, 'shared', '.agents')

    $lease = Enter-MachineSession $machineName
    Add-Result 'PASS' 'machine-lease' ('active lease held on machine ''' + $machineName + '''')

    $inspectInfo = Get-PodmanMachineInspect $machineName
    $regProbe = Invoke-WslRaw @('-l', '-q')
    $registeredDistros = @($regProbe.Text -split "`r?`n" | ForEach-Object { $_.Trim() } | Where-Object { $_ })
    $distro = Resolve-MachineDistro $machineName ([string]$distroOverride) $inspectInfo $registeredDistros
    $wslUser = Resolve-MachineUser ([string]$userOverride) $inspectInfo

    $wslVer = Invoke-WslRaw @('--version')
    $wslVerSummary = (($wslVer.Text -split "`r?`n" | Where-Object { $_.Trim() } | Select-Object -First 2) -join '; ')
    Write-LogLine ('WSL: ' + $wslVerSummary + ' | distro=' + $distro + ' user=' + $wslUser)

    $rtProbe = Invoke-WslBash $distro $wslUser 'test -d "/run/user/$(id -u)" -a -w "/run/user/$(id -u)"'
    if ($rtProbe.Code -ne 0) {
        Add-Result 'FAIL' 'machine-runtime-dir' ('/run/user/<uid> missing in ' + $distro + '; run wsl --terminate ' + $distro + ' and retry')
        break
    }

    $projectAWsl = Get-WslPath $distro $wslUser $projectA
    $projectBWsl = Get-WslPath $distro $wslUser $projectB
    $projectSpacesWsl = Get-WslPath $distro $wslUser $projectSpaces
    $wtMainWsl = Get-WslPath $distro $wslUser $wtMain
    $shareProbeWsl = Get-WslPath $distro $wslUser $shareProbe
    $hostSandboxWsl = Get-WslPath $distro $wslUser $hostSandboxWin
    foreach ($p in @($projectAWsl, $projectBWsl, $projectSpacesWsl, $wtMainWsl)) {
        $guestCleanupWslPaths.Add($p)
    }

    # --- Phase 3: Inspect guest setup.json ---

    $installPathExpr = if ([string]::IsNullOrEmpty([string]$installOverride)) {
        'pathlib.Path.home() / ".local/lib/hull-core"'
    } else {
        'pathlib.Path(' + (ConvertTo-BashSingleQuote ([string]$installOverride)) + ')'
    }
    $setupInspectScript = @"
python3 - <<'PY'
import json, pathlib, subprocess
install = $installPathExpr
setup_path = install / 'current/setup.json'
bootstrap = install / 'current/launcher/windows/bootstrap.sh'
if not setup_path.is_file() or not bootstrap.is_file():
    raise SystemExit('MISSING_SETUP:' + str(setup_path))
data = json.loads(setup_path.read_text())
def cmd_out(args):
    try:
        return subprocess.check_output(args, text=True, stderr=subprocess.STDOUT).strip()
    except Exception:
        return 'unknown'
print('NETWORK=' + str(data.get('network', '')))
print('STATE_DIR=' + str(data.get('state_dir', '')))
print('CONFIG_DIR=' + str(data.get('config_dir', '')))
print('WORKTREE=' + ('1' if data.get('worktree') else '0'))
print('GUEST_CMD=' + str(data.get('command', '')))
print('GUEST_KERNEL=' + cmd_out(['uname', '-srm']))
print('GUEST_PODMAN=' + cmd_out(['podman', '--version']))
PY
"@
    $setupProbe = Invoke-WslBash $distro $wslUser $setupInspectScript
    if ($setupProbe.Code -ne 0) {
        Add-Result 'FAIL' 'setup-state' ('guest setup.json or bootstrap.sh missing; run .\hull-core.ps1 --hull-setup first (' + (Get-FirstLine $setupProbe.Text) + ')')
        break
    }

    $setupMap = @{}
    foreach ($line in ($setupProbe.Text -split "`r?`n")) {
        $eq = $line.IndexOf('=')
        if ($eq -gt 0) {
            $setupMap[$line.Substring(0, $eq)] = $line.Substring($eq + 1)
        }
    }
    $savedNetwork = [string]$setupMap['NETWORK']
    $savedStateDir = [string]$setupMap['STATE_DIR']
    $savedConfigDir = [string]$setupMap['CONFIG_DIR']
    $savedWorktree = [string]$setupMap['WORKTREE']
    $guestCmd = [string]$setupMap['GUEST_CMD']
    $savedModeLabel = if ([string]::IsNullOrEmpty($savedStateDir)) { 'shared' } else { 'isolated' }
    Write-LogLine ('Guest: ' + $setupMap['GUEST_KERNEL'] + ' | ' + $setupMap['GUEST_PODMAN'])
    Add-Result 'PASS' 'setup-state' ('network=' + $savedNetwork + ' mode=' + $savedModeLabel + ' worktree=' + $savedWorktree + ' cmd=' + $guestCmd)

    # --- Phase 4: Core launch & baseline security ---

    $r = Invoke-Case '& $E -c ''printf ok''' $projectA
    if ($r.Code -eq 0 -and $r.Out -ceq 'ok' -and ($r.Err.Contains('network mode='))) {
        Add-Result 'PASS' 'ordinary-launch' ('status 0; ' + (Get-FirstLine $r.Err))
    } else {
        Add-Result 'FAIL' 'ordinary-launch' ('status ' + $r.Code + '; out=' + (Get-FirstLine $r.Out) + '; err=' + (Get-FirstLine $r.Err) + (Get-LastLine $r.Err))
    }

    $r = Invoke-Case '& $E -c ''exit 7''' $projectA
    if ($r.Code -eq 7) {
        Add-Result 'PASS' 'exit-status' 'propagated status 7'
    } else {
        Add-Result 'FAIL' 'exit-status' ('got status ' + $r.Code + ' (expected 7); err=' + (Get-FirstLine $r.Err))
    }

    $spaceCmd = 'pwd && printf %s ' + $runId + ' > .smoke-space-probe'
    $r = Invoke-Case ('& $E -c ' + (ConvertTo-Literal $spaceCmd)) $projectSpaces
    $spaceProbeFile = [IO.Path]::Combine($projectSpaces, '.smoke-space-probe')
    if ($r.Code -eq 0 -and $r.Out.Trim() -ceq $projectSpacesWsl -and
        [IO.File]::Exists($spaceProbeFile) -and ([IO.File]::ReadAllText($spaceProbeFile) -ceq $runId)) {
        Add-Result 'PASS' 'workspace-path-spaces' ('mounted ' + $projectSpacesWsl + ' rw with Windows host round-trip')
    } else {
        Add-Result 'FAIL' 'workspace-path-spaces' ('status ' + $r.Code + '; out=' + (Get-FirstLine $r.Out) + '; expected=' + $projectSpacesWsl + '; err=' + (Get-FirstLine $r.Err))
    }

    $baselinePy = @'
import os, subprocess
assert os.getuid() != 0, 'running as root'
assert os.environ.get('HOME') == '/hull-home', os.environ.get('HOME')
assert os.environ.get('HULL_CORE_CONFIG_DIR') == '/hull-home/.config/hull-core', os.environ.get('HULL_CORE_CONFIG_DIR')
assert os.environ.get('HULL_CACHE_DIR') == '/hull-cache', os.environ.get('HULL_CACHE_DIR')
assert os.environ.get('HULL_SCRATCH_DIR') == '/hull-scratch', os.environ.get('HULL_SCRATCH_DIR')
assert 'TMPDIR' not in os.environ, os.environ.get('TMPDIR')
root_opts = subprocess.check_output(['findmnt', '-n', '-o', 'OPTIONS', '-T', '/'], text=True).strip().split(',')
assert 'ro' in root_opts, root_opts
print('BASELINE_OK')
'@
    $r = Invoke-PythonCase $baselinePy $projectA
    if ($r.Code -eq 0 -and $r.Out.Contains('BASELINE_OK')) {
        Add-Result 'PASS' 'container-baseline' 'non-root, / ro, HOME=/hull-home, HULL_CACHE_DIR=/hull-cache, HULL_SCRATCH_DIR=/hull-scratch'
    } else {
        Add-Result 'FAIL' 'container-baseline' ('status ' + $r.Code + '; out=' + (Get-FirstLine $r.Out) + '; err=' + (Get-FirstLine $r.Err) + (Get-LastLine $r.Err))
    }

    # --- Phase 5: Storage Class 4 (memory / tmpfs) ---

    $tmpfsPy = @'
import json, subprocess
expected = (('/tmp', 128 << 20), ('/var/tmp', 64 << 20), ('/run', 32 << 20))
for path, size in expected:
    m = json.loads(subprocess.check_output([
        'findmnt', '--json', '--bytes', '--output', 'TARGET,FSTYPE,OPTIONS,SIZE', '--target', path
    ], text=True))['filesystems'][0]
    assert m['target'] == path and m['fstype'] == 'tmpfs', m
    opts = set(m['options'].split(','))
    assert {'rw', 'nosuid', 'nodev', 'noexec'} <= opts, m
    assert int(m['size']) == size, m
sec = json.loads(subprocess.check_output([
    'findmnt', '--json', '--output', 'TARGET,FSTYPE', '--target', '/run/secrets'
], text=True))['filesystems'][0]
assert sec['target'] == '/run/secrets' and sec['fstype'] == 'tmpfs', sec
print('TMPFS_OK')
'@
    $r = Invoke-PythonCase $tmpfsPy $projectA
    if ($r.Code -eq 0 -and $r.Out.Contains('TMPFS_OK')) {
        Add-Result 'PASS' 'storage-memory-tmpfs' '/tmp=128MiB, /var/tmp=64MiB, /run=32MiB (all tmpfs rw,nosuid,nodev,noexec), /run/secrets=tmpfs'
    } else {
        Add-Result 'FAIL' 'storage-memory-tmpfs' ('status ' + $r.Code + '; out=' + (Get-FirstLine $r.Out) + '; err=' + (Get-FirstLine $r.Err) + (Get-LastLine $r.Err))
    }

    # --- Phase 6: Storage Class 3 (scratch / guest native ephemeral) ---

    if ([string]::IsNullOrEmpty($savedStateDir)) {
        $homePy = @'
import json, pathlib, subprocess
m = json.loads(subprocess.check_output([
    'findmnt', '--json', '--output', 'TARGET,FSTYPE,OPTIONS', '--target', '/hull-home'
], text=True))['filesystems'][0]
bad = {'', 'tmpfs', 'virtiofs', '9p', 'drvfs', 'v9fs', 'fuse.osxfs', 'vboxsf'}
assert m['target'] == '/hull-home' and m['fstype'] not in bad, m
opts = set(m['options'].split(','))
assert {'rw', 'nosuid', 'nodev', 'noexec'} <= opts, m
pathlib.Path('/hull-home/ephemeral-home-probe').write_text('ephemeral')
print('HOME_FSTYPE=' + m['fstype'])
'@
        $r = Invoke-PythonCase $homePy $projectA
        $homeFs = ''
        if ($r.Out -match 'HOME_FSTYPE=([^\r\n]+)') { $homeFs = $Matches[1].Trim() }
        if ($r.Code -eq 0 -and -not [string]::IsNullOrEmpty($homeFs)) {
            $r2 = Invoke-Case '& $E -c ''test ! -e /hull-home/ephemeral-home-probe && echo EPHEMERAL_GONE''' $projectA
            if ($r2.Code -eq 0 -and $r2.Out.Contains('EPHEMERAL_GONE')) {
                Add-Result 'PASS' 'storage-scratch-ephemeral-home' ('/hull-home on native ' + $homeFs + ' (noexec) and cleared between sessions')
            } else {
                Add-Result 'FAIL' 'storage-scratch-ephemeral-home' ('ephemeral probe survived across sessions; status ' + $r2.Code + '; err=' + (Get-FirstLine $r2.Err))
            }
        } else {
            Add-Result 'FAIL' 'storage-scratch-ephemeral-home' ('status ' + $r.Code + '; out=' + (Get-FirstLine $r.Out) + '; err=' + (Get-FirstLine $r.Err) + (Get-LastLine $r.Err))
        }
    } else {
        Add-Result 'SKIP' 'storage-scratch-ephemeral-home' ('saved setup uses isolated state_dir=' + $savedStateDir)
    }

    $scratchPy = @'
import json, pathlib, subprocess
m = json.loads(subprocess.check_output([
    'findmnt', '--json', '--output', 'TARGET,FSTYPE,OPTIONS', '--target', '/hull-scratch'
], text=True))['filesystems'][0]
bad = {'', 'tmpfs', 'virtiofs', '9p', 'drvfs', 'v9fs', 'fuse.osxfs', 'vboxsf'}
assert m['target'] == '/hull-scratch' and m['fstype'] not in bad, m
opts = set(m['options'].split(','))
assert {'rw', 'nosuid', 'nodev'} <= opts and 'noexec' not in opts, m
script = pathlib.Path('/hull-scratch/smoke-exec.sh')
script.write_text('#!/bin/sh\necho SCRATCH_EXEC_OK\n')
script.chmod(0o755)
out = subprocess.check_output([str(script)], text=True).strip()
assert out == 'SCRATCH_EXEC_OK', out
pathlib.Path('/hull-scratch/ephemeral-marker').write_text('gone-next-session')
print('SCRATCH_FSTYPE=' + m['fstype'])
'@
    $r = Invoke-PythonCase $scratchPy $projectA
    $scratchFs = ''
    if ($r.Out -match 'SCRATCH_FSTYPE=([^\r\n]+)') { $scratchFs = $Matches[1].Trim() }
    if ($r.Code -eq 0 -and -not [string]::IsNullOrEmpty($scratchFs)) {
        $r2 = Invoke-Case '& $E -c ''test ! -e /hull-scratch/ephemeral-marker && echo SCRATCH_CLEAN''' $projectA
        if ($r2.Code -eq 0 -and $r2.Out.Contains('SCRATCH_CLEAN')) {
            Add-Result 'PASS' 'storage-scratch-exec-ephemeral' ('/hull-scratch on native ' + $scratchFs + ', executable, cleared on exit')
        } else {
            Add-Result 'FAIL' 'storage-scratch-exec-ephemeral' ('marker survived across sessions; status ' + $r2.Code + '; err=' + (Get-FirstLine $r2.Err))
        }
    } else {
        Add-Result 'FAIL' 'storage-scratch-exec-ephemeral' ('status ' + $r.Code + '; out=' + (Get-FirstLine $r.Out) + '; err=' + (Get-FirstLine $r.Err) + (Get-LastLine $r.Err))
    }

    $leftoverProbe = Invoke-WslBash $distro $wslUser 'shopt -s nullglob; d=("${XDG_STATE_HOME:-$HOME/.local/state}/hull/scratch"/session.*); printf "LEFTOVERS=%d\n" "${#d[@]}"'
    $leftovers = ''
    if ($leftoverProbe.Text -match 'LEFTOVERS=([0-9]+)') { $leftovers = $Matches[1] }
    if ($leftoverProbe.Code -eq 0 -and $leftovers -ceq '0') {
        Add-Result 'PASS' 'storage-scratch-host-reclaimed' '0 leftover session.* directories in guest scratch root'
    } else {
        Add-Result 'FAIL' 'storage-scratch-host-reclaimed' ('leftovers=' + $leftovers + ' (code=' + $leftoverProbe.Code + '); out=' + (Get-FirstLine $leftoverProbe.Text))
    }

    # --- Phase 7: Storage Class 2 (cache / guest native persistent per project) ---

    $cachePy = @'
import errno, json, pathlib, shutil, subprocess
m = json.loads(subprocess.check_output([
    'findmnt', '--json', '--output', 'TARGET,FSTYPE,OPTIONS', '--target', '/hull-cache'
], text=True))['filesystems'][0]
bad = {'', 'tmpfs', 'virtiofs', '9p', 'drvfs', 'v9fs', 'fuse.osxfs', 'vboxsf'}
assert m['target'] == '/hull-cache' and m['fstype'] not in bad, m
opts = set(m['options'].split(','))
assert {'rw', 'nosuid', 'nodev', 'noexec'} <= opts, m
probe = pathlib.Path('/hull-cache/smoke-noexec-bin')
shutil.copyfile('/bin/true', probe)
probe.chmod(0o755)
try:
    subprocess.run([str(probe)], check=True)
except PermissionError as err:
    assert err.errno == errno.EACCES, err
else:
    raise AssertionError('execution unexpectedly succeeded in /hull-cache')
finally:
    probe.unlink(missing_ok=True)
print('CACHE_FSTYPE=' + m['fstype'])
'@
    $r = Invoke-PythonCase $cachePy $projectA
    $cacheFs = ''
    if ($r.Out -match 'CACHE_FSTYPE=([^\r\n]+)') { $cacheFs = $Matches[1].Trim() }
    if ($r.Code -eq 0 -and -not [string]::IsNullOrEmpty($cacheFs)) {
        Add-Result 'PASS' 'storage-cache-native-noexec' ('/hull-cache on native ' + $cacheFs + ', noexec enforced (EACCES)')
    } else {
        Add-Result 'FAIL' 'storage-cache-native-noexec' ('status ' + $r.Code + '; out=' + (Get-FirstLine $r.Out) + '; err=' + (Get-FirstLine $r.Err) + (Get-LastLine $r.Err))
    }

    $warmToken = 'warm-' + $runId
    $r = Invoke-Case ('& $E -c ' + (ConvertTo-Literal ('printf %s ' + $warmToken + ' > /hull-cache/smoke-warm && echo WRITTEN'))) $projectA
    if ($r.Code -eq 0 -and $r.Out.Contains('WRITTEN')) {
        $r2 = Invoke-Case '& $E -c ''cat /hull-cache/smoke-warm''' $projectA
        if ($r2.Code -eq 0 -and $r2.Out -ceq $warmToken) {
            Add-Result 'PASS' 'storage-cache-warm-reuse' ('same project reused /hull-cache token (' + $warmToken + ')')
        } else {
            Add-Result 'FAIL' 'storage-cache-warm-reuse' ('session 2 got ''' + (Get-FirstLine $r2.Out) + ''' expected ''' + $warmToken + ''' (status ' + $r2.Code + ')')
        }
    } else {
        Add-Result 'FAIL' 'storage-cache-warm-reuse' ('session 1 write failed (status ' + $r.Code + '): ' + (Get-FirstLine $r.Err))
    }

    $r = Invoke-Case '& $E -c ''test ! -e /hull-cache/smoke-warm && echo ISOLATED''' $projectB
    if ($r.Code -eq 0 -and $r.Out.Contains('ISOLATED')) {
        Add-Result 'PASS' 'storage-cache-project-isolation' 'different project does not see project-a cache token'
    } else {
        Add-Result 'FAIL' 'storage-cache-project-isolation' ('status ' + $r.Code + '; out=' + (Get-FirstLine $r.Out) + '; err=' + (Get-FirstLine $r.Err))
    }

    $wtToken = 'wt-' + $runId
    $wtInit = 'git init -q && git -c user.name=smoke -c user.email=smoke@local commit --allow-empty -q -m init && git worktree add -q ../linked -b smoke-wt && echo WT_READY'
    $r = Invoke-Case ('& $E --hull-git-worktree -c ' + (ConvertTo-Literal $wtInit)) $wtMain
    if ($r.Code -eq 0 -and $r.Out.Contains('WT_READY') -and [IO.Directory]::Exists($wtLinked)) {
        $rWrite = Invoke-Case ('& $E -c ' + (ConvertTo-Literal ('printf %s ' + $wtToken + ' > /hull-cache/smoke-wt'))) $wtMain
        if ($rWrite.Code -eq 0) {
            $rRead = Invoke-Case '& $E -c ''cat /hull-cache/smoke-wt''' $wtLinked
            if ($rRead.Code -eq 0 -and $rRead.Out -ceq $wtToken) {
                Add-Result 'PASS' 'storage-cache-worktree-canonical' 'linked Git worktree shares canonical /hull-cache with main repo'
            } else {
                Add-Result 'FAIL' 'storage-cache-worktree-canonical' ('linked worktree got ''' + (Get-FirstLine $rRead.Out) + ''' expected ''' + $wtToken + ''' (status ' + $rRead.Code + '; err=' + (Get-FirstLine $rRead.Err) + ')')
            }
        } else {
            Add-Result 'FAIL' 'storage-cache-worktree-canonical' ('main repo cache write failed (status ' + $rWrite.Code + '): ' + (Get-FirstLine $rWrite.Err))
        }
    } else {
        Add-Result 'FAIL' 'storage-cache-worktree-canonical' ('could not create temporary git worktree (status ' + $r.Code + '): ' + (Get-FirstLine $r.Err))
    }

    # --- Phase 8: Storage Class 1 (persistent Windows host state), READONLY_STATE, isolated overlays ---

    $cfgProbeName = '.smoke-persist-' + $runId
    $cfgPy = @"
import os, pathlib, subprocess
cfg = pathlib.Path(os.environ['HULL_CORE_CONFIG_DIR'])
fs = subprocess.check_output(['findmnt', '-n', '-o', 'FSTYPE', '-T', str(cfg)], text=True).strip()
(cfg / '$cfgProbeName').write_text('$runId')
print('CFG_FSTYPE=' + fs)
"@
    $r = Invoke-PythonCase $cfgPy $projectA
    $cfgFs = ''
    if ($r.Out -match 'CFG_FSTYPE=([^\r\n]+)') { $cfgFs = $Matches[1].Trim() }
    $cfgHostWin = if ([string]::IsNullOrEmpty($savedStateDir)) {
        [IO.Path]::Combine($hostSandboxWin, 'hull-core', 'config', $cfgProbeName)
    } else {
        [IO.Path]::Combine($hostSandboxWin, 'hull-core', 'state', '.config', 'hull-core', $cfgProbeName)
    }
    $isHostShareFs = @('9p', 'drvfs', 'v9fs') -contains $cfgFs
    if ($r.Code -eq 0 -and $isHostShareFs) {
        if ([IO.File]::Exists($cfgHostWin) -and ([IO.File]::ReadAllText($cfgHostWin) -ceq $runId)) {
            [IO.File]::Delete($cfgHostWin)
            Add-Result 'PASS' 'storage-persistent-host-config' ('config on host share (' + $cfgFs + ') verified on Windows host')
        } else {
            $null = Invoke-Case ('& $E -c ' + (ConvertTo-Literal ('rm -f -- "$HULL_CORE_CONFIG_DIR/' + $cfgProbeName + '"'))) $projectA
            Add-Result 'PASS' 'storage-persistent-host-config' ('config on host share (' + $cfgFs + ') writable (custom saved path: ' + $savedConfigDir + ')')
        }
    } else {
        $null = Invoke-Case ('& $E -c ' + (ConvertTo-Literal ('rm -f -- "$HULL_CORE_CONFIG_DIR/' + $cfgProbeName + '"'))) $projectA
        Add-Result 'FAIL' 'storage-persistent-host-config' ('status ' + $r.Code + '; fstype=' + $cfgFs + '; err=' + (Get-FirstLine $r.Err))
    }

    $roPy = @'
import os, pathlib, subprocess
cfg = pathlib.Path(os.environ['HULL_CORE_CONFIG_DIR'])
opts = subprocess.check_output(['findmnt', '-n', '-o', 'OPTIONS', '-T', str(cfg)], text=True).strip().split(',')
assert 'ro' in opts, opts
try:
    (cfg / '.smoke-ro-denied').write_text('no')
except OSError:
    pass
else:
    raise AssertionError('write to read-only config unexpectedly succeeded')
assert not pathlib.Path('/hull-cache/smoke-warm').exists(), 'READONLY_STATE exposed persistent project cache'
pathlib.Path('/hull-cache/ro-ephemeral').write_text('ro-scratch')
print('READONLY_OK')
'@
    $r = Invoke-PythonCase $roPy $projectA '$env:HULL_CORE_READONLY_STATE = ''1'''
    if ($r.Code -eq 0 -and $r.Out.Contains('READONLY_OK')) {
        $r2 = Invoke-Case '& $E -c ''test ! -e /hull-cache/ro-ephemeral && echo RO_NO_LEAK''' $projectA
        if ($r2.Code -eq 0 -and $r2.Out.Contains('RO_NO_LEAK')) {
            Add-Result 'PASS' 'storage-readonly-state' 'config ro, /hull-cache diverted to per-session scratch without leaking'
        } else {
            Add-Result 'FAIL' 'storage-readonly-state' 'READONLY_STATE cache write leaked into persistent cache'
        }
    } else {
        Add-Result 'FAIL' 'storage-readonly-state' ('status ' + $r.Code + '; out=' + (Get-FirstLine $r.Out) + '; err=' + (Get-FirstLine $r.Err) + (Get-LastLine $r.Err))
    }

    if ($savedNetwork -ceq 'mirror' -or $savedNetwork -ceq 'provider') {
        $rMc = Invoke-Case '& $E -c ''test ! -e /cache && test -z "${EGRESS_MIRROR_CACHE:-}" && echo AGENT_NO_MIRROR_CACHE''' $projectA
        if ($rMc.Code -eq 0 -and $rMc.Out.Contains('AGENT_NO_MIRROR_CACHE')) {
            $mcCheckScript = @'
m="${XDG_CACHE_HOME:-$HOME/.cache}/hull/mirror"
if [ ! -d "$m" ] || [ -L "$m" ]; then
    printf 'ERR=missing_or_symlink\n'
    exit 1
fi
fs=$(findmnt -n -o FSTYPE -T "$m" 2>/dev/null || true)
mode=$(stat -c '%a' -- "$m" 2>/dev/null || true)
uid=$(stat -c '%u' -- "$m" 2>/dev/null || true)
self_uid=$(id -u)
printf 'FS=%s\nMODE=%s\nUID_OK=%s\n' "$fs" "$mode" "$([ "$uid" = "$self_uid" ] && printf yes || printf no)"
'@
            $mcRes = Invoke-WslBash $distro $wslUser $mcCheckScript
            $mcMap = @{}
            foreach ($line in ($mcRes.Text -split "`r?`n")) {
                $eq = $line.IndexOf('=')
                if ($eq -gt 0) { $mcMap[$line.Substring(0, $eq)] = $line.Substring($eq + 1) }
            }
            $mcFs = [string]$mcMap['FS']
            $mcMode = [string]$mcMap['MODE']
            $mcUid = [string]$mcMap['UID_OK']
            $badFs = @('', 'tmpfs', 'virtiofs', '9p', 'drvfs', 'v9fs', 'fuse.osxfs', 'vboxsf')
            if ($mcRes.Code -eq 0 -and ($badFs -cnotcontains $mcFs) -and $mcMode -ceq '700' -and $mcUid -ceq 'yes') {
                Add-Result 'PASS' 'trusted-mirror-cache-native-and-isolated' ('guest ~/.cache/hull/mirror is private 0700 on native ' + $mcFs + ' and invisible inside agent container')
            } else {
                Add-Result 'FAIL' 'trusted-mirror-cache-native-and-isolated' ('code=' + $mcRes.Code + ' fs=' + $mcFs + ' mode=' + $mcMode + ' uid_ok=' + $mcUid)
            }
        } else {
            Add-Result 'FAIL' 'trusted-mirror-cache-native-and-isolated' ('agent saw /cache or EGRESS_MIRROR_CACHE (status ' + $rMc.Code + '; err=' + (Get-FirstLine $rMc.Err) + ')')
        }

        $mcHashScript = 'm="${XDG_CACHE_HOME:-$HOME/.cache}/hull/mirror"; find "$m" -printf "%P:%T@:%s\n" 2>/dev/null | sort | sha256sum | awk ''{print $1}'''
        $mcBeforeRes = Invoke-WslBash $distro $wslUser $mcHashScript
        $mcBefore = (Get-FirstLine $mcBeforeRes.Text).Trim()
        $rMcRo = Invoke-Case '$env:HULL_CORE_READONLY_STATE = ''1''; & $E -c ''test ! -e /cache && echo RO_MIRROR_OK''' $projectA
        $mcAfterRes = Invoke-WslBash $distro $wslUser $mcHashScript
        $mcAfter = (Get-FirstLine $mcAfterRes.Text).Trim()
        if ($rMcRo.Code -eq 0 -and $rMcRo.Out.Contains('RO_MIRROR_OK') -and -not [string]::IsNullOrEmpty($mcBefore) -and $mcBefore -ceq $mcAfter) {
            Add-Result 'PASS' 'trusted-mirror-cache-readonly-nonmutating' 'READONLY_STATE=1 launched cleanly without mutating guest ~/.cache/hull/mirror'
        } else {
            Add-Result 'FAIL' 'trusted-mirror-cache-readonly-nonmutating' ('status ' + $rMcRo.Code + '; err=' + (Get-FirstLine $rMcRo.Err) + '; before=' + $mcBefore + '; after=' + $mcAfter)
        }
    } else {
        Add-Result 'SKIP' 'trusted-mirror-cache-native-and-isolated' ('saved network mode is ' + $savedNetwork + ' (requires mirror or provider)')
        Add-Result 'SKIP' 'trusted-mirror-cache-readonly-nonmutating' ('saved network mode is ' + $savedNetwork + ' (requires mirror or provider)')
    }

    # Isolated-mode overlay test (~/.cache and ~/.npm on guest native noexec cache, not Windows host).
    # Windows PowerShell cannot pass an empty HULL_CORE_CONFIG_DIR over WSLENV to override a shared
    # setup.json, so when saved setup is shared this case invokes the guest managed command via enter.sh
    # with HULL_CORE_CONFIG_DIR='' and the host-verified drvfs sandbox markers.
    $isoStateWin = [IO.Path]::Combine($hostSandboxWin, 'hull-core', 'smoke-iso-' + $runId)
    $isoStateWsl = Get-WslPath $distro $wslUser $isoStateWin
    $isoToken = 'iso-' + $runId
    $isoPy = @"
import json, pathlib, subprocess
home_fs = subprocess.check_output(['findmnt', '-n', '-o', 'FSTYPE', '-T', '/hull-home'], text=True).strip()
assert home_fs in ('9p', 'drvfs', 'v9fs'), home_fs
bad = {'', 'tmpfs', 'virtiofs', '9p', 'drvfs', 'v9fs', 'fuse.osxfs', 'vboxsf'}
for sub in ('.cache', '.npm'):
    p = '/hull-home/' + sub
    m = json.loads(subprocess.check_output([
        'findmnt', '--json', '--output', 'TARGET,FSTYPE,OPTIONS', '--target', p
    ], text=True))['filesystems'][0]
    assert m['target'] == p and m['fstype'] not in bad, m
    assert {'rw', 'nosuid', 'nodev', 'noexec'} <= set(m['options'].split(',')), m
    (pathlib.Path(p) / 'iso-probe').write_text('$isoToken')
assert not pathlib.Path('/hull-cache/smoke-warm').exists(), 'isolated mode saw shared-scope /hull-cache'
print('ISO_S1_OK')
"@
    $isoPyB64 = ConvertTo-Base64 $isoPy
    $isoInnerCmd = 'python3 -c ''import base64; exec(base64.b64decode("' + $isoPyB64 + '"))'''
    $isoWslS1 = (
        'export WRAPPER_HOST_SANDBOX_DIR=' + (ConvertTo-BashSingleQuote $hostSandboxWsl) +
        ' WRAPPER_HOST_SANDBOX_DRVFS=1 HULL_CORE_CONFIG_DIR='''' HULL_CORE_STATE_DIR=' + (ConvertTo-BashSingleQuote $isoStateWsl) + '; ' +
        (ConvertTo-BashSingleQuote $guestCmd) + ' -c ' + (ConvertTo-BashSingleQuote $isoInnerCmd) + ' </dev/null'
    )
    $isoS1 = Invoke-WslEnterBash $distro $wslUser $projectA $isoWslS1
    if ($isoS1.Code -eq 0 -and $isoS1.Text.Contains('ISO_S1_OK')) {
        $hostCacheProbe = [IO.Path]::Combine($isoStateWin, '.cache', 'iso-probe')
        $hostNpmProbe = [IO.Path]::Combine($isoStateWin, '.npm', 'iso-probe')
        if (-not [IO.File]::Exists($hostCacheProbe) -and -not [IO.File]::Exists($hostNpmProbe)) {
            $isoWslS2 = (
                'export WRAPPER_HOST_SANDBOX_DIR=' + (ConvertTo-BashSingleQuote $hostSandboxWsl) +
                ' WRAPPER_HOST_SANDBOX_DRVFS=1 HULL_CORE_CONFIG_DIR='''' HULL_CORE_STATE_DIR=' + (ConvertTo-BashSingleQuote $isoStateWsl) + '; ' +
                (ConvertTo-BashSingleQuote $guestCmd) +
                ' -c ''test "$(cat ~/.cache/iso-probe)" = ' + $isoToken + ' && test "$(cat ~/.npm/iso-probe)" = ' + $isoToken + ' && echo ISO_S2_OK'' </dev/null'
            )
            $isoS2 = Invoke-WslEnterBash $distro $wslUser $projectA $isoWslS2
            if ($isoS2.Code -eq 0 -and $isoS2.Text.Contains('ISO_S2_OK')) {
                Add-Result 'PASS' 'storage-isolated-overlays' '~/.cache & ~/.npm on native guest noexec cache (not on Windows host), warm across isolated sessions, isolated from shared /hull-cache'
            } else {
                Add-Result 'FAIL' 'storage-isolated-overlays' ('isolated session 2 failed (code ' + $isoS2.Code + '): ' + (Get-FirstLine $isoS2.Text))
            }
        } else {
            Add-Result 'FAIL' 'storage-isolated-overlays' ('probe file leaked onto Windows host under ' + $isoStateWin)
        }
    } else {
        Add-Result 'FAIL' 'storage-isolated-overlays' ('isolated session 1 failed (code ' + $isoS1.Code + '): ' + (Get-FirstLine $isoS1.Text) + (Get-LastLine $isoS1.Text))
    }

    # --- Phase 8.5: Guest storage hygiene (--hull-cache) ---

    $rList = Invoke-Case '& $E --hull-cache list --json' $projectA
    if ($rList.Code -eq 0) {
        try {
            $listData = $rList.Out | ConvertFrom-Json
            $curKey = [string]$listData.current_project_key
            $curEntry = @($listData.buckets.projects.entries | Where-Object { [string]$_.key -ceq $curKey }) | Select-Object -First 1
            if ($listData.schema -eq 1 -and -not [string]::IsNullOrEmpty($curKey) -and $null -ne $curEntry -and
                $curEntry.current -eq $true -and [int64]$curEntry.bytes -gt 0 -and
                [string]$curEntry.path -ceq $projectAWsl) {
                Add-Result 'PASS' 'cache-list-guest' '--hull-cache list --json reported current projectA with .project breadcrumb and non-zero usage'
            } else {
                Add-Result 'FAIL' 'cache-list-guest' ('unexpected JSON payload: ' + (Get-FirstLine $rList.Out))
            }
        } catch {
            Add-Result 'FAIL' 'cache-list-guest' ('JSON parse failed: ' + $_.Exception.Message)
        }
    } else {
        Add-Result 'FAIL' 'cache-list-guest' ('status ' + $rList.Code + '; err=' + (Get-FirstLine $rList.Err))
    }

    $rBarePrune = Invoke-Case '& $E --hull-cache prune' $projectA
    $rDryPrune = Invoke-Case '& $E --hull-cache prune --project --dry-run --json' $projectA
    $rRealPrune = Invoke-Case '& $E --hull-cache prune --project --json' $projectA
    $rAfterList = Invoke-Case '& $E --hull-cache list --json' $projectA
    $rootProbe = Invoke-WslBash $distro $wslUser 'p="${XDG_CACHE_HOME:-$HOME/.cache}/hull/projects"; test -d "$p" && stat -c "%a" -- "$p" || printf missing'
    $rootMode = $rootProbe.Text.Trim()
    try {
        $dryData = $rDryPrune.Out | ConvertFrom-Json
        $pruneData = $rRealPrune.Out | ConvertFrom-Json
        $afterData = $rAfterList.Out | ConvertFrom-Json
        $afterKey = [string]$afterData.current_project_key
        $remaining = @($afterData.buckets.projects.entries | Where-Object { [string]$_.key -ceq $afterKey }).Count
        if ($rBarePrune.Code -ne 0 -and ($rBarePrune.Err.Contains('help') -or $rBarePrune.Out.Contains('help')) -and
            $rDryPrune.Code -eq 0 -and $dryData.dry_run -eq $true -and $dryData.buckets.projects.removed_projects -eq 1 -and
            $rRealPrune.Code -eq 0 -and $pruneData.dry_run -eq $false -and $pruneData.buckets.projects.removed_projects -eq 1 -and
            [int64]$pruneData.reclaimed_bytes -gt 0 -and $rAfterList.Code -eq 0 -and $remaining -eq 0 -and $rootMode -ceq '700') {
            Add-Result 'PASS' 'cache-prune-project-and-root-preserved' 'bare prune refused, --dry-run previewed, --project reclaimed cache while preserving 0700 hull/projects root'
        } else {
            Add-Result 'FAIL' 'cache-prune-project-and-root-preserved' ('bare=' + $rBarePrune.Code + ' dry=' + $rDryPrune.Code +
                ' prune=' + $rRealPrune.Code + ' after=' + $rAfterList.Code + ' rem=' + $remaining + ' mode=' + $rootMode)
        }
    } catch {
        Add-Result 'FAIL' 'cache-prune-project-and-root-preserved' ('parse error: ' + $_.Exception.Message)
    }

    # --- Phase 9: Global skills opt-in (HULL_CORE_AGENTS_DIR=1) ---

    $rDef = Invoke-Case '& $E -c ''findmnt -T /hull-home/.agents -n -o TARGET 2>/dev/null || true''' $projectA
    $rNon = Invoke-Case '$env:HULL_CORE_AGENTS_DIR = ''true''; & $E -c ''findmnt -T /hull-home/.agents -n -o TARGET 2>/dev/null || true''' $projectA
    if ($rDef.Out.Trim() -cne '/hull-home/.agents' -and $rNon.Out.Trim() -cne '/hull-home/.agents') {
        Add-Result 'PASS' 'agents-dir-default-and-non-exact' '/hull-home/.agents unmounted by default and with HULL_CORE_AGENTS_DIR=true'
    } else {
        Add-Result 'FAIL' 'agents-dir-default-and-non-exact' ('default=' + $rDef.Out.Trim() + ' nonexact=' + $rNon.Out.Trim())
    }

    $agentsProbeToken = ''
    $agentsProbeName = ''
    if (-not [IO.Directory]::Exists($agentsHostDir) -and -not [IO.File]::Exists($agentsHostDir)) {
        $rMiss = Invoke-Case '$env:HULL_CORE_AGENTS_DIR = ''1''; & $E -c ''printf nope''' $projectA
        $existsAfter = [IO.Directory]::Exists($agentsHostDir) -or [IO.File]::Exists($agentsHostDir)
        if ($rMiss.Code -ne 0 -and -not $existsAfter) {
            Add-Result 'PASS' 'agents-dir-missing-refused' ('status ' + $rMiss.Code + '; refused missing ' + $agentsHostDir + ' without auto-creating it')
        } else {
            Add-Result 'FAIL' 'agents-dir-missing-refused' ('status ' + $rMiss.Code + '; exists=' + $existsAfter + '; err=' + (Get-FirstLine $rMiss.Err))
        }
        [void][IO.Directory]::CreateDirectory($agentsHostDir)
        $agentsCreatedDir = $true
        $agentsProbeName = 'smoke-skill-' + $runId + '.md'
        $agentsProbeToken = 'skill-' + $runId
        $agentsCreatedFile = [IO.Path]::Combine($agentsHostDir, $agentsProbeName)
        [IO.File]::WriteAllText($agentsCreatedFile, ($agentsProbeToken + "`n"), (New-Object Text.UTF8Encoding($false)))
    } else {
        Add-Result 'SKIP' 'agents-dir-missing-refused' ($agentsHostDir + ' already exists; preserved operator directory')
    }

    $agentsRoPy = @"
import json, pathlib, subprocess
m = json.loads(subprocess.check_output([
    'findmnt', '--json', '--output', 'TARGET,OPTIONS', '--target', '/hull-home/.agents'
], text=True))['filesystems'][0]
assert m['target'] == '/hull-home/.agents', m
opts = set(m['options'].split(','))
assert {'ro', 'nosuid', 'nodev'} <= opts, m
probe_name = '$agentsProbeName'
probe_token = '$agentsProbeToken'
if probe_name and probe_token:
    assert (pathlib.Path('/hull-home/.agents') / probe_name).read_text().strip() == probe_token
try:
    pathlib.Path('/hull-home/.agents/.smoke-ro-fail').write_text('no')
except OSError:
    pass
else:
    raise AssertionError('write to read-only /hull-home/.agents unexpectedly succeeded')
print('AGENTS_RO_OK')
"@
    $r = Invoke-PythonCase $agentsRoPy $projectA '$env:HULL_CORE_AGENTS_DIR = ''1'''
    if ($r.Code -eq 0 -and $r.Out.Contains('AGENTS_RO_OK')) {
        Add-Result 'PASS' 'agents-dir-optin-readonly' ('/hull-home/.agents mounted ro,nosuid,nodev from ' + $agentsHostDir + ' and refuses writes')
    } else {
        Add-Result 'FAIL' 'agents-dir-optin-readonly' ('status ' + $r.Code + '; out=' + (Get-FirstLine $r.Out) + '; err=' + (Get-FirstLine $r.Err) + (Get-LastLine $r.Err))
    }

    # --- Phase 10: Security refusals ---

    $xdgRefusalScript = (
        'export WRAPPER_HOST_SANDBOX_DIR=' + (ConvertTo-BashSingleQuote $hostSandboxWsl) + ' WRAPPER_HOST_SANDBOX_DRVFS=1; ' +
        'tmp_xdg=$(umask 077; mktemp -d); trap ''rm -rf -- "$tmp_xdg"'' EXIT; ' +
        'c_rc=0; XDG_CACHE_HOME=' + (ConvertTo-BashSingleQuote $shareProbeWsl) + ' ' + (ConvertTo-BashSingleQuote $guestCmd) +
        ' -c ''printf nope'' </dev/null >"$tmp_xdg/c.out" 2>"$tmp_xdg/c.err" || c_rc=$?; ' +
        's_rc=0; XDG_STATE_HOME=' + (ConvertTo-BashSingleQuote $shareProbeWsl) + ' ' + (ConvertTo-BashSingleQuote $guestCmd) +
        ' -c ''printf nope'' </dev/null >"$tmp_xdg/s.out" 2>"$tmp_xdg/s.err" || s_rc=$?; ' +
        'c_err=$(grep -m 1 ''native Linux guest storage, not host share'' "$tmp_xdg/c.err" || tail -n 1 "$tmp_xdg/c.err"); ' +
        's_err=$(grep -m 1 ''native Linux guest storage, not host share'' "$tmp_xdg/s.err" || tail -n 1 "$tmp_xdg/s.err"); ' +
        'printf ''CACHE_RC=%d\nCACHE_ERR=%s\nSTATE_RC=%d\nSTATE_ERR=%s\n'' "$c_rc" "$c_err" "$s_rc" "$s_err"'
    )
    $xdgRes = Invoke-WslEnterBash $distro $wslUser $projectA $xdgRefusalScript
    $xdgMap = @{}
    foreach ($line in ($xdgRes.Text -split "`r?`n")) {
        $eq = $line.IndexOf('=')
        if ($eq -gt 0) { $xdgMap[$line.Substring(0, $eq)] = $line.Substring($eq + 1) }
    }
    $cRc = [string]$xdgMap['CACHE_RC']
    $cErr = [string]$xdgMap['CACHE_ERR']
    $sRc = [string]$xdgMap['STATE_RC']
    $sErr = [string]$xdgMap['STATE_ERR']
    if ($xdgRes.Code -eq 0 -and $cRc -and $cRc -cne '0' -and $cErr.Contains('native Linux guest storage, not host share') -and
        $sRc -and $sRc -cne '0' -and $sErr.Contains('native Linux guest storage, not host share')) {
        Add-Result 'PASS' 'refusal-guest-host-share-xdg' ('refused host-share XDG_CACHE_HOME (rc=' + $cRc + ') and XDG_STATE_HOME (rc=' + $sRc + ')')
    } else {
        Add-Result 'FAIL' 'refusal-guest-host-share-xdg' ('code=' + $xdgRes.Code + ' cache_rc=' + $cRc + ' (' + $cErr + ') state_rc=' + $sRc + ' (' + $sErr + ')')
    }

    $r = Invoke-Case '$env:HULL_CORE_PODMAN = ''1''; & $E -c ''printf nope''' $projectA
    if ($r.Code -ne 0 -and ($r.Err.Contains('host Podman delegation was removed') -or $r.Out.Contains('host Podman delegation was removed'))) {
        Add-Result 'PASS' 'refusal-removed-podman-delegation' ('status ' + $r.Code + '; ' + (Get-FirstLine $r.Err))
    } else {
        Add-Result 'FAIL' 'refusal-removed-podman-delegation' ('status ' + $r.Code + '; err=' + (Get-FirstLine $r.Err))
    }

    $r = Invoke-Case '& $E -c ''printf nope''' $hostSandboxWin
    if ($r.Code -ne 0) {
        Add-Result 'PASS' 'refusal-host-sandbox-workspace' ('status ' + $r.Code + '; ' + (Get-FirstLine $r.Err))
    } else {
        Add-Result 'FAIL' 'refusal-host-sandbox-workspace' ('launch inside ' + $hostSandboxWin + ' unexpectedly succeeded')
    }

    $r = Invoke-Case '''x'' | & $E -c cat' $projectA
    if ($r.Code -ne 0 -and $r.Err.Contains('pipeline input is unsupported')) {
        Add-Result 'PASS' 'refusal-windows-pipeline-input' ('status ' + $r.Code + '; ' + (Get-FirstLine $r.Err))
    } else {
        Add-Result 'FAIL' 'refusal-windows-pipeline-input' ('status ' + $r.Code + '; err=' + (Get-FirstLine $r.Err))
    }
    } while ($false)
} finally {
    if ($null -ne $lease -and -not [string]::IsNullOrEmpty($distro) -and $guestCleanupWslPaths.Count -gt 0) {
        $cleanLines = New-Object 'System.Collections.Generic.List[string]'
        $cleanLines.Add('cache_root="${XDG_CACHE_HOME:-$HOME/.cache}/hull/projects"')
        foreach ($wslPath in $guestCleanupWslPaths) {
            $q = ConvertTo-BashSingleQuote $wslPath
            $cleanLines.Add('c=$(readlink -f -- ' + $q + ' 2>/dev/null || printf %s ' + $q + '); h=$(printf %s "$c" | sha256sum | awk ''{print $1}''); rm -rf -- "$cache_root/$h"')
        }
        try {
            $null = Invoke-WslBash $distro $wslUser ($cleanLines -join '; ')
        } catch {
            $null = $_
        }
    }
    if (-not [string]::IsNullOrEmpty($agentsCreatedFile) -and [IO.File]::Exists($agentsCreatedFile)) {
        try { [IO.File]::Delete($agentsCreatedFile) } catch { $null = $_ }
    }
    if ($agentsCreatedDir -and -not [string]::IsNullOrEmpty($agentsHostDir) -and [IO.Directory]::Exists($agentsHostDir)) {
        try { [IO.Directory]::Delete($agentsHostDir, $false) } catch { $null = $_ }
    }
    if (-not [string]::IsNullOrEmpty($isoStateWin) -and [IO.Directory]::Exists($isoStateWin)) {
        try { Remove-Item -LiteralPath $isoStateWin -Recurse -Force -ErrorAction SilentlyContinue } catch { $null = $_ }
    }
    if ($null -ne $lease) {
        Exit-MachineSession $lease
    }
    if ([IO.Directory]::Exists($work)) {
        try { Remove-Item -LiteralPath $work -Recurse -Force -ErrorAction SilentlyContinue } catch { $null = $_ }
    }
}

$totalCount = $script:PassCount + $script:FailCount + $script:SkipCount
Write-LogLine ('=== SUMMARY pass=' + $script:PassCount + ' fail=' + $script:FailCount +
    ' skip=' + $script:SkipCount + ' total=' + $totalCount + ' ===')
Write-LogLine ('Report saved to: ' + $Output)
Save-Report

if ($script:FailCount -ne 0) {
    exit 1
}
exit 0
