# Development script for Accountants AI Agent with auto-reload (PowerShell)

param(
    [Parameter(Position=0)]
    [string]$Command = "start"
)

# Function to print colored output
function Write-Status {
    param([string]$Message)
    Write-Host "[INFO] $Message" -ForegroundColor Blue
}

function Write-Success {
    param([string]$Message)
    Write-Host "[SUCCESS] $Message" -ForegroundColor Green
}

function Write-Warning {
    param([string]$Message)
    Write-Host "[WARNING] $Message" -ForegroundColor Yellow
}

function Write-Error {
    param([string]$Message)
    Write-Host "[ERROR] $Message" -ForegroundColor Red
}

# Function to check if Docker is running
function Test-Docker {
    try {
        docker info | Out-Null
        return $true
    }
    catch {
        return $false
    }
}

# Function to check if .env file exists
function Test-EnvFile {
    if (-not (Test-Path ".env")) {
        Write-Warning ".env file not found. Creating from template..."
        if (Test-Path "env_template.txt") {
            Copy-Item "env_template.txt" ".env"
            Write-Success "Created .env file from template. Please update with your configuration."
        }
        else {
            Write-Error "No .env file or env_template.txt found. Please create .env file with required environment variables."
            exit 1
        }
    }
}

# Function to start development environment
function Start-Dev {
    Write-Status "Starting development environment with auto-reload..."
    
    if (-not (Test-Docker)) {
        Write-Error "Docker is not running. Please start Docker and try again."
        exit 1
    }
    
    Test-EnvFile
    
    # Build and start services
    docker-compose -f docker-compose.dev.yml up --build -d
    
    Write-Success "Development environment started!"
    Write-Status "Services available at:"
    Write-Status "  Frontend: http://localhost:8501"
    Write-Status "  Backend:  http://localhost:8000"
    Write-Status "  PgAdmin:  http://localhost:5051"
    Write-Status ""
    Write-Status "Auto-reload is enabled! Changes to your code will automatically restart the services."
    Write-Status "Use './dev.ps1 logs' to view logs or './dev.ps1 stop' to stop the environment."
}

# Function to stop development environment
function Stop-Dev {
    Write-Status "Stopping development environment..."
    docker-compose -f docker-compose.dev.yml down
    Write-Success "Development environment stopped!"
}

# Function to restart development environment
function Restart-Dev {
    Write-Status "Restarting development environment..."
    Stop-Dev
    Start-Dev
}

# Function to view logs
function Show-Logs {
    Write-Status "Showing logs (Ctrl+C to exit)..."
    docker-compose -f docker-compose.dev.yml logs -f
}

# Function to rebuild containers
function Rebuild-Containers {
    Write-Status "Rebuilding containers..."
    docker-compose -f docker-compose.dev.yml down
    docker-compose -f docker-compose.dev.yml build --no-cache
    docker-compose -f docker-compose.dev.yml up -d
    Write-Success "Containers rebuilt and started!"
}

# Function to clean up everything
function Clean-Environment {
    Write-Warning "This will remove all containers, volumes, and images. Are you sure? (y/N)"
    $response = Read-Host
    if ($response -eq "y" -or $response -eq "Y") {
        Write-Status "Cleaning up development environment..."
        docker-compose -f docker-compose.dev.yml down -v --rmi all
        docker system prune -f
        Write-Success "Cleanup completed!"
    }
    else {
        Write-Status "Cleanup cancelled."
    }
}

# Function to show status
function Show-Status {
    Write-Status "Development environment status:"
    docker-compose -f docker-compose.dev.yml ps
}

# Function to show help
function Show-Help {
    Write-Host "Accountants AI Agent - Development Script" -ForegroundColor Cyan
    Write-Host ""
    Write-Host "Usage: ./dev.ps1 [COMMAND]"
    Write-Host ""
    Write-Host "Commands:"
    Write-Host "  start     Start development environment with auto-reload"
    Write-Host "  stop      Stop development environment"
    Write-Host "  restart   Restart development environment"
    Write-Host "  logs      View logs from all services"
    Write-Host "  rebuild   Rebuild containers from scratch"
    Write-Host "  clean     Remove all containers, volumes, and images"
    Write-Host "  status    Show status of all services"
    Write-Host "  help      Show this help message"
    Write-Host ""
    Write-Host "Auto-reload features:"
    Write-Host "  • Backend: Uses uvicorn --reload for automatic restart on code changes"
    Write-Host "  • Frontend: Uses streamlit --server.runOnSave for automatic restart on code changes"
    Write-Host "  • Volume mounts: Local code is mounted into containers for instant updates"
    Write-Host ""
    Write-Host "Services:"
    Write-Host "  • Frontend: http://localhost:8501"
    Write-Host "  • Backend:  http://localhost:8000"
    Write-Host "  • PgAdmin:  http://localhost:5051"
}

# Main script logic
switch ($Command.ToLower()) {
    "start" { Start-Dev }
    "stop" { Stop-Dev }
    "restart" { Restart-Dev }
    "logs" { Show-Logs }
    "rebuild" { Rebuild-Containers }
    "clean" { Clean-Environment }
    "status" { Show-Status }
    "help" { Show-Help }
    default {
        Write-Error "Unknown command: $Command"
        Write-Host ""
        Show-Help
        exit 1
    }
} 