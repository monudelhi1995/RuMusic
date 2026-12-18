# Runs `claude remote-control` while the Headroom proxy URL is switched off in ~/.claude/settings.json,
# then switches it back on. Copy this file into any project and run it from that project folder.
# Usage: .\Start-RemoteControl.ps1 [-Name "My Session"] [-RestoreAfter 60]
param(
    [string]$Name = (Split-Path -Leaf (Get-Location)),
    [int]$RestoreAfter = 60   # seconds to wait before restoring; answer the y/n prompts within this time
)

$settings = Join-Path $env:USERPROFILE '.claude\settings.json'
$on  = '"ANTHROPIC_BASE_URL"'
$off = '"_DISABLED_ANTHROPIC_BASE_URL"'

function Set-Proxy($enable) {
    $from, $to = if ($enable) { $off, $on } else { $on, $off }
    $text = [IO.File]::ReadAllText($settings)
    if ($text.Contains($from)) { [IO.File]::WriteAllText($settings, $text.Replace($from, $to)) }
}

Set-Proxy $false
# Detached timer restores the proxy even if this window is closed; the finally block covers Ctrl+C.
$restore = "`$t=[IO.File]::ReadAllText('$settings'); if(`$t.Contains('$off')){[IO.File]::WriteAllText('$settings',`$t.Replace('$off','$on'))}"
Start-Process powershell -WindowStyle Hidden -ArgumentList '-NoProfile', '-Command', "Start-Sleep $RestoreAfter; $restore"

try {
    Remove-Item Env:ANTHROPIC_BASE_URL -ErrorAction SilentlyContinue
    claude remote-control --name $Name
}
finally {
    Set-Proxy $true
}
