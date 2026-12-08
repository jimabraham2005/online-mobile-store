#!/usr/bin/env bash
set -euo pipefail

PROJECT_DIR="${PROJECT_DIR:-/home/ubuntu/online_mobile_store}"
BACKEND_DIR="$PROJECT_DIR/backend"
FRONTEND_DIR="$PROJECT_DIR/frontend"
APP_USER="${APP_USER:-ubuntu}"

echo "=== 1. Installing system packages ==="
sudo apt-get update -y
sudo apt-get install -y python3 python3-venv python3-pip nginx git

echo "=== 2. Setting up Python virtual environment ==="
if [ ! -d "$PROJECT_DIR/venv" ]; then
    python3 -m venv "$PROJECT_DIR/venv"
fi
"$PROJECT_DIR/venv/bin/pip" install --upgrade pip
"$PROJECT_DIR/venv/bin/pip" install -r "$PROJECT_DIR/requirements.txt"

echo "=== 3. Preparing .env configuration ==="
if [ ! -f "$PROJECT_DIR/.env" ]; then
    cp "$PROJECT_DIR/.env.example" "$PROJECT_DIR/.env"
    SECRET_KEY=$("$PROJECT_DIR/venv/bin/python" -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())")
    sed -i "s|replace-with-a-long-random-secret-key|$SECRET_KEY|" "$PROJECT_DIR/.env"
    IMDS_TOKEN=$(curl -sf --max-time 2 -X PUT "http://169.254.169.254/latest/api/token" -H "X-aws-ec2-metadata-token-ttl-seconds: 60" || true)
    if [ -n "$IMDS_TOKEN" ]; then
        PUBLIC_IP=$(curl -sf --max-time 2 -H "X-aws-ec2-metadata-token: $IMDS_TOKEN" http://169.254.169.254/latest/meta-data/public-ipv4 || true)
    else
        PUBLIC_IP=$(curl -sf --max-time 2 http://169.254.169.254/latest/meta-data/public-ipv4 || true)
    fi
    if [ -n "$PUBLIC_IP" ]; then
        sed -i "s|YOUR_EC2_PUBLIC_IP|$PUBLIC_IP|g" "$PROJECT_DIR/.env"
        echo "Detected EC2 Public IP: $PUBLIC_IP"
    else
        echo "WARNING: Could not auto-detect EC2 Public IP. Edit $PROJECT_DIR/.env manually."
    fi
fi

echo "=== 4. Running migrations and collecting static files ==="
cd "$BACKEND_DIR"
"$PROJECT_DIR/venv/bin/python" manage.py migrate --noinput
"$PROJECT_DIR/venv/bin/python" manage.py collectstatic --noinput

# Ensure Nginx (www-data) can traverse directories and read static/media files,
# while Gunicorn (ubuntu/www-data) can read/write SQLite and uploaded media.
sudo chown -R "$APP_USER:www-data" "$PROJECT_DIR"
sudo chmod 750 "/home/$APP_USER" || true
sudo chmod 775 "$BACKEND_DIR"
if [ -f "$BACKEND_DIR/db.sqlite3" ]; then
    sudo chmod 664 "$BACKEND_DIR/db.sqlite3"
fi
sudo chmod -R 755 "$BACKEND_DIR/staticfiles"
sudo chmod -R 775 "$FRONTEND_DIR/media"

echo "=== 5. Configuring Gunicorn systemd service ==="
sudo cp "$PROJECT_DIR/deploy/ec2/gunicorn.service" /etc/systemd/system/online_mobile_store.service
sudo systemctl daemon-reload
sudo systemctl enable online_mobile_store
sudo systemctl restart online_mobile_store

echo "=== 6. Configuring Nginx ==="
sudo cp "$PROJECT_DIR/deploy/ec2/nginx.conf" /etc/nginx/sites-available/online_mobile_store
sudo ln -sf /etc/nginx/sites-available/online_mobile_store /etc/nginx/sites-enabled/online_mobile_store
sudo rm -f /etc/nginx/sites-enabled/default
sudo nginx -t
sudo systemctl enable nginx
sudo systemctl restart nginx

echo "=== Deployment complete! ==="
sudo systemctl status online_mobile_store --no-pager -l || true
