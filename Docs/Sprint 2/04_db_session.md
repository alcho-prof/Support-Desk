# Database Session Module (session.py)

## File: `backend/app/db/session.py`

## Purpose
This module manages database connections and sessions using SQLAlchemy. It creates the database engine, session factory, and provides a dependency for getting database sessions in FastAPI endpoints.

---

## Complete Code

```python
"""
Database session and connection management
"""

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.pool import QueuePool
from typing import Generator

from app.core.config import settings

# Create SQLAlchemy engine with connection pooling
engine = create_engine(
    settings.DATABASE_URL,
    poolclass=QueuePool,
    pool_size=10,
    max_overflow=20,
    pool_pre_ping=True,  # Enable connection health checks
    echo=settings.DEBUG,  # Log SQL queries in debug mode
)

# Create session factory
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)


def get_db() -> Generator[Session, None, None]:
    """
    Dependency to get database session.
    Yields a session and closes it after the request.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db() -> None:
    """Initialize database tables"""
    from app.db.base import Base
    Base.metadata.create_all(bind=engine)
```

---

## Line-by-Line Explanation

### Imports Section

```python
from sqlalchemy import create_engine
```
- **Purpose**: Import function to create database engine
- **What is an Engine**: Core interface to the database
- **Responsibilities**:
  - Manage database connections
  - Execute SQL statements
  - Handle connection pooling

```python
from sqlalchemy.orm import sessionmaker, Session
```
- **sessionmaker**: Factory for creating database sessions
- **Session**: Type hint for session objects
- **What is a Session**: Unit of work for database operations
  - Tracks changes to objects
  - Commits/rollbacks transactions
  - Queries the database

```python
from sqlalchemy.pool import QueuePool
```
- **Purpose**: Import connection pool implementation
- **QueuePool**: Thread-safe pool of database connections
- **Why pooling**: Reuse connections instead of creating new ones (faster)

```python
from typing import Generator
```
- **Purpose**: Type hint for generator functions
- **Usage**: `get_db` is a generator that yields values
- **Generator pattern**: Allows cleanup code after yielding

```python
from app.core.config import settings
```
- **Purpose**: Import application settings
- **Usage**: Get DATABASE_URL and DEBUG settings

---

### Engine Creation

```python
engine = create_engine(
    settings.DATABASE_URL,
    poolclass=QueuePool,
    pool_size=10,
    max_overflow=20,
    pool_pre_ping=True,
    echo=settings.DEBUG,
)
```

#### Parameter Breakdown:

```python
    settings.DATABASE_URL,
```
- **What**: Connection string from settings
- **Example**: `mysql+pymysql://user:pass@host:3306/db`
- **Components**:
  - `mysql+pymysql`: Dialect + driver
  - `user:pass`: Credentials
  - `host:3306`: Server address
  - `db`: Database name

```python
    poolclass=QueuePool,
```
- **What**: Type of connection pool to use
- **QueuePool**: First-in-first-out pool
- **Behavior**: Connections are reused in order they become available
- **Thread-safe**: Multiple threads can share connections

```python
    pool_size=10,
```
- **What**: Number of persistent connections to maintain
- **Value**: 10 connections always ready
- **Tuning**: Increase for high-traffic applications
- **Memory**: Each connection uses server memory

```python
    max_overflow=20,
```
- **What**: Additional connections allowed beyond pool_size
- **Behavior**: Creates temporary connections when pool is exhausted
- **Total max**: pool_size + max_overflow = 30 connections
- **Overflow**: These extra connections are closed when returned

```python
    pool_pre_ping=True,
```
- **What**: Test connections before using them
- **Why needed**: Connections can become stale (server timeout, network issues)
- **How it works**: Sends lightweight query before each checkout
- **Benefit**: Prevents "connection lost" errors
- **Cost**: Slight overhead per connection checkout

```python
    echo=settings.DEBUG,
```
- **What**: Log all SQL statements to console
- **When True**: Every SQL query is printed (useful for debugging)
- **When False**: Silent (production)
- **Example output**: `SELECT users.id, users.email FROM users...`

---

### Session Factory

```python
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)
```

#### Parameter Breakdown:

```python
    autocommit=False,
```
- **What**: Don't automatically commit after each statement
- **Why False**: We want explicit transaction control
- **With True**: Each statement would be its own transaction
- **Best practice**: Explicit commits give control over transaction boundaries

```python
    autoflush=False,
```
- **What**: Don't automatically flush pending changes before queries
- **Why False**: More predictable behavior
- **Flush**: Syncs pending changes to database (but doesn't commit)
- **With True**: Implicit flushes can cause unexpected behavior

```python
    bind=engine
```
- **What**: Connect this session factory to our engine
- **Result**: Sessions created by this factory use our database connection

**What SessionLocal creates:**
```python
# SessionLocal is a factory, not a session
# Call it to create a session:
session = SessionLocal()  # Creates new database session
```

---

### Database Session Dependency

```python
def get_db() -> Generator[Session, None, None]:
    """
    Dependency to get database session.
    Yields a session and closes it after the request.
    """
```
- **Purpose**: FastAPI dependency for database access
- **Return type**: `Generator[Session, None, None]`
  - Yields: Session
  - Sends: None (doesn't receive values)
  - Returns: None

```python
    db = SessionLocal()
```
- **What**: Create new database session
- **When**: Called at start of each request
- **Session lifespan**: One session per request

```python
    try:
        yield db
```
- **yield**: Pause function, give session to endpoint
- **Generator pattern**: Allows code to run after endpoint completes
- **FastAPI**: Injects this session into endpoint parameters

```python
    finally:
        db.close()
```
- **finally**: Always runs, even if endpoint raises exception
- **`db.close()`**: Return connection to pool
- **Why important**: Prevents connection leaks
- **Connection leak**: If not closed, pool exhausted → application hangs

**Request Lifecycle:**
1. Request arrives
2. `get_db()` creates session
3. `yield db` → session given to endpoint
4. Endpoint runs (queries, commits, etc.)
5. Endpoint returns
6. `finally` block runs → `db.close()`
7. Connection returned to pool

---

### Database Initialization

```python
def init_db() -> None:
    """Initialize database tables"""
    from app.db.base import Base
    Base.metadata.create_all(bind=engine)
```
- **Purpose**: Create all database tables
- **Import inside function**: Avoids circular imports
- **`Base.metadata`**: Contains info about all models
- **`create_all()`**: Creates tables that don't exist
- **Safe to call multiple times**: Doesn't recreate existing tables

---

## Usage Examples

### In FastAPI Endpoints

```python
from fastapi import Depends
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.models.user import User

@router.get("/users")
def get_users(db: Session = Depends(get_db)):
    # FastAPI injects the session
    users = db.query(User).all()
    return users
    # Session automatically closed after response

@router.post("/users")
def create_user(user_data: dict, db: Session = Depends(get_db)):
    user = User(**user_data)
    db.add(user)
    db.commit()  # Save to database
    db.refresh(user)  # Get generated ID
    return user
```

### Transaction Example

```python
@router.post("/transfer")
def transfer_money(from_id: str, to_id: str, amount: float, db: Session = Depends(get_db)):
    try:
        # Debit one account
        from_account = db.query(Account).filter(Account.id == from_id).first()
        from_account.balance -= amount
        
        # Credit another
        to_account = db.query(Account).filter(Account.id == to_id).first()
        to_account.balance += amount
        
        db.commit()  # Both changes committed together
        return {"status": "success"}
    except Exception as e:
        db.rollback()  # Undo all changes if error
        raise HTTPException(500, "Transfer failed")
```

### Manual Session Usage (Testing)

```python
from app.db.session import SessionLocal

# Create session manually
db = SessionLocal()
try:
    users = db.query(User).all()
    print(users)
finally:
    db.close()  # Always close!
```

---

## Connection Pool Visualization

```
Application
    │
    ▼
┌─────────────────────────────────┐
│         Connection Pool         │
│  ┌─────┐ ┌─────┐ ┌─────┐       │
│  │Conn1│ │Conn2│ │Conn3│ ...   │  ← pool_size=10
│  └─────┘ └─────┘ └─────┘       │
│                                 │
│  + max_overflow=20 temporary    │
└─────────────────────────────────┘
    │
    ▼
MySQL Database
```

**Benefits of Pooling:**
- ✅ Reuse connections (faster)
- ✅ Limit total connections (protect database)
- ✅ Handle spikes with overflow
- ✅ Health checks prevent stale connections
