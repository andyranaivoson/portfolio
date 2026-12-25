#!/usr/bin/env bash
# Mise à jour depuis GitHub sur le serveur : bash deploy/deploy.sh
set -euo pipefail
cd /srv/portfolio
git pull origin main
.venv/bin/pip install -r requirements-prod.txt
.venv/bin/python manage.py migrate --noinput
.venv/bin/python manage.py collectstatic --noinput
sudo systemctl restart portfolio
