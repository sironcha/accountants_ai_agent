#!/bin/bash

# Development script for Accountants AI Agent with auto-reload

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Function to print colored output
print_status() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

print_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Function to check if Docker is running
check_docker() {
    if ! docker info > /dev/null 2>&1; then
        print_error "Docker is not running. Please start Docker and try again."
        exit 1
    fi
}

# Function to check if .env file exists
check_env() {
    if [ ! -f .env ]; then
        print_warning ".env file not found. Creating from template..."
        if [ -f env_template.txt ]; then
            cp env_template.txt .env
            print_success "Created .env file from template. Please update with your configuration."
        else
            print_error "No .env file or env_template.txt found. Please create .env file with required environment variables."
            exit 1
        fi
    fi
}

# Function to start development environment
start_dev() {
    print_status "Starting development environment with auto-reload..."
    
    check_docker
    check_env
    
    # Build and start services
    docker-compose -f docker-compose.dev.yml up --build -d
    
    print_success "Development environment started!"
    print_status "Services available at:"
    print_status "  Frontend: http://localhost:8501"
    print_status "  Backend:  http://localhost:8000"
    print_status "  PgAdmin:  http://localhost:5051"
    print_status ""
    print_status "Auto-reload is enabled! Changes to your code will automatically restart the services."
    print_status "Use './dev.sh logs' to view logs or './dev.sh stop' to stop the environment."
}

# Function to stop development environment
stop_dev() {
    print_status "Stopping development environment..."
    docker-compose -f docker-compose.dev.yml down
    print_success "Development environment stopped!"
}

# Function to restart development environment
restart_dev() {
    print_status "Restarting development environment..."
    stop_dev
    start_dev
}

# Function to view logs
logs() {
    print_status "Showing logs (Ctrl+C to exit)..."
    docker-compose -f docker-compose.dev.yml logs -f
}

# Function to rebuild containers
rebuild() {
    print_status "Rebuilding containers..."
    docker-compose -f docker-compose.dev.yml down
    docker-compose -f docker-compose.dev.yml build --no-cache
    docker-compose -f docker-compose.dev.yml up -d
    print_success "Containers rebuilt and started!"
}

# Function to clean up everything
clean() {
    print_warning "This will remove all containers, volumes, and images. Are you sure? (y/N)"
    read -r response
    if [[ "$response" =~ ^([yY][eE][sS]|[yY])$ ]]; then
        print_status "Cleaning up development environment..."
        docker-compose -f docker-compose.dev.yml down -v --rmi all
        docker system prune -f
        print_success "Cleanup completed!"
    else
        print_status "Cleanup cancelled."
    fi
}

# Function to show status
status() {
    print_status "Development environment status:"
    docker-compose -f docker-compose.dev.yml ps
}

# Function to show help
show_help() {
    echo "Accountants AI Agent - Development Script"
    echo ""
    echo "Usage: ./dev.sh [COMMAND]"
    echo ""
    echo "Commands:"
    echo "  start     Start development environment with auto-reload"
    echo "  stop      Stop development environment"
    echo "  restart   Restart development environment"
    echo "  logs      View logs from all services"
    echo "  rebuild   Rebuild containers from scratch"
    echo "  clean     Remove all containers, volumes, and images"
    echo "  status    Show status of all services"
    echo "  help      Show this help message"
    echo ""
    echo "Auto-reload features:"
    echo "  • Backend: Uses uvicorn --reload for automatic restart on code changes"
    echo "  • Frontend: Uses streamlit --server.runOnSave for automatic restart on code changes"
    echo "  • Volume mounts: Local code is mounted into containers for instant updates"
    echo ""
    echo "Services:"
    echo "  • Frontend: http://localhost:8501"
    echo "  • Backend:  http://localhost:8000"
    echo "  • PgAdmin:  http://localhost:5051"
}

# Main script logic
case "${1:-start}" in
    start)
        start_dev
        ;;
    stop)
        stop_dev
        ;;
    restart)
        restart_dev
        ;;
    logs)
        logs
        ;;
    rebuild)
        rebuild
        ;;
    clean)
        clean
        ;;
    status)
        status
        ;;
    help|--help|-h)
        show_help
        ;;
    *)
        print_error "Unknown command: $1"
        echo ""
        show_help
        exit 1
        ;;
esac 