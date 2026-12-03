Add-Type -AssemblyName System.Windows.Forms, System.Drawing
if (-not ('FF.W' -as [type])) {
Add-Type -Namespace FF -Name W -MemberDefinition @'
[DllImport("user32.dll")] public static extern bool SetProcessDPIAware();
[DllImport("user32.dll")] public static extern bool SetCursorPos(int x, int y);
[DllImport("user32.dll")] public static extern void mouse_event(int f, int dx, int dy, int d, int e);
[DllImport("user32.dll")] public static extern bool SetForegroundWindow(System.IntPtr h);
[DllImport("user32.dll")] public static extern bool ShowWindow(System.IntPtr h, int n);
[DllImport("user32.dll")] public static extern void keybd_event(byte k, byte s, int f, int e);
'@
}
[FF.W]::SetProcessDPIAware() | Out-Null
function Shot($name) {
  $b = [System.Windows.Forms.Screen]::PrimaryScreen.Bounds
  $bmp = New-Object System.Drawing.Bitmap $b.Width, $b.Height
  $g = [System.Drawing.Graphics]::FromImage($bmp); $g.CopyFromScreen($b.Location, [System.Drawing.Point]::Empty, $b.Size)
  $p = "C:\Users\Public\ff\shots\$name.png"; New-Item -ItemType Directory -Force -Path (Split-Path $p) | Out-Null
  $bmp.Save($p, [System.Drawing.Imaging.ImageFormat]::Png); $g.Dispose(); $bmp.Dispose(); "capture $p $($b.Width)x$($b.Height)"
}
function Click($x, $y, [switch]$Right) { [FF.W]::SetCursorPos($x, $y) | Out-Null; Start-Sleep -Milliseconds 150; if ($Right) { [FF.W]::mouse_event(8,0,0,0,0); [FF.W]::mouse_event(16,0,0,0,0) } else { [FF.W]::mouse_event(2,0,0,0,0); [FF.W]::mouse_event(4,0,0,0,0) }; Start-Sleep -Milliseconds 300 }
function Keys($k) { [System.Windows.Forms.SendKeys]::SendWait($k); Start-Sleep -Milliseconds 300 }
function Front($procName) { $p = Get-Process $procName -ErrorAction SilentlyContinue | Where-Object { $_.MainWindowHandle -ne 0 } | Select-Object -First 1; if ($p) { [FF.W]::ShowWindow($p.MainWindowHandle, 9) | Out-Null; [FF.W]::keybd_event(0x12,0,0,0); [FF.W]::SetForegroundWindow($p.MainWindowHandle) | Out-Null; [FF.W]::keybd_event(0x12,0,2,0); "devant $procName : $($p.MainWindowTitle)" } else { "absent $procName" } }
function Windows() { Get-Process | Where-Object { $_.MainWindowHandle -ne 0 } | ForEach-Object { "$($_.ProcessName) | $($_.MainWindowTitle)" } }
Add-Type -AssemblyName UIAutomationClient, UIAutomationTypes
# Cherche, dans les fenêtres d'un processus, un élément d'accessibilité par son nom (exact ou partiel).
function FindUia($procName, $name, [switch]$Partial, $timeoutS = 8) {
  $fin = (Get-Date).AddSeconds($timeoutS)
  while ((Get-Date) -lt $fin) {
    foreach ($p in (Get-Process $procName -ErrorAction SilentlyContinue | Where-Object { $_.MainWindowHandle -ne 0 })) {
      $root = [System.Windows.Automation.AutomationElement]::FromHandle($p.MainWindowHandle)
      $all = $root.FindAll([System.Windows.Automation.TreeScope]::Descendants, [System.Windows.Automation.Condition]::TrueCondition)
      foreach ($e in $all) {
        $n = $e.Current.Name
        if (($Partial -and $n -like "*$name*") -or ((-not $Partial) -and $n -eq $name)) {
          $r = $e.Current.BoundingRectangle
          if ($r.Width -gt 0 -and -not $e.Current.IsOffscreen) { return $e }
        }
      }
    }
    Start-Sleep -Milliseconds 400
  }
  return $null
}
function ClickUia($procName, $name, [switch]$Partial) {
  $e = FindUia $procName $name -Partial:$Partial
  if (-not $e) { throw "élément introuvable : $name" }
  $r = $e.Current.BoundingRectangle
  Click ([int]($r.X + $r.Width / 2)) ([int]($r.Y + $r.Height / 2))
  "clic $name ($([int]$r.X),$([int]$r.Y),$([int]$r.Width)x$([int]$r.Height))"
}
function ListUia($procName, $filter) {
  foreach ($p in (Get-Process $procName -ErrorAction SilentlyContinue | Where-Object { $_.MainWindowHandle -ne 0 })) {
    $root = [System.Windows.Automation.AutomationElement]::FromHandle($p.MainWindowHandle)
    $root.FindAll([System.Windows.Automation.TreeScope]::Descendants, [System.Windows.Automation.Condition]::TrueCondition) | Where-Object { $_.Current.Name -like "*$filter*" -and -not $_.Current.IsOffscreen } | ForEach-Object { "$($_.Current.ControlType.ProgrammaticName) | $($_.Current.Name) | $([int]$_.Current.BoundingRectangle.X),$([int]$_.Current.BoundingRectangle.Y)" }
  }
}
if (-not ('FF.G' -as [type])) {
Add-Type -Namespace FF -Name G -MemberDefinition @'
[DllImport("user32.dll")] public static extern System.IntPtr GetForegroundWindow();
[DllImport("user32.dll", CharSet=CharSet.Unicode)] public static extern int GetWindowText(System.IntPtr h, System.Text.StringBuilder s, int n);
[DllImport("user32.dll")] public static extern int GetWindowThreadProcessId(System.IntPtr h, out int pid);
'@
}
# Garde : la fenêtre au premier plan doit appartenir au processus attendu et contenir le titre attendu.
function FrontTitle() { $h = [FF.G]::GetForegroundWindow(); $sb = New-Object System.Text.StringBuilder 512; [FF.G]::GetWindowText($h, $sb, 512) | Out-Null; $pid2 = 0; [FF.G]::GetWindowThreadProcessId($h, [ref]$pid2) | Out-Null; $p = (Get-Process -Id $pid2 -ErrorAction SilentlyContinue).ProcessName; "$p|$($sb.ToString())" }
function AssertFront($procName, $titlePart) { $t = FrontTitle; if (-not ($t -like "$procName|*$titlePart*")) { throw "fenêtre au premier plan inattendue : $t" }; if ($t -like '*Essai soulignement*') { throw 'brouillon d''une autre session au premier plan' } }
function SafeKeys($procName, $titlePart, $k) { AssertFront $procName $titlePart; Keys $k }
if (-not ('FF.S' -as [type])) {
Add-Type -Namespace FF -Name S -MemberDefinition @'
[DllImport("user32.dll")] public static extern void SwitchToThisWindow(System.IntPtr h, bool alt);
'@
}
# Met au premier plan la fenêtre d'un processus dont le titre contient titlePart, puis le vérifie.
function Bring($procName, $titlePart) {
  $p = Get-Process $procName -ErrorAction SilentlyContinue | Where-Object { $_.MainWindowHandle -ne 0 -and $_.MainWindowTitle -like "*$titlePart*" } | Select-Object -First 1
  if (-not $p) { throw "fenêtre absente : $procName $titlePart" }
  for ($i = 0; $i -lt 5; $i++) {
    [FF.W]::keybd_event(0x12,0,0,0); [FF.S]::SwitchToThisWindow($p.MainWindowHandle, $true); [FF.W]::SetForegroundWindow($p.MainWindowHandle) | Out-Null; [FF.W]::keybd_event(0x12,0,2,0)
    Start-Sleep -Milliseconds 500
    if ((FrontTitle) -like "$procName|*$titlePart*") { return "devant : $procName" }
  }
  throw "impossible de mettre devant : $procName $titlePart (premier plan : $(FrontTitle))"
}
function SafeClick($procName, $titlePart, $x, $y) { AssertFront $procName $titlePart; Click $x $y }
function SafeClickUia($procName, $titlePart, $name, [switch]$Partial) { AssertFront $procName $titlePart; ClickUia $procName $name -Partial:$Partial }
function SafeClick($procName, $titlePart, $x, $y) { Bring $procName $titlePart | Out-Null; AssertFront $procName $titlePart; Click $x $y }
function SafeKeys($procName, $titlePart, $k) { Bring $procName $titlePart | Out-Null; AssertFront $procName $titlePart; Keys $k }
function SafeClickUia($procName, $titlePart, $name, [switch]$Partial) { Bring $procName $titlePart | Out-Null; AssertFront $procName $titlePart; ClickUia $procName $name -Partial:$Partial }
if (-not ('FF.P' -as [type])) {
Add-Type -Namespace FF -Name P -MemberDefinition @'
[StructLayout(LayoutKind.Sequential)] public struct PT { public int X; public int Y; }
[DllImport("user32.dll")] public static extern System.IntPtr WindowFromPoint(PT p);
[DllImport("user32.dll")] public static extern System.IntPtr GetAncestor(System.IntPtr h, int flags);
'@
}
# Le point visé doit appartenir à une fenêtre du processus attendu, jamais au brouillon d'une autre session.
function AssertPoint($procName, $x, $y) {
  $pt = New-Object FF.P+PT; $pt.X = $x; $pt.Y = $y
  $h = [FF.P]::GetAncestor([FF.P]::WindowFromPoint($pt), 2)
  $pid2 = 0; [FF.G]::GetWindowThreadProcessId($h, [ref]$pid2) | Out-Null
  $p = (Get-Process -Id $pid2 -ErrorAction SilentlyContinue).ProcessName
  $sb = New-Object System.Text.StringBuilder 512; [FF.G]::GetWindowText($h, $sb, 512) | Out-Null
  if ($p -ne $procName -or $sb.ToString() -like '*Essai soulignement*') { throw "clic refusé en ($x,$y) : la fenêtre visée est $p|$($sb.ToString())" }
}
function Bring($procName, $titlePart, [switch]$NoMax) {
  $p = Get-Process $procName -ErrorAction SilentlyContinue | Where-Object { $_.MainWindowHandle -ne 0 -and $_.MainWindowTitle -like "*$titlePart*" } | Select-Object -First 1
  if (-not $p) { throw "fenêtre absente : $procName $titlePart" }
  if ((FrontTitle) -like "$procName|*$titlePart*") { return "déjà devant : $procName" }
  for ($i = 0; $i -lt 5; $i++) {
    [FF.W]::keybd_event(0x12,0,0,0); [FF.S]::SwitchToThisWindow($p.MainWindowHandle, $true); [FF.W]::SetForegroundWindow($p.MainWindowHandle) | Out-Null; [FF.W]::keybd_event(0x12,0,2,0)
    if (-not $NoMax) { [FF.W]::ShowWindow($p.MainWindowHandle, 3) | Out-Null }
    Start-Sleep -Milliseconds 500
    if ((FrontTitle) -like "$procName|*$titlePart*") { return "devant : $procName" }
  }
  throw "impossible de mettre devant : $procName $titlePart (premier plan : $(FrontTitle))"
}
function SafeClick($procName, $titlePart, $x, $y) { Bring $procName $titlePart | Out-Null; AssertFront $procName $titlePart; AssertPoint $procName $x $y; Click $x $y }
function SafeClickUia($procName, $titlePart, $name, [switch]$Partial) {
  Bring $procName $titlePart | Out-Null; AssertFront $procName $titlePart
  $e = FindUia $procName $name -Partial:$Partial; if (-not $e) { throw "élément introuvable : $name" }
  $r = $e.Current.BoundingRectangle; $x = [int]($r.X + $r.Width / 2); $y = [int]($r.Y + $r.Height / 2)
  AssertPoint $procName $x $y; Click $x $y; "clic $name ($x,$y)"
}
function SafeWheel($procName, $titlePart, $x, $y, $notches) { Bring $procName $titlePart | Out-Null; AssertFront $procName $titlePart; AssertPoint $procName $x $y; [FF.W]::SetCursorPos($x, $y) | Out-Null; for ($i = 0; $i -lt [Math]::Abs($notches); $i++) { [FF.W]::mouse_event(0x0800, 0, 0, $(if ($notches -lt 0) { -120 } else { 120 }), 0); Start-Sleep -Milliseconds 60 } }
# Amène dans la vue un élément, même hors de l'écran, par UI Automation (ScrollItemPattern).
function ScrollUia($procName, $name, [switch]$Partial) {
  foreach ($p in (Get-Process $procName -ErrorAction SilentlyContinue | Where-Object { $_.MainWindowHandle -ne 0 })) {
    $root = [System.Windows.Automation.AutomationElement]::FromHandle($p.MainWindowHandle)
    foreach ($e in $root.FindAll([System.Windows.Automation.TreeScope]::Descendants, [System.Windows.Automation.Condition]::TrueCondition)) {
      $n = $e.Current.Name
      if (($Partial -and $n -like "*$name*") -or ((-not $Partial) -and $n -eq $name)) {
        $sp = $null
        if ($e.TryGetCurrentPattern([System.Windows.Automation.ScrollItemPattern]::Pattern, [ref]$sp)) { $sp.ScrollIntoView(); Start-Sleep -Milliseconds 600; return "vu : $n" }
      }
    }
  }
  throw "élément à faire défiler introuvable : $name"
}
# Fenêtres visées par leur titre (Outlook a plusieurs fenêtres dans un seul processus).
function TopWin($titlePart) {
  $root = [System.Windows.Automation.AutomationElement]::RootElement
  foreach ($w in $root.FindAll([System.Windows.Automation.TreeScope]::Children, [System.Windows.Automation.Condition]::TrueCondition)) {
    if ($w.Current.Name -like "*$titlePart*" -and $w.Current.Name -notlike '*Essai soulignement*') { return $w }
  }
  return $null
}
function TitleAtPoint($x, $y) { $pt = New-Object FF.P+PT; $pt.X = $x; $pt.Y = $y; $h = [FF.P]::GetAncestor([FF.P]::WindowFromPoint($pt), 2); $sb = New-Object System.Text.StringBuilder 512; [FF.G]::GetWindowText($h, $sb, 512) | Out-Null; $sb.ToString() }
function BringWin($titlePart) {
  $w = TopWin $titlePart; if (-not $w) { throw "fenêtre absente : $titlePart" }
  $h = [System.IntPtr]$w.Current.NativeWindowHandle
  if ((FrontTitle) -like "*|*$titlePart*") { return }
  for ($i = 0; $i -lt 5; $i++) { [FF.S]::SwitchToThisWindow($h, $true); [FF.W]::SetForegroundWindow($h) | Out-Null; [FF.W]::ShowWindow($h, 3) | Out-Null; Start-Sleep -Milliseconds 500; if ((FrontTitle) -like "*|*$titlePart*") { return } }
  throw "impossible de mettre devant : $titlePart (premier plan : $(FrontTitle))"
}
function GuardWin($titlePart, $x, $y) {
  $t = FrontTitle; if ($t -notlike "*|*$titlePart*" -or $t -like '*Essai soulignement*') { throw "premier plan inattendu : $t" }
  if ($x -ne $null) { $tp = TitleAtPoint $x $y; if ($tp -notlike "*$titlePart*" -or $tp -like '*Essai soulignement*') { throw "clic refusé en ($x,$y) : fenêtre visée « $tp »" } }
}
function FindIn($titlePart, $name, [switch]$Partial, $timeoutS = 8) {
  $fin = (Get-Date).AddSeconds($timeoutS)
  while ((Get-Date) -lt $fin) {
    $w = TopWin $titlePart
    if ($w) { foreach ($e in $w.FindAll([System.Windows.Automation.TreeScope]::Descendants, [System.Windows.Automation.Condition]::TrueCondition)) { $n = $e.Current.Name; if ((($Partial -and $n -like "*$name*") -or ((-not $Partial) -and $n -eq $name)) -and $e.Current.BoundingRectangle.Width -gt 0 -and -not $e.Current.IsOffscreen) { return $e } } }
    Start-Sleep -Milliseconds 400
  }
  return $null
}
function ClickIn($titlePart, $name, [switch]$Partial) {
  BringWin $titlePart
  $e = FindIn $titlePart $name -Partial:$Partial; if (-not $e) { throw "élément introuvable dans « $titlePart » : $name" }
  $r = $e.Current.BoundingRectangle; $x = [int]($r.X + $r.Width / 2); $y = [int]($r.Y + $r.Height / 2)
  GuardWin $titlePart $x $y; Click $x $y; "clic $name ($x,$y)"
}
function ClickAt($titlePart, $x, $y) { BringWin $titlePart; GuardWin $titlePart $x $y; Click $x $y }
function KeysIn($titlePart, $k) { BringWin $titlePart; GuardWin $titlePart; Keys $k }
function ListIn($titlePart, $filter) { $w = TopWin $titlePart; if ($w) { $w.FindAll([System.Windows.Automation.TreeScope]::Descendants, [System.Windows.Automation.Condition]::TrueCondition) | Where-Object { $_.Current.Name -like "*$filter*" -and -not $_.Current.IsOffscreen } | ForEach-Object { "$($_.Current.ControlType.ProgrammaticName) | $($_.Current.Name.Substring(0, [Math]::Min(120, $_.Current.Name.Length))) | $([int]$_.Current.BoundingRectangle.X),$([int]$_.Current.BoundingRectangle.Y),$([int]$_.Current.BoundingRectangle.Width)x$([int]$_.Current.BoundingRectangle.Height)" } } }
