# EduGenius AI - PowerShell Launcher
Write-Host "========================================================" -ForegroundColor Cyan
Write-Host "  Starting EduGenius AI Platform..." -ForegroundColor Green
Write-Host "========================================================" -ForegroundColor Cyan

$pyPath = "C:\Users\Hp\AppData\Local\Programs\Python\Python313\python.exe"

if (Test-Path $pyPath) {
    & $pyPath -m streamlit run app.py
} else {
    python -m streamlit run app.py
}
