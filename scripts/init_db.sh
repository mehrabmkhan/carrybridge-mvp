#!/usr/bin/env bash
# init_db.sh — Initialize the CarryBridge SQLite database
set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(dirname "$SCRIPT_DIR")"
DB_DIR="$PROJECT_DIR/instance"
DB_PATH="$DB_DIR/carrybridge.db"

mkdir -p "$DB_DIR"

echo "[init_db] Creating database at $DB_PATH ..."

python3 - <<EOF
import sys
sys.path.insert(0, '$PROJECT_DIR')
from app import create_app, init_db
app = create_app('production')
with app.app_context():
    init_db(app)
print("[init_db] Done.")
EOF
