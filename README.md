# AI-Powered Intelligent Support Ticket System

A modern, full-stack support ticket system powered by AI agents for intelligent ticket classification, routing, and response generation.

## 🚀 Tech Stack

### Backend
- **FastAPI** - High-performance async Python web framework
- **MySQL** - Primary relational database
- **ChromaDB** - Vector database for semantic search
- **Redis** - Caching and session management
- **SQLAlchemy** - ORM for database operations
- **JWT** - Token-based authentication

### AI/ML
- **Sentence Transformers** - Text embeddings (all-MiniLM-L6-v2)
- **ChromaDB** - Vector similarity search
- **LangChain** (Sprint 3) - AI agent orchestration

### Infrastructure
- **Docker & Docker Compose** - Containerization
- **GitHub Actions** - CI/CD pipeline

## 📁 Project Structure

```
Support Ticket/
├── backend/
│   ├── app/
│   │   ├── api/v1/
│   │   │   └── endpoints/     # API route handlers
│   │   ├── core/              # Config, security
│   │   ├── db/                # Database session, base
│   │   ├── models/            # SQLAlchemy models
│   │   ├── schemas/           # Pydantic schemas
│   │   ├── services/          # Business logic
│   │   ├── ai/                # AI agent services
│   │   └── main.py            # FastAPI application
│   ├── tests/                 # Unit tests
│   ├── Dockerfile
│   └── requirements.txt
├── docker/
│   └── mysql/
│       └── init.sql           # Database initialization
├── frontend/                   # React frontend (Sprint 4)
├── docker-compose.yml
└── README.md
```

## 🛠️ Setup & Installation

### Prerequisites
- Docker Desktop
- Python 3.12+
- Node.js 18+ (for frontend in Sprint 4)

### Quick Start with Docker

1. **Clone and navigate to project:**
   ```bash
   cd "Support Ticket"
   ```

2. **Start all services:**
   ```bash
   docker-compose up -d
   ```

3. **Access the API:**
   - API: http://localhost:8080
   - Swagger Docs: http://localhost:8080/docs
   - ReDoc: http://localhost:8080/redoc

### Local Development (Without Docker)

1. **Create virtual environment:**
   ```bash
   cd backend
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Set up environment variables:**
   ```bash
   cp .env.example .env
   # Edit .env with your configuration
   ```

4. **Start MySQL and Redis (using Docker):**
   ```bash
   docker-compose up -d mysql redis chromadb
   ```

5. **Run the application:**
   ```bash
   uvicorn app.main:app --reload --port 8080
   ```

## 📚 API Documentation

Once the server is running, access:
- **Swagger UI**: http://localhost:8080/docs
- **ReDoc**: http://localhost:8080/redoc
- **OpenAPI JSON**: http://localhost:8080/openapi.json

### Key Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/v1/auth/register` | Register new user |
| POST | `/api/v1/auth/login` | Login and get JWT token |
| GET | `/api/v1/auth/me` | Get current user info |
| GET | `/api/v1/tickets` | List tickets |
| POST | `/api/v1/tickets` | Create new ticket |
| GET | `/api/v1/tickets/{id}` | Get ticket details |
| POST | `/api/v1/tickets/{id}/messages` | Add message to ticket |
| POST | `/api/v1/tickets/{id}/status` | Update ticket status |

## 🧪 Testing

Run tests with pytest:

```bash
cd backend
pytest tests/ -v
```

Run with coverage:

```bash
pytest tests/ -v --cov=app --cov-report=html
```

## 🗃️ Database Schema

### MySQL Tables
- `users` - All system users (employees, clients, agents, admins)
- `roles` - Role definitions with permissions
- `tickets` - Support tickets
- `messages` - Chat messages within tickets
- `agents` - Agent profiles and status
- `faqs` - FAQ Q&A pairs
- `documents` - Knowledge base documents
- `ticket_events` - Audit trail

### ChromaDB Collections
- `faq_embeddings` - FAQ vector embeddings
- `kb_chunks` - Knowledge base document chunks
- `ticket_embeddings` - Ticket similarity search

## 🔐 Authentication

The API uses JWT (JSON Web Tokens) for authentication:

1. Register or login to get access token
2. Include token in Authorization header:
   ```
   Authorization: Bearer <access_token>
   ```
3. Refresh expired tokens using refresh token

## 🎯 Sprint Progress

- [x] **Sprint 1**: Planning & Documentation
- [x] **Sprint 2**: Backend Foundation (Current)
  - [x] Project structure setup
  - [x] Docker Compose configuration
  - [x] MySQL database schema
  - [x] FastAPI application
  - [x] User authentication (JWT)
  - [x] Ticket CRUD operations
  - [x] Message handling
  - [x] ChromaDB integration
  - [x] Unit tests
- [ ] **Sprint 3**: AI Agent Implementation
- [ ] **Sprint 4**: Frontend Development
- [ ] **Sprint 5**: Integration & Polish

## 📝 License

This project is for educational purposes.

## 👤 Author

Built as a learning project to master full-stack AI-powered application development.
