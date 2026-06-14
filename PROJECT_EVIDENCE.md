# PROJECT_EVIDENCE.md — CarryBridge MVP
## CN8828 Cloud Computing — Screenshot & Evidence Checklist

> This document lists every screenshot and evidence item needed for the CN8828 final report.
> Check off each item as you capture it.

---

## Section 1 — Application Screenshots (Functionality)

### 1.1 Homepage & Navigation
- [ ] **Screenshot 1:** Homepage hero section — headline "Send Packages Through Travellers Already Flying"
- [ ] **Screenshot 2:** Homepage "How It Works" 4-step section
- [ ] **Screenshot 3:** Homepage "Why CarryBridge?" section + academic cloud note at bottom
- [ ] **Screenshot 4:** Navigation bar (logged out view) — Traveller Routes / Sender Requests
- [ ] **Screenshot 5:** Navigation bar (logged in view) — with My Matches / My Routes / My Packages

### 1.2 Authentication
- [ ] **Screenshot 6:** Register page (`/auth/register`) — empty form
- [ ] **Screenshot 7:** Register page — filled in with test user (Alice)
- [ ] **Screenshot 8:** Login page (`/auth/login`)
- [ ] **Screenshot 9:** Successful login flash message

### 1.3 Traveller Route Flow
- [ ] **Screenshot 10:** Post a Trip form (`/trips/create`) — empty
- [ ] **Screenshot 11:** Post a Trip form — filled in (New York → London, 2099-08-15, 10kg, $8/kg)
- [ ] **Screenshot 12:** Trip posted success flash message
- [ ] **Screenshot 13:** Browse Traveller Routes list (`/trips/`) — Alice's trip visible with "unused space" badge
- [ ] **Screenshot 14:** Trip detail page (`/trips/1`) — shows all fields including Traveller's Notes

### 1.4 Sender Package Flow
- [ ] **Screenshot 15:** Post a Package form (`/packages/create`) — empty
- [ ] **Screenshot 16:** Post a Package form — filled in (Birthday Book, New York → London, 1.5kg, $20)
- [ ] **Screenshot 17:** Package posted success flash message
- [ ] **Screenshot 18:** Browse Sender Requests list (`/packages/`) — Bob's package visible

### 1.5 Matching & Booking (Demo Escrow)
- [ ] **Screenshot 19:** Package detail page (`/packages/1`) — "Matching Traveller Routes" section visible
- [ ] **Screenshot 20:** Package detail page — Alice's trip appearing as a match
- [ ] **Screenshot 21:** Message field + "Request This Route Match" button
- [ ] **Screenshot 22:** Booking created — redirect to My Matches with PENDING status badge (yellow)
- [ ] **Screenshot 23:** My Matches & Demo Escrow Status page — demo escrow info banner visible
- [ ] **Screenshot 24:** Sender view — "Sender Requests" section with PENDING badge
- [ ] **Screenshot 25:** Match detail page (`/bookings/1`) — "Match #1" with Escrow Status field

### 1.6 Traveller Accepts → Delivery Complete
- [ ] **Screenshot 26:** Traveller's "Traveller Routes" section — Accept + Reject buttons for pending booking
- [ ] **Screenshot 27:** After Accept — status badge turns GREEN (ACCEPTED)
- [ ] **Screenshot 28:** "Confirm Delivered" button visible for accepted booking
- [ ] **Screenshot 29:** After delivery confirmation — status badge turns TEAL (COMPLETED)

---

## Section 2 — Local Development Evidence

- [ ] **Screenshot 30:** Windows PowerShell — `python run.py` starting, showing `Running on http://0.0.0.0:5000`
- [ ] **Screenshot 31:** Browser at `http://localhost:5000` — homepage loaded
- [ ] **Screenshot 32:** `pip install -r requirements.txt` completing successfully
- [ ] **Screenshot 33:** `python -m pytest tests/ -v` — **37 passed** output

---

## Section 3 — VMware Ubuntu VM Evidence

- [ ] **Screenshot 34:** VMware Workstation/Player window showing Ubuntu VM running
- [ ] **Screenshot 35:** Ubuntu terminal — `uname -a` (shows kernel/OS) + `python3 --version`
- [ ] **Screenshot 36:** Ubuntu terminal — `python run.py` starting (or `source venv/bin/activate` + `python run.py`)
- [ ] **Screenshot 37:** Browser on Windows host accessing `http://<vm-ip>:5000` — app loads from VM
- [ ] **Screenshot 38:** Ubuntu terminal — `bash scripts/init_db.sh` completing
- [ ] **Screenshot 39:** Ubuntu terminal — `ls -lh instance/carrybridge.db` showing DB file exists

---

## Section 4 — Docker Evidence

- [ ] **Screenshot 40:** Terminal — `docker build -t carrybridge-mvp .` — build output (all steps)
- [ ] **Screenshot 41:** Terminal — `docker compose up -d` — container starting
- [ ] **Screenshot 42:** Terminal — `docker compose ps` — container status `Up`
- [ ] **Screenshot 43:** Terminal — `docker compose logs` — gunicorn startup message `Listening at: http://0.0.0.0:5000`
- [ ] **Screenshot 44:** Browser at `http://localhost:5000` — app served from container
- [ ] **Screenshot 45:** Terminal — `docker compose exec web ls -lh /app/instance/` — shows DB file inside container volume
- [ ] **Screenshot 46:** `Dockerfile` open in editor — showing `FROM python:3.11-slim` and `CMD ["gunicorn", ...]`
- [ ] **Screenshot 47:** `docker-compose.yml` open in editor — showing volume mount `db_data:/app/instance`

---

## Section 5 — AWS EC2 Evidence

- [ ] **Screenshot 48:** AWS Console — EC2 Instances page — instance in `running` state
- [ ] **Screenshot 49:** AWS Console — EC2 Security Group inbound rules — port 5000 open
- [ ] **Screenshot 50:** AWS Console — ECR repository — `carrybridge-mvp` repo with a pushed image
- [ ] **Screenshot 51:** AWS Console — ECR image details — image tag `latest`, push timestamp
- [ ] **Screenshot 52:** Local terminal — `bash scripts/deploy_aws.sh` output — steps 1/4 through 4/4
- [ ] **Screenshot 53:** EC2 terminal (SSH) — `docker ps` — `carrybridge` container running
- [ ] **Screenshot 54:** Browser at `http://<ec2-public-ip>:5000` — CarryBridge homepage loaded from EC2
- [ ] **Screenshot 55:** EC2 terminal — `docker logs carrybridge` — gunicorn serving requests

---

## Section 6 — S3 Backup Evidence

- [ ] **Screenshot 56:** AWS Console — S3 bucket contents — `backups/` folder visible
- [ ] **Screenshot 57:** AWS Console — S3 backup file — `carrybridge_<timestamp>.db` with size > 0 bytes
- [ ] **Screenshot 58:** Terminal — `bash scripts/backup_db.sh` — completion message with S3 path
- [ ] **Screenshot 59:** AWS Console — S3 object properties — storage class `STANDARD`, last modified timestamp

---

## Section 7 — Code & Architecture Evidence

- [ ] **Screenshot 60:** Project directory structure in VS Code / file explorer
- [ ] **Screenshot 61:** `app/__init__.py` open — showing `create_app()` factory and `init_db()` function
- [ ] **Screenshot 62:** `app/routes/bookings.py` open — showing `VALID_TRANSITIONS` state machine dict
- [ ] **Screenshot 63:** `config.py` open — showing `DevelopmentConfig`, `ProductionConfig`, `TestingConfig`
- [ ] **Screenshot 64:** `tests/` directory — all 5 test files visible
- [ ] **Screenshot 65:** `pytest` output — `37 passed` (no failures, minimal warnings)

---

## Section 8 — Cloud Concepts Mapping (for Report Text)

Use these mappings when writing the report:

| CN8828 Concept | CarryBridge Implementation | Evidence |
|---------------|---------------------------|----------|
| **Virtualization** | VMware Ubuntu VM runs the Flask app | Screenshots 34–39 |
| **Containerization** | Docker single-stage image (`python:3.11-slim`) | Screenshots 40–47 |
| **Container Registry** | AWS ECR stores versioned image tags | Screenshots 50–51 |
| **Cloud Compute (IaaS)** | AWS EC2 t2.micro runs production container | Screenshots 48–55 |
| **Cloud Storage (Object)** | AWS S3 stores timestamped DB backups | Screenshots 56–59 |
| **Infrastructure as Code** | Bash scripts automate build/push/deploy | `scripts/deploy_aws.sh` |
| **Persistence** | Docker named volume + EC2 EBS volume mount | Screenshot 45, 47 |
| **Migration** | Same Docker image runs on VM and EC2 | Stages 2–4 |
| **Scalability (conceptual)** | Stateless app layer; SQLite → can swap to RDS | Report discussion |
| **Security** | `SECRET_KEY` env var, PRAGMA foreign_keys | `config.py` |

---

## Capture Tips

- Use **Windows Snipping Tool** (`Win+Shift+S`) or **ShareX** for screenshots
- Include the **URL bar** in all browser screenshots to prove the correct endpoint
- Include **timestamps** where possible (VM terminal, AWS console)
- For EC2 screenshots, show both the **AWS console** and the **browser accessing the public IP**
- Keep all screenshots in a folder: `evidence/` (gitignored — add `evidence/` to `.gitignore`)
