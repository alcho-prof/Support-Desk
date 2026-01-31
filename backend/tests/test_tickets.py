"""
Ticket API Tests
"""

import pytest
from fastapi.testclient import TestClient


def get_auth_token(client: TestClient, user_data: dict) -> str:
    """Helper to get auth token"""
    client.post("/api/v1/auth/register", json=user_data)
    login_response = client.post(
        "/api/v1/auth/login",
        data={
            "username": user_data["email"],
            "password": user_data["password"]
        }
    )
    return login_response.json()["access_token"]


def test_create_ticket(client: TestClient, test_user_data, test_ticket_data):
    """Test creating a ticket"""
    token = get_auth_token(client, test_user_data)
    
    response = client.post(
        "/api/v1/tickets",
        json=test_ticket_data,
        headers={"Authorization": f"Bearer {token}"}
    )
    assert response.status_code == 201
    data = response.json()
    assert data["subject"] == test_ticket_data["subject"]
    assert data["description"] == test_ticket_data["description"]
    assert data["status"] == "Open"
    assert "id" in data


def test_get_my_tickets(client: TestClient, test_user_data, test_ticket_data):
    """Test getting user's tickets"""
    token = get_auth_token(client, test_user_data)
    
    # Create a ticket
    client.post(
        "/api/v1/tickets",
        json=test_ticket_data,
        headers={"Authorization": f"Bearer {token}"}
    )
    
    # Get my tickets
    response = client.get(
        "/api/v1/tickets/my-tickets",
        headers={"Authorization": f"Bearer {token}"}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["total"] == 1
    assert len(data["tickets"]) == 1
    assert data["tickets"][0]["subject"] == test_ticket_data["subject"]


def test_get_ticket_by_id(client: TestClient, test_user_data, test_ticket_data):
    """Test getting a specific ticket"""
    token = get_auth_token(client, test_user_data)
    
    # Create a ticket
    create_response = client.post(
        "/api/v1/tickets",
        json=test_ticket_data,
        headers={"Authorization": f"Bearer {token}"}
    )
    ticket_id = create_response.json()["id"]
    
    # Get ticket by ID
    response = client.get(
        f"/api/v1/tickets/{ticket_id}",
        headers={"Authorization": f"Bearer {token}"}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == ticket_id
    assert data["subject"] == test_ticket_data["subject"]


def test_update_ticket_status(client: TestClient, test_user_data, test_ticket_data):
    """Test updating ticket status"""
    token = get_auth_token(client, test_user_data)
    
    # Create a ticket
    create_response = client.post(
        "/api/v1/tickets",
        json=test_ticket_data,
        headers={"Authorization": f"Bearer {token}"}
    )
    ticket_id = create_response.json()["id"]
    
    # Update status
    response = client.post(
        f"/api/v1/tickets/{ticket_id}/status",
        json={"status": "Resolved"},
        headers={"Authorization": f"Bearer {token}"}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "Resolved"


def test_add_message_to_ticket(client: TestClient, test_user_data, test_ticket_data):
    """Test adding a message to a ticket"""
    token = get_auth_token(client, test_user_data)
    
    # Create a ticket
    create_response = client.post(
        "/api/v1/tickets",
        json=test_ticket_data,
        headers={"Authorization": f"Bearer {token}"}
    )
    ticket_id = create_response.json()["id"]
    
    # Add message
    message_data = {"content": "This is a follow-up message"}
    response = client.post(
        f"/api/v1/tickets/{ticket_id}/messages",
        json=message_data,
        headers={"Authorization": f"Bearer {token}"}
    )
    assert response.status_code == 201
    data = response.json()
    assert data["content"] == message_data["content"]
    assert data["ticket_id"] == ticket_id


def test_get_ticket_messages(client: TestClient, test_user_data, test_ticket_data):
    """Test getting ticket messages"""
    token = get_auth_token(client, test_user_data)
    
    # Create a ticket
    create_response = client.post(
        "/api/v1/tickets",
        json=test_ticket_data,
        headers={"Authorization": f"Bearer {token}"}
    )
    ticket_id = create_response.json()["id"]
    
    # Add messages
    client.post(
        f"/api/v1/tickets/{ticket_id}/messages",
        json={"content": "Message 1"},
        headers={"Authorization": f"Bearer {token}"}
    )
    client.post(
        f"/api/v1/tickets/{ticket_id}/messages",
        json={"content": "Message 2"},
        headers={"Authorization": f"Bearer {token}"}
    )
    
    # Get messages
    response = client.get(
        f"/api/v1/tickets/{ticket_id}/messages",
        headers={"Authorization": f"Bearer {token}"}
    )
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 2


def test_unauthorized_ticket_access(client: TestClient, test_user_data, test_ticket_data):
    """Test that users cannot access other users' tickets"""
    # Create first user and ticket
    token1 = get_auth_token(client, test_user_data)
    create_response = client.post(
        "/api/v1/tickets",
        json=test_ticket_data,
        headers={"Authorization": f"Bearer {token1}"}
    )
    ticket_id = create_response.json()["id"]
    
    # Create second user
    other_user = {
        "email": "other@example.com",
        "password": "otherpassword123",
        "first_name": "Other",
        "last_name": "User",
        "user_type": "employee"
    }
    token2 = get_auth_token(client, other_user)
    
    # Try to access first user's ticket
    response = client.get(
        f"/api/v1/tickets/{ticket_id}",
        headers={"Authorization": f"Bearer {token2}"}
    )
    assert response.status_code == 403
