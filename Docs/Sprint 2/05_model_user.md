# User Model (user.py)

## File: `backend/app/models/user.py`

## Purpose
This module defines the SQLAlchemy ORM models for User, Role, and Agent entities. These models map to database tables and define relationships between entities.

---

## Complete Code

```python
"""
User Model - Employees, Clients, Agents, and Admins
"""

import uuid
from sqlalchemy import Column, String, Boolean, Enum, DateTime, JSON
from sqlalchemy.orm import relationship
from datetime import datetime

from app.db.base import Base, TimestampMixin


class User(Base, TimestampMixin):
    """User model for all system users"""
    
    __tablename__ = "users"
    
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    email = Column(String(255), unique=True, nullable=False, index=True)
    password_hash = Column(String(255), nullable=False)
    first_name = Column(String(100), nullable=False)
    last_name = Column(String(100), nullable=False)
    user_type = Column(
        Enum('employee', 'client', 'agent', 'admin', name='user_type_enum'),
        nullable=False
    )
    department = Column(String(100), nullable=True)  # For employees
    company_name = Column(String(255), nullable=True)  # For clients
    is_active = Column(Boolean, default=True)
    
    # Relationships
    created_tickets = relationship("Ticket", back_populates="creator", foreign_keys="Ticket.created_by")
    assigned_tickets = relationship("Ticket", back_populates="assignee", foreign_keys="Ticket.assigned_to")
    messages = relationship("Message", back_populates="sender")
    agent_profile = relationship("Agent", back_populates="user", uselist=False)
    
    @property
    def full_name(self) -> str:
        return f"{self.first_name} {self.last_name}"
    
    def __repr__(self):
        return f"<User {self.email} ({self.user_type})>"


class Role(Base, TimestampMixin):
    """Role model for permission management"""
    
    __tablename__ = "roles"
    
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    name = Column(String(50), unique=True, nullable=False)
    permissions = Column(JSON)
    
    def __repr__(self):
        return f"<Role {self.name}>"


class Agent(Base, TimestampMixin):
    """Agent-specific profile data"""
    
    __tablename__ = "agents"
    
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(String(36), nullable=False, unique=True)
    agent_category = Column(
        Enum('IT', 'HR', 'Facilities', 'General', name='agent_category_enum'),
        nullable=False
    )
    specializations = Column(JSON)  # Array of specializations
    max_concurrent_tickets = Column(String(10), default="10")
    current_status = Column(
        Enum('online', 'busy', 'away', 'offline', name='agent_status_enum'),
        default='offline'
    )
    
    # Relationships
    user = relationship("User", back_populates="agent_profile", foreign_keys=[user_id])
    
    def __repr__(self):
        return f"<Agent {self.user_id} ({self.agent_category})>"
```

---

## Line-by-Line Explanation

### Imports Section

```python
import uuid
```
- **Purpose**: Generate unique identifiers
- **Usage**: `uuid.uuid4()` creates random 128-bit UUID
- **Format**: `550e8400-e29b-41d4-a716-446655440000`

```python
from sqlalchemy import Column, String, Boolean, Enum, DateTime, JSON
```
- **Column**: Define database columns
- **String**: VARCHAR/TEXT column type
- **Boolean**: TRUE/FALSE column
- **Enum**: Restricted set of values
- **DateTime**: Date and time column
- **JSON**: Store JSON data in column

```python
from sqlalchemy.orm import relationship
```
- **Purpose**: Define relationships between models
- **Creates**: Object references between related records
- **Example**: `user.created_tickets` returns list of tickets

```python
from datetime import datetime
```
- **Purpose**: Date/time operations
- **Usage**: Timestamp defaults

```python
from app.db.base import Base, TimestampMixin
```
- **Base**: All models inherit from this
- **TimestampMixin**: Adds created_at and updated_at

---

### User Model

```python
class User(Base, TimestampMixin):
    """User model for all system users"""
```
- **Inherits from Base**: Makes it a SQLAlchemy model
- **Inherits from TimestampMixin**: Gets timestamp columns
- **Multiple inheritance**: Python allows inheriting from multiple classes

```python
    __tablename__ = "users"
```
- **Purpose**: Database table name
- **Convention**: Lowercase, plural
- **SQL**: `CREATE TABLE users (...)`

---

### User Columns

```python
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
```
- **String(36)**: UUID is 36 characters with hyphens
- **primary_key=True**: Unique identifier for each row
- **default=lambda: str(uuid.uuid4())**: 
  - Lambda creates new UUID for each row
  - `str()` converts UUID to string
  - Why lambda: Function called per-row, not once at module load

```python
    email = Column(String(255), unique=True, nullable=False, index=True)
```
- **String(255)**: Maximum 255 characters
- **unique=True**: No duplicate emails allowed
- **nullable=False**: Email is required
- **index=True**: Create index for faster lookups
- **Why index email**: Frequently used in WHERE clauses (login)

```python
    password_hash = Column(String(255), nullable=False)
```
- **Purpose**: Store bcrypt hashed password
- **Never store plain passwords!**
- **Bcrypt hash length**: ~60 characters, but allow 255 for flexibility

```python
    first_name = Column(String(100), nullable=False)
    last_name = Column(String(100), nullable=False)
```
- **Purpose**: User's name
- **String(100)**: Reasonable name length
- **nullable=False**: Names are required

```python
    user_type = Column(
        Enum('employee', 'client', 'agent', 'admin', name='user_type_enum'),
        nullable=False
    )
```
- **Enum**: Column can only contain these values
- **Values**: 
  - `employee`: Internal company user
  - `client`: External B2B customer
  - `agent`: Support staff
  - `admin`: System administrator
- **name='user_type_enum'**: Database enum type name
- **Benefits**: Database enforces valid values

```python
    department = Column(String(100), nullable=True)  # For employees
```
- **Purpose**: Employee's department (IT, HR, Sales, etc.)
- **nullable=True**: Optional field
- **Comment**: Documents the field's purpose

```python
    company_name = Column(String(255), nullable=True)  # For clients
```
- **Purpose**: Client's company name
- **nullable=True**: Only used for clients
- **Conditional fields**: Different user_types use different fields

```python
    is_active = Column(Boolean, default=True)
```
- **Purpose**: Soft delete / account status
- **default=True**: New users are active
- **Soft delete**: Set to False instead of deleting row
- **Benefits**: Preserve history, easy to restore

---

### User Relationships

```python
    created_tickets = relationship("Ticket", back_populates="creator", foreign_keys="Ticket.created_by")
```
- **relationship**: ORM relationship to Ticket model
- **"Ticket"**: Target model name (string to avoid circular imports)
- **back_populates="creator"**: Bidirectional relationship
  - `user.created_tickets` → list of tickets
  - `ticket.creator` → user object
- **foreign_keys="Ticket.created_by"**: Specifies which FK to use
  - Needed because User has multiple relationships to Ticket

```python
    assigned_tickets = relationship("Ticket", back_populates="assignee", foreign_keys="Ticket.assigned_to")
```
- **Purpose**: Tickets assigned to this user (for agents)
- **Different FK**: Points to assigned_to, not created_by
- **Usage**: `agent.assigned_tickets` gets their queue

```python
    messages = relationship("Message", back_populates="sender")
```
- **Purpose**: Messages sent by this user
- **Usage**: `user.messages` returns all their messages
- **One-to-many**: One user can have many messages

```python
    agent_profile = relationship("Agent", back_populates="user", uselist=False)
```
- **Purpose**: Link to Agent-specific profile
- **uselist=False**: One-to-one relationship (not a list)
- **Usage**: `user.agent_profile` returns Agent object or None
- **Why separate**: Not all users are agents

---

### User Properties and Methods

```python
    @property
    def full_name(self) -> str:
        return f"{self.first_name} {self.last_name}"
```
- **@property**: Access like attribute, not method
- **Usage**: `user.full_name` (not `user.full_name()`)
- **Returns**: Combined first and last name
- **Example**: "John Doe"

```python
    def __repr__(self):
        return f"<User {self.email} ({self.user_type})>"
```
- **Purpose**: String representation for debugging
- **Called by**: `print(user)`, debuggers, logging
- **Example**: `<User john@example.com (employee)>`

---

### Role Model

```python
class Role(Base, TimestampMixin):
    """Role model for permission management"""
    
    __tablename__ = "roles"
```
- **Purpose**: Define roles with permissions
- **Examples**: customer, agent_it, agent_hr, admin

```python
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    name = Column(String(50), unique=True, nullable=False)
```
- **id**: UUID primary key
- **name**: Role name (unique)

```python
    permissions = Column(JSON)
```
- **Purpose**: Store permissions as JSON array
- **Example**: `["create_ticket", "view_tickets", "send_message"]`
- **Flexibility**: Can add new permissions without schema changes

---

### Agent Model

```python
class Agent(Base, TimestampMixin):
    """Agent-specific profile data"""
    
    __tablename__ = "agents"
```
- **Purpose**: Additional data for support agents
- **Separation**: Not all users are agents

```python
    user_id = Column(String(36), nullable=False, unique=True)
```
- **Purpose**: Links to User table
- **unique=True**: One agent profile per user
- **One-to-one**: Each Agent belongs to exactly one User

```python
    agent_category = Column(
        Enum('IT', 'HR', 'Facilities', 'General', name='agent_category_enum'),
        nullable=False
    )
```
- **Purpose**: Agent's specialization area
- **Values**: IT, HR, Facilities, General
- **Usage**: Route tickets to appropriate agents

```python
    specializations = Column(JSON)  # Array of specializations
```
- **Purpose**: Detailed skills list
- **Example**: `["VPN", "Password Reset", "Hardware"]`
- **Usage**: Fine-grained ticket routing

```python
    max_concurrent_tickets = Column(String(10), default="10")
```
- **Purpose**: Workload limit
- **Default**: 10 tickets at a time
- **Usage**: Routing avoids overloaded agents

```python
    current_status = Column(
        Enum('online', 'busy', 'away', 'offline', name='agent_status_enum'),
        default='offline'
    )
```
- **Purpose**: Real-time availability
- **Values**:
  - `online`: Available for tickets
  - `busy`: Working, don't assign more
  - `away`: Temporarily unavailable
  - `offline`: Not working
- **Usage**: Routing only assigns to online agents

```python
    user = relationship("User", back_populates="agent_profile", foreign_keys=[user_id])
```
- **Purpose**: Link back to User object
- **Usage**: `agent.user` gets the User object
- **Bidirectional**: `user.agent_profile` gets Agent

---

## Database Schema Generated

```sql
CREATE TABLE users (
    id VARCHAR(36) PRIMARY KEY,
    email VARCHAR(255) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    first_name VARCHAR(100) NOT NULL,
    last_name VARCHAR(100) NOT NULL,
    user_type ENUM('employee', 'client', 'agent', 'admin') NOT NULL,
    department VARCHAR(100),
    company_name VARCHAR(255),
    is_active BOOLEAN DEFAULT TRUE,
    created_at DATETIME NOT NULL,
    updated_at DATETIME NOT NULL
);

CREATE INDEX idx_users_email ON users(email);

CREATE TABLE agents (
    id VARCHAR(36) PRIMARY KEY,
    user_id VARCHAR(36) UNIQUE NOT NULL,
    agent_category ENUM('IT', 'HR', 'Facilities', 'General') NOT NULL,
    specializations JSON,
    max_concurrent_tickets VARCHAR(10) DEFAULT '10',
    current_status ENUM('online', 'busy', 'away', 'offline') DEFAULT 'offline',
    created_at DATETIME NOT NULL,
    updated_at DATETIME NOT NULL
);
```

---

## Usage Examples

```python
from app.models.user import User, Agent

# Create new user
user = User(
    email="john@example.com",
    password_hash=get_password_hash("password123"),
    first_name="John",
    last_name="Doe",
    user_type="employee",
    department="Engineering"
)
db.add(user)
db.commit()

# Query user
user = db.query(User).filter(User.email == "john@example.com").first()
print(user.full_name)  # "John Doe"
print(user.created_tickets)  # List of tickets

# Create agent profile
agent = Agent(
    user_id=user.id,
    agent_category="IT",
    specializations=["VPN", "Password Reset"]
)
db.add(agent)
db.commit()
```
