#!/bin/bash
set -e

echo "=== x2projects Setup ==="

# Install system dependencies
if command -v apt-get &> /dev/null; then
    sudo apt-get update
    sudo apt-get install -y python3.11 python3.11-venv python3-pip nginx certbot python3-certbot-nginx
elif command -v yum &> /dev/null; then
    sudo yum install -y python3.11 python3.11-venv python3-pip nginx certbot python3-certbot-nginx
fi

# Create deploy user if not exists
if ! id "deploy" &>/dev/null; then
    sudo useradd -m -s /bin/bash deploy
fi

# Setup webhook
echo "Setting up webhook..."
sudo mkdir -p /opt/x2projects
sudo chown -R deploy:deploy /opt/x2projects
cd /opt/x2projects
sudo -u deploy git clone https://github.com/d33pstatetech-stack/x2projects.git .
cd webhook
sudo -u deploy python3.11 -m venv venv
sudo -u deploy ./venv/bin/pip install -r requirements.txt

# Setup nginx
sudo cp ../deploy/nginx.conf /etc/nginx/nginx.conf
sudo nginx -t && sudo systemctl reload nginx

# Setup SSL
sudo certbot --nginx -d your-webhook-domain.com --non-interactive --agree-tos -m your@email.com

# Setup systemd
sudo cp ../deploy/systemd/x2projects.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable --now x2projects

echo "Setup complete!"
echo "Webhook running at: https://your-webhook-domain.com"
echo "Health check: https://your-webhook-domain.com/health"
