$ErrorActionPreference = 'Stop'
Set-Location -LiteralPath $PSScriptRoot
# Select the address before setup so the printed URL matches the server.
$port = 8501
$probe = [Net.Sockets.TcpListener]::new([Net.IPAddress]::Loopback, $port)
try {
    try { $probe.Start() } catch [Net.Sockets.SocketException] {
        $probe.Stop()
        $probe = [Net.Sockets.TcpListener]::new([Net.IPAddress]::Loopback, 0)
        $probe.Start()
    }
    $port = $probe.LocalEndpoint.Port
} finally { $probe.Stop() }
Write-Host "Dashboard URL: http://127.0.0.1:$port"
Write-Host "The dashboard opens for connections after sign-in."
function Get-Sha256([string] $Path) {
    $algorithm = [Security.Cryptography.SHA256]::Create()
    $stream = [IO.File]::OpenRead($Path)
    try {
        return [BitConverter]::ToString($algorithm.ComputeHash($stream)).Replace('-', '')
    } finally {
        $stream.Dispose()
        $algorithm.Dispose()
    }
}
$interpreter = Join-Path $PSScriptRoot '.runtime/tools/python.exe'
if (-not (Test-Path -LiteralPath $interpreter)) {
    $archive = Join-Path ([IO.Path]::GetTempPath()) ('cybersentinel-' + [guid]::NewGuid() + '.zip')
    try {
        Invoke-WebRequest -UseBasicParsing -Uri 'https://api.nuget.org/v3-flatcontainer/python/3.12.10/python.3.12.10.nupkg' -OutFile $archive
        if ((Get-Sha256 $archive) -ne '0EB85C2DFCCCCF1B17352DE4C397F69194035B7D37149EACC16F1147D93DE3B8') { throw 'Python package checksum mismatch' }
        Expand-Archive -LiteralPath $archive -DestinationPath '.runtime' -Force
    } finally {
        if (Test-Path -LiteralPath $archive) { Remove-Item -LiteralPath $archive }
    }
}
$requirementsHash = (Get-Sha256 (Join-Path $PSScriptRoot 'requirements.txt'))
$marker = '.runtime/dependencies.txt'
if (!(Test-Path $marker) -or (Get-Content $marker -Raw).Trim() -ne $requirementsHash) {
    & $interpreter -m pip install --disable-pip-version-check -r requirements.txt
    if ($LASTEXITCODE -ne 0) { throw 'Dependency installation failed. Run again to retry.' }
    Set-Content $marker $requirementsHash
}
if (!(Test-Path '.runtime/llm/qwen.gguf') -or !(Test-Path '.runtime/llm/llama-cli.exe')) {
    & $interpreter setup_llm.py
    if ($LASTEXITCODE -ne 0) { Write-Warning 'AI download incomplete. The offline dashboard is available.' }
}
Write-Host "Sign in as harikrishnan200665@gmail.com"
$failures = 0
$recent = New-Object 'System.Collections.Generic.Queue[object]'
do {
    $secret = Read-Host 'Password' -AsSecureString
    $pointer = [Runtime.InteropServices.Marshal]::SecureStringToBSTR($secret)
    $algorithm = [Security.Cryptography.SHA256]::Create()
    try {
        $bytes = [Text.Encoding]::UTF8.GetBytes([Runtime.InteropServices.Marshal]::PtrToStringBSTR($pointer))
        $digest = [BitConverter]::ToString($algorithm.ComputeHash($bytes)).Replace('-', '')
        $accepted = ($digest -eq 'EF797C8118F02DFB649607DD5D3F8C7623048C9C063D532CC95C5ED7A898A64F')
    } finally {
        if ($bytes) { [Array]::Clear($bytes, 0, $bytes.Length) }
        [Runtime.InteropServices.Marshal]::ZeroFreeBSTR($pointer)
        $algorithm.Dispose()
        $secret.Dispose()
    }
    if (!$accepted) {
        $failures++
        Write-Host "Sign-in failed. Attempts recorded: $failures. Enter your password again."
    }
    if ($recent.Count -ge 20) { [void]$recent.Dequeue() }
    $recent.Enqueue(@{ time = [DateTime]::UtcNow.ToString('HH:mm:ss'); accepted = $accepted; failures = $failures })
} until ($accepted)
$env:CYBERSENTINEL_DEMO = ConvertTo-Json -InputObject @{ failures = $failures; recent = $recent.ToArray() } -Depth 4 -Compress
Write-Host "Starting CyberSentinel. Open http://127.0.0.1:$port when ready."
& $interpreter -m streamlit run app.py --server.port $port --theme.base dark --theme.primaryColor "#56D8C4" --theme.backgroundColor "#101820" --theme.secondaryBackgroundColor "#1B2A36" --theme.textColor "#E4EDF1" --server.headless true --server.address 127.0.0.1 --browser.gatherUsageStats false
exit $LASTEXITCODE
