$base = "http://localhost:5000"
$paths = @(
  "/convert?value=10&from=km&to=mi",
  "/convert?value=5&from=kg&to=lb",
  "/convert?value=abc&from=km&to=mi",
  "/convert?value=1&from=km&to=kg",
  "/units",
  "/report"
)

1..60 | ForEach-Object {
  foreach ($p in $paths) {
    try { Invoke-WebRequest -UseBasicParsing "$base$p" | Out-Null }
    catch { }   # 400 and 500 responses are expected, ignore them
  }
  Start-Sleep -Milliseconds 300
}
Write-Host "Traffic finished"