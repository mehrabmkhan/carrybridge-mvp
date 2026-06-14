# DEPLOYMENT.md — CarryBridge MVP Deployment Guide

> **CN8828 Cloud Computing — Deployment Reference**
> CarryBridge MVP | Flask + SQLite + Docker + AWS EC2/S3

---

## Architecture Overview

```
Local Windows Dev
      │
      ▼
VMware Ubuntu VM  ──────────────────────────────────────────────────┐
      │                                                              │
      ▼                                                              │
Docker Container (python:3.11-slim + gunicorn)                      │
      │                                                              │
      ▼                                                         S3 Backup
AWS ECR (image registry) ──► AWS EC2 (Ubuntu + Docker)  ◄──────────┘
                                      │
                               SQLite on EBS volume
                               /home/ubuntu/carrybridge_data/
```

**Deployment path (CN8828 progression):**
1. Local Windows dev → 2. VMware Ubuntu VM → 3. Docker → 4. AWS EC2

---

## Stage 1 — Local Windows Development

### Prerequisites
- Python 3.11 or 3.12 installed
- pip available

### Commands

```powershell
# 1. Clone project
git clone <repo-url> carrybridge-mvp
cd carrybridge-mvp

# 2. Create and activate virtual environment
python -m venv venv
venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Run the app (DB auto-initialises on first start)
python run.py
```

Open **http://localhost:5000**

**Stop:** `Ctrl+C`

---

## Stage 2 — VMware Ubuntu VM

### Prerequisites on the VM
```bash
sudo apt update && sudo apt install -y python3 python3-pip python3-venv git
```

### Deploy (from the VM)

```bash
# 1. Copy project to VM (from your Windows host)
# Option A — git clone (if repo is on GitHub/GitLab)
git clone <repo-url> ~/carrybridge-mvp
cd ~/carrybridge-mvp

# Option B — SCP from Windows host
# scp -r d:/Projects/carrybridge-mvp ubuntu@<vm-ip>:~/carrybridge-mvp

# 2. Create venv and install
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# 3. Initialize the database (optional — run.py does this automatically)
bash scripts/init_db.sh

# 4. Start the app
python run.py
# Binds to 0.0.0.0:5000 — accessible from host at http://<vm-ip>:5000
```

### Run as a background service (optional)
```bash
# Simple background run with log file
nohup python run.py > app.log 2>&1 &
echo "PID: $!"

# Stop it later:
kill $(lsof -t -i:5000)
```

### Find the VM's IP
```bash
ip addr show | grep "inet " | grep -v 127.0.0.1
# or:
hostname -I
```

---

## Stage 3 — Docker (local or on VM)

### Prerequisites
- Docker Engine installed
- Docker Compose v2 (`docker compose` not `docker-compose`)

### Ubuntu VM Docker Install
```bash
sudo apt update
sudo apt install -y docker.io docker-compose-v2
sudo usermod -aG docker $USER
newgrp docker   # reload group without logout
```

### Build and Run

```bash
# From project root (Windows or Ubuntu)

# Build the image
docker build -t carrybridge-mvp .

# Run with Docker Compose (recommended — persists DB in a named volume)
docker compose up -d

# View live logs
docker compose logs -f

# Stop (preserves volume data)
docker compose down

# Stop AND remove volume (wipes DB — use carefully)
docker compose down -v
```

App available at **http://localhost:5000**

### Useful Docker commands
```bash
# Check container status
docker compose ps

# Shell into running container
docker compose exec web sh

# Manually run DB init inside container (not normally needed)
docker compose exec web python -c "from app import create_app, init_db; app=create_app('production'); app.app_context().push(); init_db(app)"

# View the SQLite DB inside the container
docker compose exec web ls -lh /app/instance/
```

### Override SECRET_KEY for production
```bash
# Set a strong secret before starting
SECRET_KEY=$(python3 -c "import secrets; print(secrets.token_hex(32))")
echo "SECRET_KEY=$SECRET_KEY" > .env

# docker-compose automatically picks up .env
docker compose up -d
```

---

## Stage 4 — AWS EC2 Deployment

### Prerequisites

| Item | Notes |
|------|-------|
| AWS CLI | `pip install awscli` → `aws configure` |
| EC2 Instance | Ubuntu 22.04 LTS, t2.micro or larger |
| Security Group | Inbound: port 5000 (or 80) open |
| ECR Repository | Created before first deploy |
| SSH Key Pair | `.pem` file saved locally |

### One-time AWS setup

```bash
# 1. Create ECR repository (run once)
aws ecr create-repository --repository-name carrybridge-mvp --region us-east-1

# 2. Install Docker on EC2 (SSH in first)
ssh -i ~/.ssh/your-key.pem ubuntu@<ec2-ip>
sudo apt update && sudo apt install -y docker.io
sudo usermod -aG docker ubuntu
exit  # reconnect for group to take effect

# 3. Install AWS CLI on EC2 (so it can pull from ECR)
sudo apt install -y awscli
aws configure   # enter your credentials
```

### Deploy using the deploy script

```bash
# Set environment variables
export EC2_HOST=<your-ec2-public-ip>
export EC2_KEY=~/.ssh/your-key.pem
export SECRET_KEY=$(python3 -c "import secrets; print(secrets.token_hex(32))")
export AWS_REGION=us-east-1
export ECR_REPO=carrybridge-mvp

# Make executable and run
chmod +x scripts/deploy_aws.sh
bash scripts/deploy_aws.sh
```

The script performs:
1. `docker build` — builds the image locally
2. `aws ecr get-login-password` — authenticates with ECR
3. `docker push` — uploads image to ECR
4. SSH → EC2: pulls image, stops old container, starts new one
5. HTTP health check on port 5000

### Manual deploy (without the script)

```bash
# On your local machine — build and push
AWS_ACCOUNT_ID=$(aws sts get-caller-identity --query Account --output text)
ECR_URI="${AWS_ACCOUNT_ID}.dkr.ecr.us-east-1.amazonaws.com/carrybridge-mvp"

docker build -t carrybridge-mvp .
aws ecr get-login-password --region us-east-1 | \
    docker login --username AWS --password-stdin "$ECR_URI"
docker tag carrybridge-mvp:latest "$ECR_URI:latest"
docker push "$ECR_URI:latest"

# SSH into EC2 and run
ssh -i ~/.ssh/your-key.pem ubuntu@<ec2-ip>
aws ecr get-login-password --region us-east-1 | \
    docker login --username AWS --password-stdin "$ECR_URI"
docker pull "$ECR_URI:latest"
docker stop carrybridge 2>/dev/null || true
docker rm   carrybridge 2>/dev/null || true
mkdir -p ~/carrybridge_data
docker run -d \
    --name carrybridge \
    --restart unless-stopped \
    -p 5000:5000 \
    -v ~/carrybridge_data:/app/instance \
    -e FLASK_ENV=production \
    -e SECRET_KEY="$SECRET_KEY" \
    "$ECR_URI:latest"
```

App available at **http://\<ec2-ip\>:5000**

---

## Stage 5 — S3 Database Backup

### Prerequisites
- AWS CLI configured with S3 write permissions
- S3 bucket already created

### One-time bucket creation
```bash
aws s3 mb s3://carrybridge-backups-<yourname> --region us-east-1
```

### Run a backup

```bash
# Local or on EC2
export S3_BUCKET=carrybridge-backups-<yourname>
export DB_PATH=instance/carrybridge.db   # or /home/ubuntu/carrybridge_data/carrybridge.db on EC2

chmod +x scripts/backup_db.sh
bash scripts/backup_db.sh
```

### Verify backup
```bash
aws s3 ls s3://$S3_BUCKET/backups/
```

### Schedule daily backups on EC2 (cron)
```bash
# SSH into EC2, then:
crontab -e

# Add this line (runs backup daily at 3:00 AM UTC):
0 3 * * * S3_BUCKET=carrybridge-backups-<yourname> DB_PATH=/home/ubuntu/carrybridge_data/carrybridge.db bash /home/ubuntu/carrybridge-mvp/scripts/backup_db.sh >> /home/ubuntu/backup.log 2>&1
```

---

## Environment Variables Reference

| Variable | Default | Description |
|----------|---------|-------------|
| `FLASK_ENV` | `production` | `development` enables debug mode |
| `SECRET_KEY` | `dev-secret-key-change-in-prod` | Flask session signing key — **must change in production** |
| `DATABASE` | `instance/carrybridge.db` | Absolute path to SQLite file |
| `S3_BUCKET` | `your-s3-bucket-name` | S3 bucket name for backups |
| `DB_PATH` | auto-detected | Path to DB for `backup_db.sh` |
| `EC2_HOST` | (required) | EC2 public IP for `deploy_aws.sh` |
| `EC2_KEY` | `~/.ssh/carrybridge.pem` | SSH key for `deploy_aws.sh` |
| `AWS_REGION` | `us-east-1` | AWS region |
| `ECR_REPO` | `carrybridge-mvp` | ECR repository name |

---

## Troubleshooting

### Port 5000 already in use
```bash
# Linux/Mac
lsof -ti:5000 | xargs kill -9
# Windows PowerShell
Get-Process -Id (Get-NetTCPConnection -LocalPort 5000).OwningProcess | Stop-Process
```

### Docker volume permission error
```bash
docker compose down -v
docker compose up -d
```

### EC2 can't reach app
1. Check Security Group: inbound TCP port 5000 from `0.0.0.0/0`
2. Check container is running: `docker ps`
3. Check logs: `docker logs carrybridge`

### DB not initialized in Docker
```bash
# The app auto-inits on startup. If the DB is missing:
docker compose exec web python -c \
  "from app import create_app, init_db; app=create_app(); app.app_context().push(); init_db(app)"
```

### SQLite date deprecation warnings in tests
These are suppressed via `pytest.ini`. If you see them, ensure you are using the project's `pytest.ini` (run pytest from the project root).
