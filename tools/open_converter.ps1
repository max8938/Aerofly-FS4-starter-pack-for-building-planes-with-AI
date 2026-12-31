# Opens the Aerofly Aircraft Converter on a plane; Convert still has to be clicked. powershell -ExecutionPolicy Bypass -File open_converter.ps1 "<SDK>\aircraft\<plane>"
param([Parameter(Mandatory)][string]$Plane)   # source folder of the plane
$c = "$env:LOCALAPPDATA\Programs\Aerofly FS 4 Aircraft Converter"
$m = (Resolve-Path $Plane).Path
if (Get-Process aerofly_fs_4_aircraft_converter -ErrorAction SilentlyContinue) { 'The converter is already open: close it first.'; exit 1 }
# each argument is a double-quoted word with the path in single quotes inside; dir is the converter's folder, not bin64
Start-Process "$c\bin64\aerofly_fs_4_aircraft_converter.exe" -WorkingDirectory "$c\bin64" -ArgumentList "`"dir='$c'`"", "`"model='$m'`""
