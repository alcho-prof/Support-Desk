# Database Base Module (base.py)

## File: `backend/app/db/base.py`

## Purpose
This module defines the SQLAlchemy declarative base class that all database models inherit from. It also provides a timestamp mixin for automatic created_at and updated_at fields.

---

## Complete Code

```python
"""
SQLAlchemy Base Model
All models inherit from this base
"""

from sqlalchemy.orm import DeclarativeBase
from sqlalchemy import Column, DateTime
from datetime import datetime


class Base(DeclarativeBase):
    """Base class for all database models"""
    pass


class TimestampMixin:
    """Mixin to add created_at and updated_at timestamps"""
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
```

---

## Line-by-Line Explanation

### Imports Section

```python
from sqlalchemy.orm import DeclarativeBase
```
- **Purpose**: Import SQLAlchemy's modern declarative base class
- **What it does**: DeclarativeBase is the foundation for defining ORM models
- **SQLAlchemy 2.0**: This is the new syntax (replacing `declarative_base()`)
- **Usage**: All model classes inherit from this base

```python
from sqlalchemy import Column, DateTime
```
- **Column**: Define database columns in models
- **DateTime**: SQL datetime column type
- **Usage**: Define timestamp columns for auditing

```python
from datetime import datetime
```
- **Purpose**: Python's datetime module for timestamps
- **Usage**: Get current time for default values
- **`datetime.utcnow`**: Returns current UTC time (timezone-agnostic)

---

### Base Class Definition

```python
class Base(DeclarativeBase):
    """Base class for all database models"""
    pass
```
- **Purpose**: Create the declarative base for all models
- **Inheritance**: Extends SQLAlchemy's DeclarativeBase
- **What it provides**:
  - Metadata for table creation
  - Registry for model tracking
  - Common functionality for all models
- **Usage**: Every model class inherits from Base

**How SQLAlchemy uses Base:**
```python
# In user.py
class User(Base):  # Inherits from our Base
    __tablename__ = "users"
    id = Column(String(36), primary_key=True)
    # ... other columns

# This allows:
Base.metadata.create_all(engine)  # Creates all tables
```

---

### TimestampMixin Class

```python
class TimestampMixin:
    """Mixin to add created_at and updated_at timestamps"""
```
- **Purpose**: Provide reusable timestamp fields
- **What is a Mixin**: A class that provides functionality to other classes through inheritance
- **Why Mixin**: Avoid repeating timestamp columns in every model
- **Usage**: Models inherit from both Base and TimestampMixin

```python
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
```
- **Column name**: `created_at`
- **Type**: DateTime (SQL DATETIME/TIMESTAMP)
- **`default=datetime.utcnow`**: 
  - Automatically set to current time when row is created
  - Note: `datetime.utcnow` (not `datetime.utcnow()`) - function reference, not call
  - Called each time a new row is inserted
- **`nullable=False`**: Column cannot be NULL

**Important**: We use `datetime.utcnow` (without parentheses) to pass the function itself, not its result. SQLAlchemy calls this function each time a new record is created.

```python
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
```
- **Column name**: `updated_at`
- **Type**: DateTime
- **`default=datetime.utcnow`**: Set when row is created
- **`onupdate=datetime.utcnow`**: 
  - **KEY FEATURE**: Automatically updated whenever row is modified
  - SQLAlchemy calls this function on every UPDATE
- **`nullable=False`**: Column cannot be NULL

---

## Usage Examples

### Creating a Model with Timestamps

```python
from app.db.base import Base, TimestampMixin
from sqlalchemy import Column, String

class User(Base, TimestampMixin):
    __tablename__ = "users"
    
    id = Column(String(36), primary_key=True)
    email = Column(String(255), nullable=False)
    
# User table now has:
# - id
# - email
# - created_at (auto-set on insert)
# - updated_at (auto-set on insert and update)
```

### Creating Tables

```python
from app.db.base import Base
from app.db.session import engine

# Import all models first (so they're registered with Base)
from app.models.user import User
from app.models.ticket import Ticket

# Create all tables in the database
Base.metadata.create_all(bind=engine)
```

### Dropping Tables

```python
# Drop all tables (careful in production!)
Base.metadata.drop_all(bind=engine)
```

---

## How Timestamps Work

### On INSERT (Create)
```python
# When you create a new user:
user = User(email="test@example.com")
db.add(user)
db.commit()

# SQLAlchemy automatically sets:
# user.created_at = datetime.utcnow()  (e.g., 2026-01-29 18:30:00)
# user.updated_at = datetime.utcnow()  (same time initially)
```

### On UPDATE (Modify)
```python
# When you update the user:
user.email = "new@example.com"
db.commit()

# SQLAlchemy automatically updates:
# user.updated_at = datetime.utcnow()  (e.g., 2026-01-29 19:45:00)
# user.created_at remains unchanged
```

---

## Why This Pattern?

### Code Reusability
Without mixin:
```python
class User(Base):
    # ... fields ...
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

class Ticket(Base):
    # ... fields ...
    created_at = Column(DateTime, default=datetime.utcnow)  # Repeated!
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)  # Repeated!
```

With mixin:
```python
class User(Base, TimestampMixin):
    # ... fields ...
    # created_at and updated_at inherited automatically!

class Ticket(Base, TimestampMixin):
    # ... fields ...
    # Same fields, no repetition!
```

### Consistency
- All models have identical timestamp behavior
- Changes to timestamp logic only need to be made in one place
- Prevents typos and inconsistencies

### Audit Trail
- Know when every record was created
- Know when every record was last modified
- Essential for debugging and compliance
