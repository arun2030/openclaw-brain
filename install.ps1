<#
.SYNOPSIS
OpenClaw Zero-Touch Deployment Installer for Windows
#>

Write-Host "=== OpenClaw Zero-Touch Deployment Installer ===" -ForegroundColor Green

# Check if Docker is installed
try {
    $dockerCheck = Get-Command "docker" -ErrorAction Stop
} catch {
    Write-Host "[ERROR] Docker is not installed or not in your PATH. Please install Docker Desktop and try again." -ForegroundColor Red
    exit 1
}

# Check if Docker daemon is running
$dockerInfo = docker info 2>&1
if ($LASTEXITCODE -ne 0) {
    Write-Host "[ERROR] Docker daemon is not running. Please start Docker Desktop and try again." -ForegroundColor Red
    exit 1
}

Write-Host "[OK] Docker daemon is running." -ForegroundColor Green

# Check if Docker Compose is available
$dockerComposeCheck = docker compose version 2>&1
if ($LASTEXITCODE -ne 0) {
    $dockerComposeOldCheck = docker-compose version 2>&1
    if ($LASTEXITCODE -ne 0) {
        Write-Host "[ERROR] Docker Compose is not available. Please install Docker Desktop and try again." -ForegroundColor Red
        exit 1
    }
}

# Copy .env.example to .env
if (-Not (Test-Path ".env")) {
    Write-Host "[INFO] Creating .env file from .env.example..." -ForegroundColor Yellow
    Copy-Item ".env.example" -Destination ".env"
} else {
    Write-Host "[OK] .env file already exists." -ForegroundColor Green
}

# Start Docker Compose
Write-Host "[INFO] Building and starting OpenClaw Engine containers (in detached mode)..." -ForegroundColor Yellow
docker compose up -d --build

if ($LASTEXITCODE -eq 0) {
    Write-Host "=== Deployment Successful ===" -ForegroundColor Green
    Write-Host "Use 'docker compose ps' to verify all 6 containers are Up."
    Write-Host "Use 'docker compose logs -f' to view real-time logs."
} else {
    # Fallback to docker-compose
    docker-compose up -d --build
    if ($LASTEXITCODE -eq 0) {
        Write-Host "=== Deployment Successful ===" -ForegroundColor Green
    } else {
        Write-Host "[ERROR] Deployment failed during docker compose." -ForegroundColor Red
        exit 1
    }
}
