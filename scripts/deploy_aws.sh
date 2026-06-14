#!/usr/bin/env bash
# deploy_aws.sh — Build Docker image and deploy to AWS EC2
# Prerequisites:
#   - Docker installed and running
#   - AWS CLI configured (aws configure)
#   - EC2 instance running Ubuntu with Docker installed
#   - Environment variables set (see below)
set -e

# ── Configuration ────────────────────────────────────────────────────────────
AWS_REGION="${AWS_REGION:-us-east-1}"
ECR_REPO="${ECR_REPO:-carrybridge-mvp}"          # ECR repo name (create first)
EC2_HOST="${EC2_HOST:-your-ec2-public-ip}"
EC2_USER="${EC2_USER:-ubuntu}"
EC2_KEY="${EC2_KEY:-~/.ssh/carrybridge.pem}"
SECRET_KEY="${SECRET_KEY:-change-this-in-production}"
APP_PORT=5000

# ── Derive full ECR URI ───────────────────────────────────────────────────────
AWS_ACCOUNT_ID=$(aws sts get-caller-identity --query Account --output text)
ECR_URI="${AWS_ACCOUNT_ID}.dkr.ecr.${AWS_REGION}.amazonaws.com/${ECR_REPO}"

echo "=== CarryBridge AWS Deploy ==="
echo "Account : $AWS_ACCOUNT_ID"
echo "Region  : $AWS_REGION"
echo "ECR     : $ECR_URI"
echo "EC2     : $EC2_USER@$EC2_HOST"
echo ""

# ── Step 1: Build Docker image ────────────────────────────────────────────────
echo "[1/4] Building Docker image..."
docker build -t "$ECR_REPO:latest" .

# ── Step 2: Push to ECR ───────────────────────────────────────────────────────
echo "[2/4] Authenticating with ECR and pushing image..."
aws ecr get-login-password --region "$AWS_REGION" | \
    docker login --username AWS --password-stdin "$ECR_URI"

docker tag "$ECR_REPO:latest" "$ECR_URI:latest"
docker push "$ECR_URI:latest"

# ── Step 3: SSH into EC2 and pull + run container ─────────────────────────────
echo "[3/4] Deploying to EC2..."
ssh -i "$EC2_KEY" -o StrictHostKeyChecking=no "$EC2_USER@$EC2_HOST" << REMOTE
    aws ecr get-login-password --region $AWS_REGION | \
        docker login --username AWS --password-stdin $ECR_URI

    docker pull $ECR_URI:latest

    docker stop carrybridge 2>/dev/null || true
    docker rm   carrybridge 2>/dev/null || true

    mkdir -p /home/$EC2_USER/carrybridge_data

    docker run -d \
        --name carrybridge \
        --restart unless-stopped \
        -p $APP_PORT:$APP_PORT \
        -v /home/$EC2_USER/carrybridge_data:/app/instance \
        -e FLASK_ENV=production \
        -e SECRET_KEY="$SECRET_KEY" \
        $ECR_URI:latest

    echo "Container started: \$(docker ps --filter name=carrybridge --format '{{.Status}}')"
REMOTE

# ── Step 4: Health check ──────────────────────────────────────────────────────
echo "[4/4] Health check..."
sleep 5
HTTP_CODE=$(curl -s -o /dev/null -w "%{http_code}" "http://$EC2_HOST:$APP_PORT/" || echo "000")
if [ "$HTTP_CODE" = "200" ] || [ "$HTTP_CODE" = "302" ]; then
    echo "✅ Deploy successful! App reachable at http://$EC2_HOST:$APP_PORT"
else
    echo "⚠️  Health check returned HTTP $HTTP_CODE — verify manually."
fi
