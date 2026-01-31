"""
User API Endpoints
"""

from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import Optional

from app.db.session import get_db
from app.schemas.user import (
    UserCreate, UserUpdate, UserResponse, UserListResponse,
    AgentCreate, AgentUpdate, AgentResponse
)
from app.services.user_service import UserService, AgentService
from app.core.security import get_current_user, require_admin, require_agent
from app.models.user import User

router = APIRouter(prefix="/users", tags=["Users"])


# ============== User Endpoints ==============

@router.get("", response_model=UserListResponse)
async def list_users(
    page: int = Query(1, ge=1),
    per_page: int = Query(20, ge=1, le=100),
    user_type: Optional[str] = None,
    is_active: Optional[bool] = None,
    search: Optional[str] = None,
    current_user: User = Depends(require_admin),
    db: Session = Depends(get_db)
):
    """
    List all users (Admin only).
    
    Supports filtering by user_type, is_active, and search query.
    """
    service = UserService(db)
    skip = (page - 1) * per_page
    
    users, total = service.get_users(
        skip=skip,
        limit=per_page,
        user_type=user_type,
        is_active=is_active,
        search=search
    )
    
    return UserListResponse(
        users=[UserResponse.model_validate(u) for u in users],
        total=total,
        page=page,
        per_page=per_page
    )


@router.get("/{user_id}", response_model=UserResponse)
async def get_user(
    user_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get user by ID.
    
    Regular users can only view their own profile.
    Admins and agents can view any user.
    """
    # Check permissions
    if current_user.id != user_id and current_user.user_type not in ['admin', 'agent']:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied"
        )
    
    service = UserService(db)
    user = service.get_by_id(user_id)
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    return user


@router.post("", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def create_user(
    user_data: UserCreate,
    current_user: User = Depends(require_admin),
    db: Session = Depends(get_db)
):
    """
    Create a new user (Admin only).
    """
    service = UserService(db)
    
    try:
        user = service.create_user(user_data)
        return user
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.patch("/{user_id}", response_model=UserResponse)
async def update_user(
    user_id: str,
    user_data: UserUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Update user information.
    
    Users can update their own profile.
    Admins can update any user.
    """
    # Check permissions
    if current_user.id != user_id and current_user.user_type != 'admin':
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied"
        )
    
    service = UserService(db)
    user = service.update_user(user_id, user_data)
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    return user


@router.delete("/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_user(
    user_id: str,
    current_user: User = Depends(require_admin),
    db: Session = Depends(get_db)
):
    """
    Delete a user (Admin only).
    
    This is a soft delete - the user is deactivated, not removed.
    """
    if current_user.id == user_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot delete your own account"
        )
    
    service = UserService(db)
    success = service.delete_user(user_id)
    
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )


# ============== Agent Endpoints ==============

@router.get("/agents/list", response_model=list[AgentResponse])
async def list_agents(
    category: Optional[str] = None,
    status: Optional[str] = None,
    page: int = Query(1, ge=1),
    per_page: int = Query(20, ge=1, le=100),
    current_user: User = Depends(require_agent),
    db: Session = Depends(get_db)
):
    """
    List all agents (Agents and Admins only).
    """
    service = AgentService(db)
    skip = (page - 1) * per_page
    
    agents, total = service.get_agents(
        category=category,
        status=status,
        skip=skip,
        limit=per_page
    )
    
    return [AgentResponse.model_validate(a) for a in agents]


@router.post("/agents", response_model=AgentResponse, status_code=status.HTTP_201_CREATED)
async def create_agent(
    agent_data: AgentCreate,
    current_user: User = Depends(require_admin),
    db: Session = Depends(get_db)
):
    """
    Create agent profile for a user (Admin only).
    """
    service = AgentService(db)
    
    try:
        agent = service.create_agent(agent_data)
        return agent
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.patch("/agents/{agent_id}", response_model=AgentResponse)
async def update_agent(
    agent_id: str,
    agent_data: AgentUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Update agent profile.
    """
    service = AgentService(db)
    agent = service.get_by_id(agent_id)
    
    if not agent:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Agent not found"
        )
    
    # Check permissions
    if agent.user_id != current_user.id and current_user.user_type != 'admin':
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied"
        )
    
    updated_agent = service.update_agent(agent_id, agent_data)
    return updated_agent


@router.patch("/agents/{agent_id}/status")
async def update_agent_status(
    agent_id: str,
    status: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Update agent status (online, busy, away, offline).
    """
    if status not in ['online', 'busy', 'away', 'offline']:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid status"
        )
    
    service = AgentService(db)
    agent = service.get_by_id(agent_id)
    
    if not agent:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Agent not found"
        )
    
    # Check permissions
    if agent.user_id != current_user.id and current_user.user_type != 'admin':
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied"
        )
    
    updated_agent = service.update_status(agent_id, status)
    return {"message": f"Status updated to {status}"}


@router.get("/agents/{agent_id}/workload")
async def get_agent_workload(
    agent_id: str,
    current_user: User = Depends(require_agent),
    db: Session = Depends(get_db)
):
    """
    Get agent's current workload.
    """
    service = AgentService(db)
    workload = service.get_agent_workload(agent_id)
    
    if not workload:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Agent not found"
        )
    
    return workload
