$ErrorActionPreference = 'Stop'
Set-Location -LiteralPath $PSScriptRoot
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
Write-Host "Starting CyberSentinel. Open the Local URL printed below when Streamlit is ready."
& $interpreter -m streamlit run app.py --server.headless true --server.address 127.0.0.1 --browser.gatherUsageStats false
exit $LASTEXITCODE
