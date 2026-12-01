[CmdletBinding()]
param(
    [string]$Time = "13:00",
    [string]$TaskName = "GuaridaInstagram",
    [switch]$RequireApproval
)
# Registra una tarea diaria de Windows que ejecuta el scheduler. Uso:
#   powershell -ExecutionPolicy Bypass -File scripts\install_task.ps1 [-Time 13:00] [-RequireApproval]
$root = Split-Path -Parent $PSScriptRoot
$python = (Get-Command python).Source
$extra = if ($RequireApproval) { " --require-approval" } else { "" }
$action = New-ScheduledTaskAction -Execute $python -Argument "-m guarida.scheduler$extra" -WorkingDirectory $root
$trigger = New-ScheduledTaskTrigger -Daily -At $Time
$settings = New-ScheduledTaskSettingsSet -StartWhenAvailable -RestartCount 3 -RestartInterval (New-TimeSpan -Minutes 10)
Register-ScheduledTask -TaskName $TaskName -Action $action -Trigger $trigger -Settings $settings -Force | Out-Null
Write-Host "Tarea '$TaskName' registrada: todos los dias a las $Time ($python -m guarida.scheduler$extra)"
