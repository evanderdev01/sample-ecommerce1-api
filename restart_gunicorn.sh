#!/bin/bash

echo "Stopping all running gunicorn processes..."
pkill gunicorn

echo "Waiting for processes to terminate..."
sleep 3

echo "Starting gunicorn..."
nohup ./venv/bin/gunicorn --bind 0.0.0.0:8001 sample_ecommerce_api.wsgi:application > gunicorn.log 2>&1 &

echo "Gunicorn restarted successfully."