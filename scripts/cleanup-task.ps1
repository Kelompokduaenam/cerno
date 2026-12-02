param([ValidateSet('install','status','run','uninstall')][string]$Action='status')
$ErrorActionPreference='Stop'
$repoDir = Split-Path -Parent $PSScriptRoot
$pythonExe = Join-Path $repoDir 'apps/api/.venv/Scripts/python.exe'
$hash = [System.Security.Cryptography.SHA256]::Create().ComputeHash([Text.Encoding]::UTF8.GetBytes($repoDir.ToLowerInvariant()))
$taskName = 'CERNO-Cleanup-' + ([BitConverter]::ToString($hash).Replace('-','').Substring(0,10))
switch ($Action) {
 'install' {
  if (!(Test-Path -LiteralPath $pythonExe)) { throw 'Virtualenv CERNO belum tersedia.' }
  $identity = [Security.Principal.WindowsIdentity]::GetCurrent().Name
  $taskAction = New-ScheduledTaskAction -Execute ($pythonExe -replace 'python.exe$','pythonw.exe') -Argument '-m app.maintenance' -WorkingDirectory (Join-Path $repoDir 'apps/api')
  $interval = New-ScheduledTaskTrigger -Once -At (Get-Date).AddMinutes(1) -RepetitionInterval (New-TimeSpan -Minutes 15)
  $login = New-ScheduledTaskTrigger -AtLogOn -User $identity
  $settings = New-ScheduledTaskSettingsSet -StartWhenAvailable -MultipleInstances IgnoreNew -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -Hidden
  $principal = New-ScheduledTaskPrincipal -UserId $identity -LogonType Interactive -RunLevel Limited
  Register-ScheduledTask -TaskName $taskName -Action $taskAction -Trigger @($interval,$login) -Settings $settings -Principal $principal -Force | Out-Null
 }
 'run' { Start-ScheduledTask -TaskName $taskName }
 'uninstall' { Unregister-ScheduledTask -TaskName $taskName -Confirm:$false; return }
}
$task = Get-ScheduledTask -TaskName $taskName
$info = Get-ScheduledTaskInfo -TaskName $taskName
[pscustomobject]@{TaskName=$taskName;State=$task.State;LastRunTime=$info.LastRunTime;LastTaskResult=$info.LastTaskResult;NextRunTime=$info.NextRunTime} | Format-List
