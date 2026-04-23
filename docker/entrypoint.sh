#!/bin/bash
set -e

echo "🧠 Swarm Mind - Starting up..."
echo "⏳ Waiting 20 seconds for MySQL to be fully ready..."
sleep 20
echo "✅ Proceeding with startup..."

echo "🚀 Starting FastAPI application..."
exec uvicorn main:app --host 0.0.0.0 --port 8000 --reload
