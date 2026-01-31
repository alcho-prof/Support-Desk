"""
Ticket API Endpoints
"""

from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import Optional

from app.db.session import get_db
from app.schemas.ticket import (
    TicketCreate, TicketUpdate, TicketResponse, TicketListResponse,
    TicketDetailResponse, TicketAssign, TicketStatusUpdate,
    MessageCreate, MessageResponse, TicketStats
)
from app.services.ticket_service import TicketService, MessageService
from app.core.security import get_current_user, require_agent, require_admin
from app.models.user import User

router = APIRouter(prefix="/tickets", tags=["Tickets"])


# ============== Ticket Endpoints ==============

@router.get("", response_model=TicketListResponse)
async def list_tickets(
    page: int = Query(1, ge=1),
    per_page: int = Query(20, ge=1, le=100),
    status: Optional[str] = None,
    category: Optional[str] = None,
    priority: Optional[str] = None,
    search: Optional[str] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    List tickets.
    
    - Regular users: See only their own tickets
    - Agents: See tickets in their queue and unassigned
    - Admins: See all tickets
    """
    service = TicketService(db)
    skip = (page - 1) * per_page
    
    # Filter based on user role
    created_by = None
    if current_user.user_type in ['employee', 'client']:
        created_by = current_user.id
    
    tickets, total = service.get_tickets(
        skip=skip,
        limit=per_page,
        status=status,
        category=category,
        priority=priority,
        created_by=created_by,
        search=search
    )
    
    # Enrich with creator/assignee names
    ticket_responses = []
    for ticket in tickets:
        response = TicketResponse.model_validate(ticket)
        if ticket.creator:
            response.creator_name = ticket.creator.full_name
        if ticket.assignee:
            response.assignee_name = ticket.assignee.full_name
        response.message_count = len(ticket.messages)
        ticket_responses.append(response)
    
    return TicketListResponse(
        tickets=ticket_responses,
        total=total,
        page=page,
        per_page=per_page
    )


@router.get("/my-tickets", response_model=TicketListResponse)
async def get_my_tickets(
    page: int = Query(1, ge=1),
    per_page: int = Query(20, ge=1, le=100),
    status: Optional[str] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get current user's tickets.
    """
    service = TicketService(db)
    skip = (page - 1) * per_page
    
    tickets, total = service.get_tickets(
        skip=skip,
        limit=per_page,
        status=status,
        created_by=current_user.id
    )
    
    ticket_responses = []
    for ticket in tickets:
        response = TicketResponse.model_validate(ticket)
        if ticket.assignee:
            response.assignee_name = ticket.assignee.full_name
        response.message_count = len(ticket.messages)
        ticket_responses.append(response)
    
    return TicketListResponse(
        tickets=ticket_responses,
        total=total,
        page=page,
        per_page=per_page
    )


@router.get("/queue", response_model=TicketListResponse)
async def get_agent_queue(
    page: int = Query(1, ge=1),
    per_page: int = Query(20, ge=1, le=100),
    current_user: User = Depends(require_agent),
    db: Session = Depends(get_db)
):
    """
    Get agent's ticket queue (Agents and Admins only).
    """
    service = TicketService(db)
    skip = (page - 1) * per_page
    
    tickets, total = service.get_agent_queue(
        agent_user_id=current_user.id,
        skip=skip,
        limit=per_page
    )
    
    ticket_responses = []
    for ticket in tickets:
        response = TicketResponse.model_validate(ticket)
        if ticket.creator:
            response.creator_name = ticket.creator.full_name
        response.message_count = len(ticket.messages)
        ticket_responses.append(response)
    
    return TicketListResponse(
        tickets=ticket_responses,
        total=total,
        page=page,
        per_page=per_page
    )


@router.get("/unassigned")
async def get_unassigned_tickets(
    category: Optional[str] = None,
    current_user: User = Depends(require_agent),
    db: Session = Depends(get_db)
):
    """
    Get unassigned tickets (Agents and Admins only).
    """
    service = TicketService(db)
    tickets = service.get_unassigned_tickets(category=category)
    
    return [
        {
            "id": t.id,
            "subject": t.subject,
            "category": t.category,
            "priority": t.priority,
            "created_at": t.created_at,
            "creator_name": t.creator.full_name if t.creator else None
        }
        for t in tickets
    ]


@router.get("/stats", response_model=TicketStats)
async def get_ticket_stats(
    current_user: User = Depends(require_agent),
    db: Session = Depends(get_db)
):
    """
    Get ticket statistics (Agents and Admins only).
    """
    service = TicketService(db)
    return service.get_ticket_stats()


@router.get("/{ticket_id}", response_model=TicketDetailResponse)
async def get_ticket(
    ticket_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get ticket details with messages.
    """
    service = TicketService(db)
    message_service = MessageService(db)
    
    ticket = service.get_by_id(ticket_id)
    if not ticket:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Ticket not found"
        )
    
    # Check permissions
    if current_user.user_type in ['employee', 'client']:
        if ticket.created_by != current_user.id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Access denied"
            )
    
    # Get messages (include internal only for agents/admins)
    include_internal = current_user.user_type in ['agent', 'admin']
    messages = message_service.get_ticket_messages(ticket_id, include_internal)
    
    response = TicketDetailResponse.model_validate(ticket)
    if ticket.creator:
        response.creator_name = ticket.creator.full_name
    if ticket.assignee:
        response.assignee_name = ticket.assignee.full_name
    
    # Add messages with sender names
    response.messages = []
    for msg in messages:
        msg_response = MessageResponse.model_validate(msg)
        if msg.sender:
            msg_response.sender_name = msg.sender.full_name
        response.messages.append(msg_response)
    
    return response


@router.post("", response_model=TicketResponse, status_code=status.HTTP_201_CREATED)
async def create_ticket(
    ticket_data: TicketCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Create a new support ticket.
    
    AI will automatically classify the category and priority if not provided.
    """
    service = TicketService(db)
    
    # TODO: Call AI classification agent here
    # ai_classification = await classify_ticket(ticket_data.subject, ticket_data.description)
    ai_classification = None  # Placeholder
    
    ticket = service.create_ticket(
        ticket_data=ticket_data,
        user_id=current_user.id,
        ai_classification=ai_classification
    )
    
    response = TicketResponse.model_validate(ticket)
    response.creator_name = current_user.full_name
    
    return response


@router.patch("/{ticket_id}", response_model=TicketResponse)
async def update_ticket(
    ticket_id: str,
    ticket_data: TicketUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Update a ticket.
    """
    service = TicketService(db)
    ticket = service.get_by_id(ticket_id)
    
    if not ticket:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Ticket not found"
        )
    
    # Check permissions
    if current_user.user_type in ['employee', 'client']:
        if ticket.created_by != current_user.id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Access denied"
            )
    
    updated_ticket = service.update_ticket(ticket_id, ticket_data, current_user.id)
    return updated_ticket


@router.post("/{ticket_id}/assign", response_model=TicketResponse)
async def assign_ticket(
    ticket_id: str,
    assign_data: TicketAssign,
    current_user: User = Depends(require_agent),
    db: Session = Depends(get_db)
):
    """
    Assign ticket to an agent (Agents and Admins only).
    """
    service = TicketService(db)
    
    ticket = service.assign_ticket(
        ticket_id=ticket_id,
        agent_user_id=assign_data.agent_id,
        assigner_id=current_user.id
    )
    
    if not ticket:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Ticket not found"
        )
    
    return ticket


@router.post("/{ticket_id}/status", response_model=TicketResponse)
async def update_ticket_status(
    ticket_id: str,
    status_data: TicketStatusUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Update ticket status.
    """
    service = TicketService(db)
    ticket = service.get_by_id(ticket_id)
    
    if not ticket:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Ticket not found"
        )
    
    # Check permissions
    if current_user.user_type in ['employee', 'client']:
        if ticket.created_by != current_user.id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Access denied"
            )
    
    updated_ticket = service.update_status(ticket_id, status_data.status.value, current_user.id)
    
    # Add comment as a message if provided
    if status_data.comment:
        message_service = MessageService(db)
        message_service.create_message(
            ticket_id=ticket_id,
            sender_id=current_user.id,
            message_data=MessageCreate(content=f"Status changed to {status_data.status.value}: {status_data.comment}"),
            sender_type='agent' if current_user.user_type in ['agent', 'admin'] else 'customer'
        )
    
    return updated_ticket


@router.post("/{ticket_id}/close", response_model=TicketResponse)
async def close_ticket(
    ticket_id: str,
    current_user: User = Depends(require_agent),
    db: Session = Depends(get_db)
):
    """
    Close a ticket (Agents and Admins only).
    """
    service = TicketService(db)
    ticket = service.close_ticket(ticket_id, current_user.id)
    
    if not ticket:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Ticket not found"
        )
    
    return ticket


# ============== Message Endpoints ==============

@router.get("/{ticket_id}/messages", response_model=list[MessageResponse])
async def get_ticket_messages(
    ticket_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get all messages for a ticket.
    """
    ticket_service = TicketService(db)
    message_service = MessageService(db)
    
    ticket = ticket_service.get_by_id(ticket_id)
    if not ticket:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Ticket not found"
        )
    
    # Check permissions
    if current_user.user_type in ['employee', 'client']:
        if ticket.created_by != current_user.id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Access denied"
            )
    
    include_internal = current_user.user_type in ['agent', 'admin']
    messages = message_service.get_ticket_messages(ticket_id, include_internal)
    
    responses = []
    for msg in messages:
        response = MessageResponse.model_validate(msg)
        if msg.sender:
            response.sender_name = msg.sender.full_name
        responses.append(response)
    
    return responses


@router.post("/{ticket_id}/messages", response_model=MessageResponse, status_code=status.HTTP_201_CREATED)
async def create_message(
    ticket_id: str,
    message_data: MessageCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Add a message to a ticket.
    """
    ticket_service = TicketService(db)
    message_service = MessageService(db)
    
    ticket = ticket_service.get_by_id(ticket_id)
    if not ticket:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Ticket not found"
        )
    
    # Check permissions
    if current_user.user_type in ['employee', 'client']:
        if ticket.created_by != current_user.id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Access denied"
            )
        # Customers can't create internal notes
        message_data.is_internal = False
    
    sender_type = 'agent' if current_user.user_type in ['agent', 'admin'] else 'customer'
    
    message = message_service.create_message(
        ticket_id=ticket_id,
        sender_id=current_user.id,
        message_data=message_data,
        sender_type=sender_type
    )
    
    response = MessageResponse.model_validate(message)
    response.sender_name = current_user.full_name
    
    return response
