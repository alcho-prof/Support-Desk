# User Service (user_service.py)

## File: `backend/app/services/user_service.py`

## Purpose
This module contains business logic for User and Agent operations. Services act as an intermediary between API endpoints and database models, encapsulating all business rules.

---

## Complete Code

```python
"""
User Service - Business logic for user operations
"""

from sqlalchemy.orm import Session
from typing import Optional, Tuple, List
from datetime import datetime

from app.models.user import User, Agent
from app.schemas.user import UserCreate, UserUpdate, AgentCreate, AgentUpdate
from app.core.security import get_password_hash, verify_password


class UserService:
    """Service for user operations"""
    
    def __init__(self, db: Session):
        self.db = db
    
    def get_by_id(self, user_id: str) -> Optional[User]:
        """Get user by ID"""
        return self.db.query(User).filter(User.id == user_id).first()
    
    def get_by_email(self, email: str) -> Optional[User]:
        """Get user by email"""
        return self.db.query(User).filter(User.email == email).first()
    
    def get_users(
        self,
        skip: int = 0,
        limit: int = 20,
        user_type: Optional[str] = None,
        is_active: Optional[bool] = None,
        search: Optional[str] = None
    ) -> Tuple[List[User], int]:
        """Get paginated list of users with filters"""
        query = self.db.query(User)
        
        if user_type:
            query = query.filter(User.user_type == user_type)
        
        if is_active is not None:
            query = query.filter(User.is_active == is_active)
        
        if search:
            search_term = f"%{search}%"
            query = query.filter(
                (User.email.ilike(search_term)) |
                (User.first_name.ilike(search_term)) |
                (User.last_name.ilike(search_term))
            )
        
        total = query.count()
        users = query.offset(skip).limit(limit).all()
        
        return users, total
    
    def create_user(self, user_data: UserCreate) -> User:
        """Create a new user"""
        # Check if email already exists
        existing = self.get_by_email(user_data.email)
        if existing:
            raise ValueError("Email already registered")
        
        # Hash password
        password_hash = get_password_hash(user_data.password)
        
        # Create user
        user = User(
            email=user_data.email,
            password_hash=password_hash,
            first_name=user_data.first_name,
            last_name=user_data.last_name,
            user_type=user_data.user_type.value,
            department=user_data.department,
            company_name=user_data.company_name
        )
        
        self.db.add(user)
        self.db.commit()
        self.db.refresh(user)
        
        return user
    
    def update_user(self, user_id: str, user_data: UserUpdate) -> Optional[User]:
        """Update user information"""
        user = self.get_by_id(user_id)
        if not user:
            return None
        
        # Update only provided fields
        update_data = user_data.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(user, field, value)
        
        self.db.commit()
        self.db.refresh(user)
        
        return user
    
    def delete_user(self, user_id: str) -> bool:
        """Soft delete a user"""
        user = self.get_by_id(user_id)
        if not user:
            return False
        
        user.is_active = False
        self.db.commit()
        
        return True
    
    def authenticate(self, email: str, password: str) -> Optional[User]:
        """Authenticate user with email and password"""
        user = self.get_by_email(email)
        if not user:
            return None
        
        if not verify_password(password, user.password_hash):
            return None
        
        if not user.is_active:
            return None
        
        return user
    
    def change_password(
        self,
        user_id: str,
        current_password: str,
        new_password: str
    ) -> bool:
        """Change user's password"""
        user = self.get_by_id(user_id)
        if not user:
            return False
        
        if not verify_password(current_password, user.password_hash):
            return False
        
        user.password_hash = get_password_hash(new_password)
        self.db.commit()
        
        return True


class AgentService:
    """Service for agent operations"""
    
    def __init__(self, db: Session):
        self.db = db
    
    def get_by_id(self, agent_id: str) -> Optional[Agent]:
        """Get agent by ID"""
        return self.db.query(Agent).filter(Agent.id == agent_id).first()
    
    def get_by_user_id(self, user_id: str) -> Optional[Agent]:
        """Get agent by user ID"""
        return self.db.query(Agent).filter(Agent.user_id == user_id).first()
    
    def get_agents(
        self,
        category: Optional[str] = None,
        status: Optional[str] = None,
        skip: int = 0,
        limit: int = 20
    ) -> Tuple[List[Agent], int]:
        """Get paginated list of agents"""
        query = self.db.query(Agent)
        
        if category:
            query = query.filter(Agent.agent_category == category)
        
        if status:
            query = query.filter(Agent.current_status == status)
        
        total = query.count()
        agents = query.offset(skip).limit(limit).all()
        
        return agents, total
    
    def create_agent(self, agent_data: AgentCreate) -> Agent:
        """Create agent profile for a user"""
        # Check if agent profile already exists
        existing = self.get_by_user_id(agent_data.user_id)
        if existing:
            raise ValueError("Agent profile already exists for this user")
        
        agent = Agent(
            user_id=agent_data.user_id,
            agent_category=agent_data.agent_category.value,
            specializations=agent_data.specializations,
            max_concurrent_tickets=str(agent_data.max_concurrent_tickets or 10)
        )
        
        self.db.add(agent)
        self.db.commit()
        self.db.refresh(agent)
        
        return agent
    
    def update_agent(self, agent_id: str, agent_data: AgentUpdate) -> Optional[Agent]:
        """Update agent profile"""
        agent = self.get_by_id(agent_id)
        if not agent:
            return None
        
        update_data = agent_data.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            if value is not None:
                if field == 'agent_category':
                    value = value.value
                elif field == 'current_status':
                    value = value.value
                elif field == 'max_concurrent_tickets':
                    value = str(value)
                setattr(agent, field, value)
        
        self.db.commit()
        self.db.refresh(agent)
        
        return agent
    
    def update_status(self, agent_id: str, status: str) -> Optional[Agent]:
        """Update agent status"""
        agent = self.get_by_id(agent_id)
        if not agent:
            return None
        
        agent.current_status = status
        self.db.commit()
        self.db.refresh(agent)
        
        return agent
    
    def get_agent_workload(self, agent_id: str) -> Optional[dict]:
        """Get agent's current workload"""
        agent = self.get_by_id(agent_id)
        if not agent:
            return None
        
        # Count assigned tickets by status
        from app.models.ticket import Ticket
        
        open_tickets = self.db.query(Ticket).filter(
            Ticket.assigned_to == agent.user_id,
            Ticket.status.in_(['Open', 'In Progress', 'Waiting'])
        ).count()
        
        resolved_today = self.db.query(Ticket).filter(
            Ticket.assigned_to == agent.user_id,
            Ticket.status == 'Resolved',
            Ticket.updated_at >= datetime.utcnow().replace(hour=0, minute=0, second=0)
        ).count()
        
        return {
            "agent_id": agent_id,
            "current_status": agent.current_status,
            "open_tickets": open_tickets,
            "max_tickets": int(agent.max_concurrent_tickets),
            "availability": open_tickets < int(agent.max_concurrent_tickets),
            "resolved_today": resolved_today
        }
```

---

## Line-by-Line Explanation

### UserService Class

```python
class UserService:
    """Service for user operations"""
    
    def __init__(self, db: Session):
        self.db = db
```
- **Purpose**: Encapsulate user business logic
- **Constructor**: Takes database session
- **Pattern**: Dependency injection - session passed in, not created

---

### get_by_id Method

```python
    def get_by_id(self, user_id: str) -> Optional[User]:
        """Get user by ID"""
        return self.db.query(User).filter(User.id == user_id).first()
```
- **Purpose**: Retrieve single user by ID
- **`query(User)`**: Start query on users table
- **`filter(...)`**: Add WHERE clause
- **`.first()`**: Return first match or None
- **Return type**: User or None

---

### get_users Method

```python
    def get_users(
        self,
        skip: int = 0,
        limit: int = 20,
        user_type: Optional[str] = None,
        is_active: Optional[bool] = None,
        search: Optional[str] = None
    ) -> Tuple[List[User], int]:
```
- **Purpose**: Get paginated user list with filters
- **skip**: Offset for pagination
- **limit**: Max results to return
- **user_type**: Filter by employee/client/agent/admin
- **is_active**: Filter by active status
- **search**: Search by email/name
- **Returns**: Tuple of (users list, total count)

```python
        query = self.db.query(User)
        
        if user_type:
            query = query.filter(User.user_type == user_type)
```
- **Build query incrementally**: Add filters conditionally
- **If user_type provided**: Filter by it

```python
        if search:
            search_term = f"%{search}%"
            query = query.filter(
                (User.email.ilike(search_term)) |
                (User.first_name.ilike(search_term)) |
                (User.last_name.ilike(search_term))
            )
```
- **`%{search}%`**: SQL LIKE pattern (contains)
- **`ilike`**: Case-insensitive LIKE
- **`|`**: OR operator - match any field

```python
        total = query.count()
        users = query.offset(skip).limit(limit).all()
        
        return users, total
```
- **`count()`**: Get total matching records
- **`offset(skip)`**: Skip first N records
- **`limit(limit)`**: Take only N records
- **Returns both**: List for display, total for pagination UI

---

### create_user Method

```python
    def create_user(self, user_data: UserCreate) -> User:
        """Create a new user"""
        existing = self.get_by_email(user_data.email)
        if existing:
            raise ValueError("Email already registered")
```
- **Validation**: Check email not already used
- **Raise ValueError**: Caller handles this

```python
        password_hash = get_password_hash(user_data.password)
```
- **Hash password**: Never store plain text
- **Bcrypt**: Slow, salted, secure

```python
        user = User(
            email=user_data.email,
            password_hash=password_hash,
            first_name=user_data.first_name,
            last_name=user_data.last_name,
            user_type=user_data.user_type.value,
            department=user_data.department,
            company_name=user_data.company_name
        )
```
- **Create User object**: From schema data
- **`.value`**: Convert enum to string for DB

```python
        self.db.add(user)
        self.db.commit()
        self.db.refresh(user)
        
        return user
```
- **`add`**: Mark for insertion
- **`commit`**: Save to database
- **`refresh`**: Reload from DB (get generated ID, timestamps)
- **Return**: Created user object

---

### update_user Method

```python
    def update_user(self, user_id: str, user_data: UserUpdate) -> Optional[User]:
        """Update user information"""
        user = self.get_by_id(user_id)
        if not user:
            return None
```
- **Get existing user**: Check it exists
- **Return None**: If not found

```python
        update_data = user_data.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(user, field, value)
```
- **`model_dump(exclude_unset=True)`**: Only fields that were provided
- **If user sends `{"first_name": "John"}`**: Only updates first_name
- **`setattr`**: Dynamically set attribute

```python
        self.db.commit()
        self.db.refresh(user)
        
        return user
```
- **Commit changes**: Save to DB
- **Refresh**: Get updated timestamps

---

### authenticate Method

```python
    def authenticate(self, email: str, password: str) -> Optional[User]:
        """Authenticate user with email and password"""
        user = self.get_by_email(email)
        if not user:
            return None
```
- **Purpose**: Verify login credentials
- **Step 1**: Find user by email

```python
        if not verify_password(password, user.password_hash):
            return None
```
- **Step 2**: Verify password matches hash
- **Timing attack safe**: Bcrypt comparison

```python
        if not user.is_active:
            return None
        
        return user
```
- **Step 3**: Check account is active
- **Return user**: If all checks pass

---

### change_password Method

```python
    def change_password(
        self,
        user_id: str,
        current_password: str,
        new_password: str
    ) -> bool:
        """Change user's password"""
        user = self.get_by_id(user_id)
        if not user:
            return False
        
        if not verify_password(current_password, user.password_hash):
            return False
```
- **Verify current password**: Security requirement
- **Prevent unauthorized changes**: Must know old password

```python
        user.password_hash = get_password_hash(new_password)
        self.db.commit()
        
        return True
```
- **Hash new password**: Never store plain text
- **Save to DB**: Password updated

---

### AgentService Class

```python
class AgentService:
    """Service for agent operations"""
```
- **Purpose**: Agent-specific business logic
- **Similar pattern**: To UserService

---

### get_agent_workload Method

```python
    def get_agent_workload(self, agent_id: str) -> Optional[dict]:
        """Get agent's current workload"""
        agent = self.get_by_id(agent_id)
        if not agent:
            return None
```
- **Purpose**: Check how busy agent is
- **Usage**: Routing decisions

```python
        from app.models.ticket import Ticket
        
        open_tickets = self.db.query(Ticket).filter(
            Ticket.assigned_to == agent.user_id,
            Ticket.status.in_(['Open', 'In Progress', 'Waiting'])
        ).count()
```
- **Import inside**: Avoid circular imports
- **Count active tickets**: Not closed/resolved
- **`status.in_([...])`**: SQL IN clause

```python
        resolved_today = self.db.query(Ticket).filter(
            Ticket.assigned_to == agent.user_id,
            Ticket.status == 'Resolved',
            Ticket.updated_at >= datetime.utcnow().replace(hour=0, minute=0, second=0)
        ).count()
```
- **Productivity metric**: Tickets resolved today
- **Date range**: From midnight today

```python
        return {
            "agent_id": agent_id,
            "current_status": agent.current_status,
            "open_tickets": open_tickets,
            "max_tickets": int(agent.max_concurrent_tickets),
            "availability": open_tickets < int(agent.max_concurrent_tickets),
            "resolved_today": resolved_today
        }
```
- **availability**: Can take more tickets?
- **Used for**: Routing algorithm

---

## Usage in API Endpoints

```python
from app.services.user_service import UserService

@router.post("/register")
async def register(user_data: UserCreate, db: Session = Depends(get_db)):
    service = UserService(db)
    
    try:
        user = service.create_user(user_data)
        return user
    except ValueError as e:
        raise HTTPException(400, str(e))

@router.post("/login")
async def login(email: str, password: str, db: Session = Depends(get_db)):
    service = UserService(db)
    
    user = service.authenticate(email, password)
    if not user:
        raise HTTPException(401, "Invalid credentials")
    
    token = create_access_token({"sub": user.id})
    return {"access_token": token}
```
