param([string]$Source,[string]$Destination)
$ErrorActionPreference='Stop'
Add-Type -AssemblyName System.Speech
$chapters=Get-Content -LiteralPath $Source -Raw -Encoding UTF8 | ConvertFrom-Json
$speaker=New-Object System.Speech.Synthesis.SpeechSynthesizer
$speaker.Rate=0
$speaker.Volume=100
try {
  for($i=0;$i -lt $chapters.Count;$i++){
    $path=Join-Path $Destination ('{0:00}.wav' -f $i)
    $speaker.SetOutputToWaveFile($path)
    $speaker.Speak([string]$chapters[$i][3])
    $speaker.SetOutputToNull()
  }
} finally { $speaker.Dispose() }
