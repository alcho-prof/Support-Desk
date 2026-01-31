# 📋 AI-Powered Intelligent Support Ticket System - Project To-Do List

**Project Name:** Smart Service Desk – AI-Powered Internal Support Portal  
**Last Updated:** January 31, 2026  
**Current Status:** Sprint 2 Completed ✅ | Sprint 3 Ready to Begin

---

## 📊 Project Progress Overview

| Sprint | Name | Status | Progress |
|--------|------|--------|----------|
| Sprint 1 | Planning & Documentation | ✅ COMPLETED | 100% |
| Sprint 2 | Backend Foundation | ✅ COMPLETED | 100% |
| Sprint 3 | AI Agent Implementation | 🔄 IN PROGRESS | 0% |
| Sprint 4 | Frontend Development | ⏳ NOT STARTED | 0% |
| Sprint 5 | Integration & Polish | ⏳ NOT STARTED | 0% |

---

## ✅ COMPLETED TASKS

### Sprint 1: Planning & Documentation (12 hours) ✅ COMPLETED

- [x] Product Understanding Document - Personas, problem statement, success metrics
- [x] System Architecture Document - Microservices design, AI agent specifications
- [x] Database Design & ERD - Complete schema, relationships, indexes
- [x] User Journeys & Wireframes - User flows mapped, wireframes created
- [x] Sprint Planning Documents - All 5 sprints planned

### Sprint 2: Backend Foundation (40-50 hours) ✅ COMPLETED

- [x] Project structure setup (FastAPI application)
- [x] Docker Compose configuration (MySQL, Redis, ChromaDB)
- [x] MySQL database schema implementation
- [x] SQLAlchemy models (User, Role, Agent, Ticket, Message, FAQ, Document)
- [x] Pydantic schemas for request/response validation
- [x] FastAPI application setup with CORS
- [x] User authentication (JWT with access/refresh tokens)
- [x] User service (registration, login, profile management)
- [x] Ticket CRUD operations
- [x] Message handling for ticket threads
- [x] ChromaDB integration for vector storage
- [x] Unit tests (auth, tickets)
- [x] Sprint 2 code documentation

---

## 🔄 IN PROGRESS / UPCOMING TASKS

### Sprint 3: AI Agent Implementation (Estimated 50-60 hours)

#### AI Agent 1: FAQ Search Agent
- [ ] Implement FAQ embedding generation using Sentence-Transformers
- [ ] Create FAQ search endpoint with semantic similarity
- [ ] Set similarity threshold (0.75 recommended)
- [ ] Implement FAQ caching strategy
- [ ] Add "Was this helpful?" feedback mechanism
- [ ] Target: >80% of searches return helpful results

#### AI Agent 2: RAG (Retrieval-Augmented Generation) Agent
- [ ] Document ingestion pipeline
  - [ ] PDF text extraction (using pypdf2)
  - [ ] DOCX text extraction (using python-docx)
  - [ ] Text cleaning (remove headers, footers, page numbers)
- [ ] Chunking strategy implementation
  - [ ] 500 tokens per chunk with 50 token overlap
  - [ ] Store chunks in ChromaDB with metadata
- [ ] Query pipeline
  - [ ] Embed user query
  - [ ] Vector search - retrieve top 5 chunks
  - [ ] Rerank using cross-encoder (optional)
  - [ ] Keep top 3 chunks
- [ ] LLM integration for answer generation
  - [ ] Set up Google Gemini 1.5 Flash (free tier) OR
  - [ ] Set up GPT-3.5-turbo as alternative
- [ ] Prompt template creation with source citations
- [ ] RAG search endpoint implementation
- [ ] Document ingest endpoint
- [ ] Document removal endpoint

#### AI Agent 3: Ticket Classification Agent
- [ ] Set up Groq API integration (Llama 3.1-8B)
- [ ] Keyword-based pre-classification (cost saving)
- [ ] Few-shot classification prompt implementation
- [ ] Classification endpoint (IT/HR/Facilities)
- [ ] Confidence scoring (threshold 0.70)
- [ ] Human review flagging for low confidence
- [ ] Target: >90% classification accuracy

#### AI Agent 4: Priority Scoring Agent
- [ ] Implement scoring algorithm
  - [ ] Keyword scoring (weight: 0.3)
  - [ ] Business impact scoring (weight: 0.4)
  - [ ] User role scoring (weight: 0.2)
  - [ ] Time sensitivity scoring (weight: 0.1)
- [ ] Priority thresholds (High: >0.75, Medium: 0.40-0.75, Low: <0.40)
- [ ] SLA assignment based on priority
- [ ] Priority scoring endpoint

#### AI Agent 5: Routing Agent
- [ ] Implement routing logic
  - [ ] Fetch agents by category
  - [ ] Filter by specialization
  - [ ] Filter by availability status
  - [ ] Calculate load score per agent
- [ ] Ticket assignment endpoint
- [ ] Round-robin for ties
- [ ] Target: <5% ticket reassignments

#### AI Agent 6: Response Generation Agent
- [ ] Set up Ollama (Llama 3.2-3B local) OR Gemini Flash
- [ ] Similar ticket search (vector search)
- [ ] Knowledge base search for context
- [ ] Response generation prompt template
- [ ] Draft response endpoint
- [ ] Track agent acceptance/modification rate
- [ ] Target: >70% of AI-suggested responses used

#### AI Agent 7: AI Orchestrator Service
- [ ] Create orchestration flow diagram
- [ ] Implement decision tree logic
- [ ] FAQ first, RAG fallback strategy
- [ ] Agent call coordination
- [ ] Error handling and fallback mechanisms
- [ ] User feedback message formatting

#### AI Agent 8: Analytics & Insights Agent (Optional for Sprint 3)
- [ ] Ticket volume analysis
- [ ] Category distribution tracking
- [ ] Common issues detection (clustering)
- [ ] Knowledge gap identification
- [ ] Proactive alerts system

#### Sprint 3 Testing
- [ ] Unit tests for each AI agent
- [ ] Integration tests for orchestrator
- [ ] Accuracy benchmarks
- [ ] Performance benchmarks (search < 5 sec)

---

### Sprint 4: Frontend Development (Estimated 40-50 hours)

#### Project Setup
- [ ] Initialize React app with TypeScript
- [ ] Set up TailwindCSS for styling
- [ ] Configure React Router for navigation
- [ ] Set up Zustand for state management
- [ ] Install React Query for data fetching
- [ ] Configure Socket.io-client for WebSocket

#### Authentication Flow
- [ ] Login page
- [ ] Registration page
- [ ] JWT token management
- [ ] Protected route wrapper
- [ ] Role-based redirection

#### Public Pages
- [ ] Homepage with FAQ list
- [ ] RAG-powered search bar
- [ ] Search results display
- [ ] "Contact Agent" call-to-action

#### Employee/Client Portal
- [ ] Dashboard layout
- [ ] Ticket creation form
  - [ ] Subject input (255 char limit)
  - [ ] Description rich text editor
  - [ ] File upload (PDF/TXT ≤ 10 MB)
- [ ] My Tickets list view
- [ ] Ticket detail view with chat
- [ ] Real-time WebSocket chat interface

#### Agent Dashboard
- [ ] Ticket queue view
- [ ] Filter by category/priority/status
- [ ] Ticket detail with AI summaries
- [ ] AI-suggested response display
- [ ] Reply message box
- [ ] Status update controls

#### Admin Panel
- [ ] User management (CRUD, activate/deactivate)
- [ ] Agent management (create, assign department)
- [ ] FAQ management (CRUD)
- [ ] Knowledge Base management
  - [ ] Document upload (PDF/TXT)
  - [ ] Category assignment
  - [ ] Document listing

#### UI/UX Polish
- [ ] Responsive design (mobile-first)
- [ ] Loading states and skeletons
- [ ] Error handling and toasts
- [ ] Dark mode support (nice-to-have)

---

### Sprint 5: Integration & Polish (Estimated 30-40 hours)

#### Full Integration
- [ ] Connect frontend to all backend APIs
- [ ] WebSocket integration for real-time updates
- [ ] File upload integration with S3/MinIO

#### Testing
- [ ] End-to-end testing (Cypress/Playwright)
- [ ] Cross-browser testing (Chrome, Firefox, Edge)
- [ ] Performance testing
- [ ] Security testing (OWASP basics)

#### Performance Optimization
- [ ] Page load optimization (< 3 sec target)
- [ ] Search optimization (< 5 sec target)
- [ ] API response caching
- [ ] Image/asset optimization

#### Security Hardening
- [ ] HTTPS configuration
- [ ] Rate limiting implementation
- [ ] Input validation review
- [ ] SQL injection prevention verification
- [ ] XSS prevention verification

#### DevOps & Deployment
- [ ] Production Docker Compose configuration
- [ ] Kubernetes manifests (optional)
- [ ] CI/CD pipeline (GitHub Actions)
- [ ] AWS/GCP/DigitalOcean deployment
- [ ] Nginx reverse proxy configuration
- [ ] SSL certificate setup

#### Documentation
- [ ] API documentation (Swagger/OpenAPI)
- [ ] User manual
- [ ] Admin guide
- [ ] Deployment guide
- [ ] Developer documentation

#### Final Polish
- [ ] Bug fixes
- [ ] UI/UX improvements
- [ ] 99% uptime monitoring setup (Prometheus + Grafana)
- [ ] Demo preparation

---

## 🎯 SUCCESS METRICS TO ACHIEVE

| Metric | Target |
|--------|--------|
| Ticket Deflection Rate | ≥ 40% resolved via self-service |
| Ticket Resolution Time | Reduced by ≥ 30% |
| Classification Accuracy | ≥ 85% correct |
| Agent Satisfaction | ≥ 80% find AI summaries useful |
| System Uptime | ≥ 99% |
| Page Load Time | < 3 seconds |
| Search Response Time | < 5 seconds |

---

## 🔧 TECHNOLOGY STACK REFERENCE

### Backend
- FastAPI (Python 3.12+)
- SQLAlchemy ORM
- MySQL/PostgreSQL
- ChromaDB (Vector DB)
- Redis (Caching)
- JWT Authentication

### AI/ML
- Sentence-Transformers (all-MiniLM-L6-v2) - Embeddings
- Groq (Llama 3.1-8B) - Classification
- Google Gemini 1.5 Flash - RAG Generation
- Ollama (Llama 3.2-3B) - Response Generation

### Frontend
- React 18+ with TypeScript
- TailwindCSS
- Socket.io-client
- React Query
- Zustand

### Infrastructure
- Docker & Docker Compose
- GitHub Actions (CI/CD)
- Nginx (Reverse Proxy)

---

## 📝 NOTES & DECISIONS

1. **Architecture**: Using microservices pattern for scalability
2. **AI Strategy**: FAQ first, RAG fallback for cost optimization
3. **Model Selection**: Using free/cheap models (< $50/month total)
4. **Database**: MySQL for relational data, ChromaDB for vectors
5. **Real-time**: WebSocket for chat and notifications

---

## 🚀 IMMEDIATE NEXT STEPS (Priority Order)

1. **Start Sprint 3** - AI Agent Implementation
2. Begin with FAQ Agent (simplest, immediate value)
3. Set up Sentence-Transformers for embeddings
4. Implement ChromaDB collection for FAQs
5. Create FAQ search endpoint
6. Test and validate accuracy

---

*This document will be updated as tasks are completed. Check off items as they are finished.*
