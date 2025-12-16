# Quick Start Guide for Windows 11

## Step-by-Step Setup (5 minutes)

### 1. Install Prerequisites

**Python:**
- Download from https://www.python.org/downloads/
- During install, check "Add Python to PATH"

**Docker Desktop:**
- Download from https://www.docker.com/products/docker-desktop/
- Install and start Docker Desktop

**AWS CLI:**
- Open PowerShell and run: `pip install awscli`

### 2. Setup Project

Open PowerShell in the project folder (`D:\realcloud`):

```powershell
# Create virtual environment
python -m venv venv

# Activate it
.\venv\Scripts\Activate.ps1

# If you get an error, run this first:
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser

# Install dependencies
pip install -r requirements.txt
```

### 3. Start LocalStack

```powershell
# Start LocalStack
docker-compose up -d

# Wait 30 seconds, then setup resources
.\setup_localstack.ps1
```

### 4. Test It Works

```powershell
# Run unit tests
pytest test_unit.py -v

# Or test directly
python test_lambda.py
```

## That's It! 🎉

Your service is now running. Check the README.md for API usage examples.


