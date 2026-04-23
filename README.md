# 🧠 Swarm Mind - Hyperagent System

A multi-agent swarm intelligence system with Queen-Worker-Scout-Builder architecture. Built for BTech final year project demonstrating hyperagent orchestration.

## 🚀 Quick Start

git clone https://github.com/SanatSridhar/swarm-mind.git
cd swarm-mind
cp .env.example .env
sudo docker-compose up -d

## 📡 Access Points

- API: http://localhost:8002
- Docs: http://localhost:8002/docs
- Health: http://localhost:8002/health

## 📋 API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | /health | System health |
| POST | /swarm/initialize | Create Queen agent |
| GET | /swarm/status | Swarm statistics |
| GET | /agents | List all agents |
| POST | /agents/spawn | Spawn new agent |
| POST | /tasks | Create task |
| GET | /tasks | List tasks |

## 🛠️ Tech Stack

- Python 3.11 + FastAPI
- MySQL 8.0 + SQLAlchemy
- Docker + Docker Compose

## 👨‍💻 Author

Sanat Sridhar - BTech Final Year Project
