"""Tests for health check endpoint."""

import pytest
from app.config import settings


def test_health_check(client):
    """Test that health check returns healthy status."""
    response = client.get("/api/health")
    
    assert response.status_code == 200
    
    data = response.json()
    assert data["status"] == "healthy"
    assert data["version"] == settings.app_version


def test_health_check_response_format(client):
    """Test that health check response has correct format."""
    response = client.get("/api/health")
    
    data = response.json()
    assert "status" in data
    assert "version" in data
    assert isinstance(data["status"], str)
    assert isinstance(data["version"], str)

