#!/usr/bin/env bash
# Roda na Render a cada deploy. Sai no primeiro erro.
set -o errexit

pip install --upgrade pip
pip install -r requirements.txt

python manage.py collectstatic --no-input
python manage.py migrate --no-input
python manage.py carregar_categorias
