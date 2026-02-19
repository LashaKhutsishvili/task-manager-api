# 📝 Task Manager API

A modern RESTful API built with FastAPI for managing tasks with JWT-based authentication and user isolation.

[![Python](https://img.shields.io/badge/Python-3.11-blue.svg)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.128-green.svg)](https://fastapi.tiangolo.com/)

## ✨ Features

- 🔐 **Secure Authentication**: JWT-based authentication with bcrypt password hashing
- 👤 **User Management**: User registration and login system
- 📝 **CRUD Operations**: Full Create, Read, Update, Delete for tasks
- 🔒 **Protected Endpoints**: Token-based authorization
- 🎯 **User Isolation**: Each user can only access their own tasks
- 📚 **Auto-generated Documentation**: Interactive Swagger UI

## 🛠️ Tech Stack

- **FastAPI** - Modern web framework
- **SQLAlchemy** - ORM
- **SQLite** - Database
- **JWT** - Authentication tokens
- **bcrypt** - Password hashing

## 🚀 Quick Start

### Installation
```bash
# Clone repository
git clone https://github.com/LashaKhutsishvili/task-manager-api.git
cd task-manager-api

# Create virtual environment
python -m venv venv
venv\Scripts\activate  # Windows
# source venv/bin/activate  # Mac/Linux

# Install dependencies
pip install -r requirements.txt

# Run application
uvicorn main:app --reload
```

### Access API
- Documentation: http://127.0.0.1:8000/docs
- Health Check: http://127.0.0.1:8000/health

## 🌐 Live Demo

👉 **[View Live API Documentation](https://your-app-name.up.railway.app/docs)** _(Coming soon after Railway deployment)_

## 📡 API Endpoints

### Authentication

| Method | Endpoint | Description | Auth Required |
|--------|----------|-------------|---------------|
| POST | `/auth/register` | Register new user | ❌ |
| POST | `/auth/login` | Login and get JWT token | ❌ |
| GET | `/auth/users/me` | Get current user info | ✅ |

### Tasks (Protected)

| Method | Endpoint | Description | Auth Required |
|--------|----------|-------------|---------------|
| POST | `/tasks/` | Create new task | ✅ |
| GET | `/tasks/` | Get all user tasks | ✅ |
| GET | `/tasks/{id}` | Get specific task | ✅ |
| PUT | `/tasks/{id}` | Update task | ✅ (Owner only) |
| DELETE | `/tasks/{id}` | Delete task | ✅ (Owner only) |

## 💻 Usage Examples

### Register User
```bash
curl -X POST "http://localhost:8000/auth/register" \
  -H "Content-Type: application/json" \
  -d '{
    "username": "johndoe",
    "email": "john@example.com",
    "password": "securepass123"
  }'
```

### Login
```bash
curl -X POST "http://localhost:8000/auth/login" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=johndoe&password=securepass123"
```

### Create Task
```bash
curl -X POST "http://localhost:8000/tasks/" \
  -H "Authorization: Bearer YOUR_JWT_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Complete project",
    "description": "Finish documentation",
    "priority": "high"
  }'
```

## 📁 Project Structure
```
task-manager-api/
├── main.py              # Application entry
├── auth.py              # Authentication utilities
├── database.py          # Database config
├── models.py            # SQLAlchemy models
├── schemas.py           # Pydantic schemas
├── routers/
│   ├── auth.py         # Auth endpoints
│   └── tasks.py        # Task endpoints
└── requirements.txt     # Dependencies
```

## 🚢 Deployment

Deploy to Railway:
```bash 
railway up
```

## 👨‍💻 Author

**Lasha Khutsishvili**
- GitHub: [@LashaKhutsishvili](https://github.com/LashaKhutsishvili)
- Email: lashak84@gmail.com

## 🙏 Acknowledgments

- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [SQLAlchemy Documentation](https://docs.sqlalchemy.org/)
- [JWT.io](https://jwt.io/)

---

⭐ If you found this helpful, please give it a star!

Made with ❤️ and FastAPI