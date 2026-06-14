# CarryBridge MVP

> **CN8828 Cloud Computing Final Project**
> Peer-to-peer package delivery marketplace — Flask · SQLite · Docker · AWS EC2/S3

---

## What Is CarryBridge?

CarryBridge connects **travelers** who have spare luggage space with **senders** who need packages delivered. Instead of expensive couriers, senders pay travelers directly to carry their packages on existing trips.

| Role | What They Do |
|------|-------------|
| **Traveler** | Post upcoming trips, set price/kg, accept package bookings |
| **Sender**   | Post package requests, browse matching trips, initiate bookings |

One account can act as both roles simultaneously.

---

## Architecture

```
[Browser] ──HTTP──► [Flask App (Python)]
                         │
                    [SQLite DB]      ← local file / Docker volume / EC2 volume
                         │
                    [Bash Scripts]   ← init_db.sh, backup_db.sh, deploy_aws.sh

Deployment path:
  Local Dev → VMware Ubuntu VM → Docker Container → AWS EC2 + S3 Backup
```

---

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Web Framework | Flask 3.0 |
| Database | SQLite (via `sqlite3` stdlib) |
| Auth | Flask-Login + Werkzeug password hashing |
| Templates | Jinja2 HTML + Vanilla CSS + Vanilla JS |
| Container | Docker (single-stage Python 3.11-slim) |
| Cloud | AWS EC2 (app) + S3 (DB backups) |
| CI/Testing | pytest |

---

## Project Structure

```
carrybridge-mvp/
├── app/
│   ├── __init__.py          # Flask app factory, DB helpers, index route
│   ├── models.py            # User model (Flask-Login compatible)
│   ├── routes/
│   │   ├── auth.py          # Register, login, logout
│   │   ├── trips.py         # CRUD for traveler trips
│   │   ├── packages.py      # CRUD for sender packages
│   │   └── bookings.py      # Booking creation and state machine
│   ├── static/
│   │   ├── css/main.css     # Full design system
│   │   └── js/main.js       # Mobile nav, date constraints, delete confirm
│   └── templates/           # Jinja2 HTML templates
│       ├── base.html
│       ├── index.html
│       ├── auth/ login.html, register.html
│       ├── trips/ list.html, create.html, detail.html
│       ├── packages/ list.html, create.html, detail.html
│       └── bookings/ my_bookings.html, confirm.html
├── instance/                # SQLite DB lives here (gitignored)
├── scripts/
│   ├── init_db.sh           # Initialize database tables
│   ├── backup_db.sh         # Backup DB to S3
│   └── deploy_aws.sh        # Build → ECR → EC2 deploy
├── tests/
│   ├── conftest.py          # Shared fixtures
│   ├── test_auth.py
│   ├── test_trips.py
│   ├── test_packages.py
│   └── test_bookings.py
├── config.py
├── run.py
├── requirements.txt
├── Dockerfile
├── docker-compose.yml
└── README.md
```

---

## Local Setup

### Prerequisites
- Python 3.11+
- pip

### Steps

```bash
# 1. Clone and enter directory
cd carrybridge-mvp

# 2. Create virtual environment
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Initialize the database
bash scripts/init_db.sh
# Or via Flask CLI:
# flask --app run init-db

# 5. Run the development server
python run.py
```

Open **http://localhost:5000** in your browser.

---

## Docker Setup

```bash
# Build the image
docker build -t carrybridge-mvp .

# Run with docker-compose (recommended — persists DB via named volume)
docker-compose up -d

# View logs
docker-compose logs -f

# Stop
docker-compose down
```

App will be at **http://localhost:5000**.

---

## VMware Ubuntu VM Setup

```bash
# On the VM, install Python and pip if needed
sudo apt update && sudo apt install -y python3 python3-pip python3-venv

# Clone/copy project to VM, then follow Local Setup steps above
# To serve on the VM's network IP:
python run.py   # already binds 0.0.0.0:5000
```

---

## AWS EC2 Deployment

### Prerequisites
- AWS CLI configured (`aws configure`)
- EC2 instance (Ubuntu) with Docker installed and port 5000 open in Security Group
- An ECR repository created: `aws ecr create-repository --repository-name carrybridge-mvp`
- SSH key pair

### Deploy

```bash
# Set env vars
export EC2_HOST=<your-ec2-public-ip>
export EC2_KEY=~/.ssh/your-key.pem
export SECRET_KEY=your-production-secret
export AWS_REGION=us-east-1
export ECR_REPO=carrybridge-mvp

# Run deploy script
bash scripts/deploy_aws.sh
```

The script will:
1. Build the Docker image locally
2. Push to AWS ECR
3. SSH into EC2, pull the image, and run the container
4. Health-check the endpoint

---

## S3 Database Backup

```bash
# Set variables
export S3_BUCKET=your-bucket-name
export DB_PATH=instance/carrybridge.db

# Run backup
bash scripts/backup_db.sh
```

Backups are stored at `s3://<bucket>/backups/carrybridge_<timestamp>.db`.

---

## Running Tests

```bash
# Install test dependencies (already in requirements.txt)
pip install pytest

# Run all tests
pytest tests/ -v

# Run a specific test file
pytest tests/test_bookings.py -v
```

Expected output: **all tests pass** on a clean database.

---

## Demo Walkthrough (CN8828 Grading Scenario)

This scenario demonstrates the full booking lifecycle:

### Step 1 — Alice registers and posts a trip
1. Go to `/auth/register`, create account: **Alice / alice@example.com**
2. Click **Post a Trip**
3. Enter: `New York → London`, departure `2099-08-15`, arrival `2099-08-16`, 10kg, $8/kg
4. Submit → trip appears in **Browse Trips**

### Step 2 — Bob registers and posts a package
1. Log out, register: **Bob / bob@example.com**
2. Click **Send a Package**
3. Enter: `Birthday Book`, `New York → London`, 1.5kg, deadline `2099-09-01`, $20 offered
4. Submit → package appears in **Browse Packages**

### Step 3 — Bob books Alice's trip
1. Click on the package → scroll to **Matching Trips**
2. Alice's trip appears → click **Book This Trip**
3. Booking status: **PENDING** in Bob's **My Bookings**

### Step 4 — Alice accepts the booking
1. Log out, log in as Alice
2. Go to **My Bookings** → see Bob's request
3. Click **Accept** → status: **ACCEPTED**

### Step 5 — Alice marks delivery complete
1. After simulated delivery, Alice clicks **Mark Delivered**
2. Booking status → **COMPLETED**; package status → **Completed**

---

## Booking State Machine

```
        [Sender]              [Traveler]
           │                     │
    create_booking           (receives request)
           │                     │
           ▼                     ▼
        PENDING ──────────► ACCEPTED ──► COMPLETED
           │                     │
           │ (rejected)          │ (rejected)
           ▼                     ▼
        REJECTED             REJECTED
           │
    (cancelled by sender)
           ▼
        CANCELLED
```

---

## Database Schema

```sql
users    (id, name, email, password, created_at)
trips    (id, traveler_id→users, origin, destination, departure_date,
          arrival_date, max_weight_kg, price_per_kg, notes, created_at)
packages (id, sender_id→users, title, description, origin, destination,
          weight_kg, deadline_date, offered_price, status, created_at)
bookings (id, package_id→packages, trip_id→trips, status, message, created_at)
```

Foreign keys enforced via `PRAGMA foreign_keys = ON`.

---

## Cloud Computing Concepts Demonstrated

| Concept | Implementation |
|---------|---------------|
| **Virtualization** | VMware Ubuntu VM hosts the app |
| **Containerization** | Docker single-stage image, docker-compose orchestration |
| **Container Registry** | AWS ECR stores versioned images |
| **Cloud Compute** | AWS EC2 runs the production container |
| **Cloud Storage** | AWS S3 stores DB backups |
| **Infrastructure as Code** | Bash scripts automate all deploy steps |
| **Persistence** | Docker named volume / EC2 volume mount preserves SQLite |

---

*Built for CN8828 Cloud Computing · Flask + SQLite + Docker + AWS*
