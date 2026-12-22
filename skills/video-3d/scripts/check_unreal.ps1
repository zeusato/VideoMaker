# Windows only. Inventory, no installation, no changes to engine or projects.
[CmdletBinding()]
param([string]$EngineRoot, [string]$Project, [switch]$SkipDxDiag)
$ErrorActionPreference = 'Stop'
if ($env:OS -ne 'Windows_NT') { throw 'Use the native inventory on this OS.' }

$roots = @($EngineRoot)
$manifest = Join-Path $env:ProgramData 'Epic/UnrealEngineLauncher/LauncherInstalled.dat'
if (Test-Path -LiteralPath $manifest) {
    try {
        $apps = (Get-Content -LiteralPath $manifest -Raw | ConvertFrom-Json).InstallationList
        $roots += @($apps | Where-Object AppName -Like 'UE_*' | ForEach-Object InstallLocation)
    } catch { Write-Warning 'Cannot read Epic manifest. Use -EngineRoot for a custom install.' }
}
$builds = Get-ItemProperty -LiteralPath 'HKCU:/Software/Epic Games/Unreal Engine/Builds' -ErrorAction SilentlyContinue
if ($builds) {
    $roots += @($builds.PSObject.Properties | Where-Object Name -NotLike 'PS*' | ForEach-Object Value)
}
$roots += @(Get-ChildItem -LiteralPath "$env:ProgramFiles/Epic Games" -Directory -Filter 'UE_*' -ErrorAction SilentlyContinue | ForEach-Object FullName)
$engines = foreach ($root in ($roots | Where-Object { $_ } | Sort-Object -Unique)) {
    $exe = Join-Path $root 'Engine/Binaries/Win64/UnrealEditor-Cmd.exe'
    if (Test-Path -LiteralPath $exe -PathType Leaf) {
        $version = Join-Path $root 'Engine/Build/Build.version'
        $tag = 'unknown'
        if (Test-Path -LiteralPath $version -PathType Leaf) {
            try {
                $v = Get-Content -LiteralPath $version -Raw | ConvertFrom-Json
                $tag = "$($v.MajorVersion).$($v.MinorVersion).$($v.PatchVersion)"
            } catch { Write-Warning "Cannot parse $version" }
        }
        [pscustomobject]@{Version=$tag; EditorCmd=(Resolve-Path -LiteralPath $exe).Path}
    }
}
$info = $null
if ($Project) {
    if ([IO.Path]::GetExtension($Project) -ne '.uproject') { throw 'Expected a .uproject file' }
    $p = Get-Content -LiteralPath $Project -Raw | ConvertFrom-Json
    $info = [pscustomobject]@{Association=$p.EngineAssociation; ExplicitPlugins=@($p.Plugins | Where-Object { $_.Enabled } | ForEach-Object Name)}
}
$graphics = @()
if (-not $SkipDxDiag) {
    $xmlPath = Join-Path ([IO.Path]::GetTempPath()) ("ue-{0}.xml" -f [guid]::NewGuid())
    try {
        $dx = Start-Process -FilePath "$env:SystemRoot/System32/dxdiag.exe" -ArgumentList "/whql:off /x ""$xmlPath""" -WindowStyle Hidden -PassThru
        if (-not $dx.WaitForExit(120000)) {
            $dx.Kill()
            $dx.WaitForExit()
            throw 'DxDiag timed out'
        }
        $dx.Refresh()
        if ($dx.ExitCode -ne 0) { throw 'DxDiag failed' }
        $doc = New-Object System.Xml.XmlDocument
        $doc.Load($xmlPath)
        $graphics = @($doc.DxDiag.DisplayDevices.DisplayDevice | Where-Object { $_.CardName } |
            Select-Object CardName, DedicatedMemory, SharedMemory, DriverVersion, FeatureLevels |
            Sort-Object CardName, DedicatedMemory, SharedMemory, DriverVersion, FeatureLevels -Unique)
    } catch { Write-Warning 'No DxDiag details. Verify dedicated graphics memory manually.' }
    finally {
        if (Test-Path -LiteralPath $xmlPath -PathType Leaf) { Remove-Item -LiteralPath $xmlPath -Force }
    }
}
if (-not $graphics) {
    $graphics = @(Get-CimInstance Win32_VideoController | Select-Object Name, DriverVersion)
}
$os = Get-CimInstance Win32_OperatingSystem
$disks = Get-CimInstance Win32_LogicalDisk -Filter 'DriveType=3' | ForEach-Object {
    [pscustomobject]@{Drive=$_.DeviceID; FreeGiB=[math]::Round($_.FreeSpace/1GB,1)}
}
[pscustomobject]@{
    OS="$($os.Caption) $($os.BuildNumber)"
    CPU=@(Get-CimInstance Win32_Processor | ForEach-Object Name)
    InstalledGiB=[math]::Round((Get-CimInstance Win32_PhysicalMemory | Measure-Object Capacity -Sum).Sum/1GB,1)
    Graphics=$graphics
    Disks=@($disks)
    Editors=@($engines)
    Project=$info
} | ConvertTo-Json -Depth 5
