# Sprint 2 - Backend Foundation Documentation

## Overview

Sprint 2 focuses on building the complete backend foundation for the AI-Powered Support Ticket System. This documentation provides detailed explanations of all Python files created during this sprint.

## Files Created

### Core Configuration
1. `01_config.md` - Application configuration settings
2. `02_security.md` - JWT authentication and password hashing

### Database Layer
3. `03_db_base.md` - SQLAlchemy base model
4. `04_db_session.md` - Database session management

### Models (SQLAlchemy)
5. `05_model_user.md` - User, Role, and Agent models
6. `06_model_ticket.md` - Ticket, Message, and Event models
7. `07_model_knowledge_base.md` - FAQ and Document models

### Schemas (Pydantic)
8. `08_schema_user.md` - User request/response schemas
9. `09_schema_ticket.md` - Ticket request/response schemas
10. `10_schema_knowledge_base.md` - FAQ and Document schemas

### Services (Business Logic)
11. `11_service_user.md` - User and Agent service operations
12. `12_service_ticket.md` - Ticket and Message service operations

### API Endpoints
13. `13_api_auth.md` - Authentication endpoints
14. `14_api_users.md` - User management endpoints
15. `15_api_tickets.md` - Ticket management endpoints

### AI Services
16. `16_chromadb_service.md` - ChromaDB vector database service

### Main Application
17. `17_main.md` - FastAPI main application

### Tests
18. `18_tests.md` - Unit test files

## Technology Stack Used

- **FastAPI** - Modern async Python web framework
- **SQLAlchemy** - Python ORM for database operations
- **Pydantic** - Data validation using Python type hints
- **MySQL** - Primary relational database
- **ChromaDB** - Vector database for semantic search
- **Redis** - Caching and session management
- **JWT (JSON Web Tokens)** - Secure authentication
- **bcrypt** - Password hashing

## Architecture Pattern

The codebase follows a layered architecture:

```
API Layer (endpoints/) → Service Layer (services/) → Data Layer (models/)
     ↓                        ↓                           ↓
  Schemas               Business Logic              Database Models
```

This separation of concerns makes the code:
- Easier to test
- Easier to maintain
- More scalable
- More reusable
