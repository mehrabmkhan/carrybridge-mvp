#!/usr/bin/env bash
# backup_db.sh — Backup SQLite DB to AWS S3
# Usage: ./scripts/backup_db.sh
# Requires: AWS CLI configured with credentials, S3_BUCKET env var
set -e

DB_PATH="${DB_PATH:-$(dirname "$(dirname "$0")")/instance/carrybridge.db}"
S3_BUCKET="${S3_BUCKET:-your-s3-bucket-name}"
TIMESTAMP=$(date +"%Y%m%d_%H%M%S")
S3_KEY="backups/carrybridge_${TIMESTAMP}.db"

if [ ! -f "$DB_PATH" ]; then
    echo "[backup_db] ERROR: Database not found at $DB_PATH"
    exit 1
fi

echo "[backup_db] Uploading $DB_PATH -> s3://$S3_BUCKET/$S3_KEY ..."
aws s3 cp "$DB_PATH" "s3://$S3_BUCKET/$S3_KEY"
echo "[backup_db] Backup complete: s3://$S3_BUCKET/$S3_KEY"

# Optional: purge backups older than 7 days
# aws s3 ls "s3://$S3_BUCKET/backups/" | awk '{print $4}' | head -n -7 | \
#   xargs -I{} aws s3 rm "s3://$S3_BUCKET/backups/{}"
