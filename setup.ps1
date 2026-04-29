# Script de Setup com venv para IT Support Automation

Write-Host "======================================" -ForegroundColor Cyan
Write-Host "Criando ambiente virtual..." -ForegroundColor Green
Write-Host "======================================" -ForegroundColor Cyan

# Criar venv
python -m venv venv

# Ativar venv (Windows PowerShell)
.\venv\Scripts\Activate.ps1

# Instalar dependencias
Write-Host "" 
Write-Host "Instalando dependencias..." -ForegroundColor Green
pip install -r requirements.txt

Write-Host "" 
Write-Host "======================================" -ForegroundColor Green
Write-Host "Setup concluido!" -ForegroundColor Green
Write-Host "======================================" -ForegroundColor Green
Write-Host "" 
Write-Host "Para executar o script:" -ForegroundColor Cyan
Write-Host "  .\venv\Scripts\Activate.ps1" -ForegroundColor Yellow
Write-Host "  python main.py" -ForegroundColor Yellow
Write-Host "" 
