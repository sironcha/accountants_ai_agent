# 🚀 Auto-Reload Docker Setup - Complete Guide

Your Accountants AI Agent now has a complete auto-reload development environment! Here's everything you need to know.

## 📋 What's Been Set Up

### ✅ Files Created/Modified
- `docker-compose.dev.yml` - Development environment with auto-reload
- `backend/Dockerfile.dev` - Backend with uvicorn auto-reload
- `frontend/Dockerfile.dev` - Frontend with streamlit auto-reload
- `dev.ps1` - PowerShell development script (Windows)
- `dev.bat` - Batch file development script (Windows)
- `dev.sh` - Bash development script (Linux/Mac)
- `backend/.dockerignore` - Optimize backend builds
- `frontend/.dockerignore` - Optimize frontend builds
- `DEVELOPMENT.md` - Comprehensive development guide
- `AUTO_RELOAD_SETUP.md` - This summary

## 🎯 How Auto-Reload Works

### Backend (FastAPI)
```dockerfile
# Uses uvicorn with --reload flag
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000", "--reload", "--reload-dir", "/app"]
```
- **Auto-restarts** when Python files change
- **Monitors** entire `/app` directory
- **Preserves** database connections

### Frontend (Streamlit)
```dockerfile
# Uses streamlit with --server.runOnSave=true
CMD ["streamlit", "run", "app.py", "--server.port=8501", "--server.address=0.0.0.0", "--server.runOnSave=true", "--server.headless=true"]
```
- **Auto-reloads** when files are saved
- **Updates UI** immediately
- **Preserves** session state

### Volume Mounts
```yaml
volumes:
  - ./backend:/app                    # Live code updates
  - /app/__pycache__                  # Exclude cache
  - /app/.pytest_cache                # Exclude test cache
  - /app/vector_index                 # Exclude RAG data
  - /app/uploads                      # Exclude uploads
```

## 🚀 Quick Start Commands

### Windows Users
```powershell
# PowerShell (Recommended)
.\dev.ps1 start

# OR Batch file
dev.bat start
```

### Linux/Mac Users
```bash
./dev.sh start
```

### All Platforms
```bash
# Stop environment
dev.ps1 stop    # or dev.bat stop or ./dev.sh stop

# View logs
dev.ps1 logs    # or dev.bat logs or ./dev.sh logs

# Restart
dev.ps1 restart # or dev.bat restart or ./dev.sh restart

# Rebuild containers
dev.ps1 rebuild # or dev.bat rebuild or ./dev.sh rebuild

# Clean everything
dev.ps1 clean   # or dev.bat clean or ./dev.sh clean
```

## 🔧 Development Workflow

### 1. Start Development Environment
```bash
.\dev.ps1 start
```

### 2. Access Services
- **Frontend**: http://localhost:8501
- **Backend**: http://localhost:8000
- **PgAdmin**: http://localhost:5051

### 3. Make Code Changes
Simply edit your files locally:
- `frontend/app.py` - Frontend changes
- `backend/routes/ai.py` - Backend API changes
- `backend/services/cache_service.py` - Cache service changes

### 4. Watch Auto-Reload
- **Backend**: Automatically restarts when you save Python files
- **Frontend**: Automatically reloads when you save any files
- **No rebuilds needed** for code changes!

## 🎯 Key Benefits

### ✅ Instant Development
- **No container rebuilds** for code changes
- **Live code updates** via volume mounts
- **Automatic restarts** on file saves

### ✅ Optimized Performance
- **Excluded cache files** from builds
- **Minimal build context** with .dockerignore
- **Fast reload times** with targeted monitoring

### ✅ Easy Management
- **Simple commands** for all operations
- **Cross-platform scripts** (PowerShell, Batch, Bash)
- **Comprehensive logging** and error handling

### ✅ Production Ready
- **Separate production** and development setups
- **Optimized production** builds without auto-reload
- **Environment-specific** configurations

## 🔍 Monitoring & Debugging

### View Logs
```bash
.\dev.ps1 logs
```

### Check Status
```bash
.\dev.ps1 status
```

### Rebuild if Needed
```bash
.\dev.ps1 rebuild
```

### Clean Environment
```bash
.\dev.ps1 clean
```

## 🐛 Troubleshooting

### Container Not Reloading
1. Check volume mounts: `docker exec accountants_backend_dev ls -la /app`
2. Verify file permissions: `docker exec accountants_backend_dev ls -la /app/main.py`
3. Check logs: `.\dev.ps1 logs`

### Port Conflicts
1. Stop environment: `.\dev.ps1 stop`
2. Check ports: `netstat -ano | findstr :8000`
3. Kill conflicting processes or change ports in `docker-compose.dev.yml`

### Slow Performance
1. Update `.dockerignore` files
2. Exclude unnecessary directories
3. Use `--reload-dir` to limit watched directories

## 📁 File Structure Summary

```
accountants_ai_agent/
├── docker-compose.yml          # Production setup
├── docker-compose.dev.yml      # Development setup (NEW)
├── dev.ps1                     # PowerShell script (NEW)
├── dev.bat                     # Batch script (NEW)
├── dev.sh                      # Bash script (NEW)
├── backend/
│   ├── Dockerfile              # Production backend
│   ├── Dockerfile.dev          # Development backend (NEW)
│   └── .dockerignore           # Build optimization (NEW)
├── frontend/
│   ├── Dockerfile              # Production frontend
│   ├── Dockerfile.dev          # Development frontend (NEW)
│   └── .dockerignore           # Build optimization (NEW)
├── DEVELOPMENT.md              # Development guide (NEW)
└── AUTO_RELOAD_SETUP.md        # This file (NEW)
```

## 🎉 Ready to Use!

Your development environment is now set up with full auto-reload capabilities. Simply:

1. **Start**: `.\dev.ps1 start`
2. **Code**: Edit files locally
3. **Watch**: Containers auto-reload on save
4. **Deploy**: Use `docker-compose.yml` for production

The auto-reload system will make your development workflow much faster and more efficient! 🚀 