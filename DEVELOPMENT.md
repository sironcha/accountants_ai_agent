# Development Guide - Auto-Reload Setup

This guide explains how to set up and use the auto-reload development environment for the Accountants AI Agent.

## 🚀 Quick Start

### Prerequisites
- Docker Desktop installed and running
- PowerShell (Windows) or Bash (Linux/Mac)

### 1. Start Development Environment

**Windows (PowerShell):**
```powershell
.\dev.ps1 start
```

**Linux/Mac (Bash):**
```bash
./dev.sh start
```

### 2. Access Services
- **Frontend**: http://localhost:8501
- **Backend**: http://localhost:8000
- **PgAdmin**: http://localhost:5051

### 3. Make Changes
Simply edit your code files locally. The containers will automatically reload when you save changes!

## 🔧 Auto-Reload Features

### Backend Auto-Reload
- Uses `uvicorn --reload` for automatic restart on code changes
- Monitors the entire `/app` directory for changes
- Restarts the FastAPI server automatically

### Frontend Auto-Reload
- Uses `streamlit --server.runOnSave=true` for automatic restart
- Reloads the Streamlit app when you save changes
- Updates the UI immediately

### Volume Mounts
- Local code is mounted into containers for instant updates
- No need to rebuild containers for code changes
- Excludes cache directories to prevent conflicts

## 📁 File Structure

```
accountants_ai_agent/
├── docker-compose.yml          # Production setup
├── docker-compose.dev.yml      # Development setup with auto-reload
├── dev.ps1                     # Windows development script
├── dev.sh                      # Linux/Mac development script
├── backend/
│   ├── Dockerfile              # Production backend image
│   ├── Dockerfile.dev          # Development backend image
│   └── .dockerignore           # Exclude files from build
├── frontend/
│   ├── Dockerfile              # Production frontend image
│   ├── Dockerfile.dev          # Development frontend image
│   └── .dockerignore           # Exclude files from build
└── DEVELOPMENT.md              # This file
```

## 🛠️ Development Commands

### Windows (PowerShell)
```powershell
# Start development environment
.\dev.ps1 start

# Stop development environment
.\dev.ps1 stop

# Restart development environment
.\dev.ps1 restart

# View logs
.\dev.ps1 logs

# Rebuild containers
.\dev.ps1 rebuild

# Show status
.\dev.ps1 status

# Clean up everything
.\dev.ps1 clean

# Show help
.\dev.ps1 help
```

### Linux/Mac (Bash)
```bash
# Start development environment
./dev.sh start

# Stop development environment
./dev.sh stop

# Restart development environment
./dev.sh restart

# View logs
./dev.sh logs

# Rebuild containers
./dev.sh rebuild

# Show status
./dev.sh status

# Clean up everything
./dev.sh clean

# Show help
./dev.sh help
```

## 🔄 How Auto-Reload Works

### Backend (FastAPI + Uvicorn)
```dockerfile
# Dockerfile.dev
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000", "--reload", "--reload-dir", "/app"]
```

**Features:**
- `--reload`: Enables auto-reload
- `--reload-dir /app`: Monitors the entire app directory
- Automatically restarts when Python files change
- Preserves database connections and state

### Frontend (Streamlit)
```dockerfile
# Dockerfile.dev
CMD ["streamlit", "run", "app.py", "--server.port=8501", "--server.address=0.0.0.0", "--server.runOnSave=true", "--server.headless=true"]
```

**Features:**
- `--server.runOnSave=true`: Reloads on file save
- `--server.headless=true`: Runs without browser auto-open
- Automatically updates the UI
- Preserves session state

### Volume Mounts
```yaml
# docker-compose.dev.yml
volumes:
  - ./backend:/app                    # Mount backend code
  - /app/__pycache__                  # Exclude cache
  - /app/.pytest_cache                # Exclude test cache
  - /app/vector_index                 # Exclude RAG data
  - /app/uploads                      # Exclude uploads
```

## 🐛 Troubleshooting

### Container Not Reloading
1. Check if volume mounts are working:
   ```bash
   docker exec accountants_backend_dev ls -la /app
   ```

2. Verify file permissions:
   ```bash
   docker exec accountants_backend_dev ls -la /app/main.py
   ```

3. Check logs for errors:
   ```bash
   .\dev.ps1 logs
   ```

### Slow Reload Times
1. Exclude unnecessary files in `.dockerignore`
2. Use `.dockerignore` to reduce build context
3. Consider using `--reload-dir` to limit watched directories

### Port Conflicts
If ports are already in use:
1. Stop existing containers:
   ```bash
   .\dev.ps1 stop
   ```

2. Check what's using the ports:
   ```bash
   netstat -ano | findstr :8000
   netstat -ano | findstr :8501
   ```

3. Kill conflicting processes or change ports in `docker-compose.dev.yml`

### Database Issues
1. Reset database:
   ```bash
   .\dev.ps1 clean
   .\dev.ps1 start
   ```

2. Check database connection:
   ```bash
   docker exec accountants_pg_dev psql -U postgres -d accountants_ai
   ```

## 🔧 Configuration

### Environment Variables
Create a `.env` file based on `env_template.txt`:
```bash
cp env_template.txt .env
```

### Customizing Auto-Reload
You can modify the reload behavior by editing:

**Backend reload settings** (`backend/Dockerfile.dev`):
```dockerfile
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000", "--reload", "--reload-dir", "/app", "--reload-delay", "1"]
```

**Frontend reload settings** (`frontend/Dockerfile.dev`):
```dockerfile
CMD ["streamlit", "run", "app.py", "--server.port=8501", "--server.address=0.0.0.0", "--server.runOnSave=true", "--server.headless=true", "--server.fileWatcherType=poll"]
```

## 🚀 Production vs Development

### Development Environment
- Uses `docker-compose.dev.yml`
- Auto-reload enabled
- Volume mounts for live code updates
- Debug-friendly settings

### Production Environment
- Uses `docker-compose.yml`
- No auto-reload (performance)
- Optimized builds
- Production-ready settings

## 📝 Best Practices

1. **Use Development Scripts**: Always use `dev.ps1` or `dev.sh` for development
2. **Check Logs**: Use `.\dev.ps1 logs` to monitor for errors
3. **Clean Regularly**: Use `.\dev.ps1 clean` to reset environment
4. **Exclude Cache**: Keep `.dockerignore` updated to exclude cache files
5. **Monitor Resources**: Watch Docker resource usage during development

## 🆘 Getting Help

If you encounter issues:

1. Check the logs: `.\dev.ps1 logs`
2. Restart the environment: `.\dev.ps1 restart`
3. Rebuild containers: `.\dev.ps1 rebuild`
4. Clean and start fresh: `.\dev.ps1 clean && .\dev.ps1 start`

For more help, check the main README.md or create an issue in the repository. 