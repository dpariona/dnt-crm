
# ==========================================
# DNT CRM AI - Estructura inicial Django
# ==========================================

$Proyecto = "H:\laragon\www\dnt-crm"

# Crear carpeta principal
New-Item -ItemType Directory -Force -Path $Proyecto | Out-Null

# Carpetas principales
$Carpetas = @(
    "requirements",
    "config",
    "apps",
    "services\assistant_api",
    "frontend"
)

foreach ($Carpeta in $Carpetas) {
    New-Item -ItemType Directory -Force -Path "$Proyecto\$Carpeta" | Out-Null
}

# Archivos iniciales
$Archivos = @(
    ".env",
    ".env.example",
    ".gitignore",
    "README.md",
    "requirements\base.txt",
    "requirements\development.txt",
    "requirements\production.txt"
)

foreach ($Archivo in $Archivos) {
    New-Item -ItemType File -Force -Path "$Proyecto\$Archivo" | Out-Null
}

# Crear entorno virtual Python
Set-Location $Proyecto
python -m venv .venv

Write-Host ""
Write-Host "======================================" -ForegroundColor Green
Write-Host " ESTRUCTURA DNT CRM AI CREADA" -ForegroundColor Green
Write-Host "======================================" -ForegroundColor Green
Write-Host "Ubicacion: $Proyecto"
Write-Host ""
