"""
User Service - Business logic for user management
"""

from sqlalchemy.orm import Session
from sqlalchemy import or_
from typing import Optional, List, Tuple
from datetime import datetime

from app.models.user import User, Agent
from app.schemas.user import UserCreate, UserUpdate, AgentCreate, AgentUpdate
from app.core.security import get_password_hash, verify_password


class UserService:
    """Service class for user operations"""
    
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
        """Get paginated list of users"""
        query = self.db.query(User)
        
        if user_type:
            query = query.filter(User.user_type == user_type)
        
        if is_active is not None:
            query = query.filter(User.is_active == is_active)
        
        if search:
            search_filter = f"%{search}%"
            query = query.filter(
                or_(
                    User.email.ilike(search_filter),
                    User.first_name.ilike(search_filter),
                    User.last_name.ilike(search_filter)
                )
            )
        
        total = query.count()
        users = query.offset(skip).limit(limit).all()
        
        return users, total
    
    def create_user(self, user_data: UserCreate) -> User:
        """Create a new user"""
        # Check if email already exists
        if self.get_by_email(user_data.email):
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
            company_name=user_data.company_name,
            is_active=True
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
        
        update_data = user_data.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(user, field, value)
        
        user.updated_at = datetime.utcnow()
        self.db.commit()
        self.db.refresh(user)
        
        return user
    
    def delete_user(self, user_id: str) -> bool:
        """Delete a user (soft delete by setting is_active=False)"""
        user = self.get_by_id(user_id)
        if not user:
            return False
        
        user.is_active = False
        user.updated_at = datetime.utcnow()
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
    
    def change_password(self, user_id: str, current_password: str, new_password: str) -> bool:
        """Change user password"""
        user = self.get_by_id(user_id)
        if not user:
            return False
        
        if not verify_password(current_password, user.password_hash):
            return False
        
        user.password_hash = get_password_hash(new_password)
        user.updated_at = datetime.utcnow()
        self.db.commit()
        
        return True


class AgentService:
    """Service class for agent operations"""
    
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
    
    def get_available_agents(self, category: str) -> List[Agent]:
        """Get available agents for a category"""
        return self.db.query(Agent).filter(
            Agent.agent_category == category,
            Agent.current_status.in_(['online', 'busy'])
        ).all()
    
    def create_agent(self, agent_data: AgentCreate) -> Agent:
        """Create agent profile for a user"""
        # Check if user already has agent profile
        if self.get_by_user_id(agent_data.user_id):
            raise ValueError("User already has an agent profile")
        
        agent = Agent(
            user_id=agent_data.user_id,
            agent_category=agent_data.agent_category.value,
            specializations=agent_data.specializations,
            max_concurrent_tickets=agent_data.max_concurrent_tickets,
            current_status='offline'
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
                if hasattr(value, 'value'):
                    value = value.value
                setattr(agent, field, value)
        
        agent.updated_at = datetime.utcnow()
        self.db.commit()
        self.db.refresh(agent)
        
        return agent
    
    def update_status(self, agent_id: str, status: str) -> Optional[Agent]:
        """Update agent status"""
        agent = self.get_by_id(agent_id)
        if not agent:
            return None
        
        agent.current_status = status
        agent.updated_at = datetime.utcnow()
        self.db.commit()
        self.db.refresh(agent)
        
        return agent
    
    def get_agent_workload(self, agent_id: str) -> dict:
        """Get agent's current workload"""
        from app.models.ticket import Ticket
        
        agent = self.get_by_id(agent_id)
        if not agent:
            return {}
        
        tickets = self.db.query(Ticket).filter(
            Ticket.assigned_to == agent.user_id,
            Ticket.status.in_(['Open', 'In Progress', 'Waiting'])
        ).all()
        
        workload = {
            'total': len(tickets),
            'high_priority': sum(1 for t in tickets if t.priority == 'High'),
            'medium_priority': sum(1 for t in tickets if t.priority == 'Medium'),
            'low_priority': sum(1 for t in tickets if t.priority == 'Low'),
            'load_score': sum(3 if t.priority == 'High' else 2 if t.priority == 'Medium' else 1 for t in tickets)
        }
        
        return workload
