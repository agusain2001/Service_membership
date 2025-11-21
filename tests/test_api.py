"""
API Tests for Service Membership System
"""
import pytest
from datetime import date, timedelta


class TestMembers:
    """Tests for Member endpoints."""
    
    def test_create_member(self, client):
        """Test creating a new member."""
        response = client.post("/members", json={
            "name": "Jane Doe",
            "phone": "9876543210",
            "email": "jane@example.com"
        })
        assert response.status_code == 201
        data = response.json()
        assert data["name"] == "Jane Doe"
        assert data["phone"] == "9876543210"
        assert data["status"] == "active"
        assert data["total_check_ins"] == 0
    
    def test_create_member_without_name(self, client):
        """Test that name is required."""
        response = client.post("/members", json={"phone": "1234567890"})
        assert response.status_code == 422
    
    def test_create_member_without_phone(self, client):
        """Test that phone is required."""
        response = client.post("/members", json={"name": "Test User"})
        assert response.status_code == 422
    
    def test_create_member_duplicate_phone(self, client, sample_member):
        """Test that duplicate phone numbers are rejected."""
        response = client.post("/members", json={
            "name": "Another User",
            "phone": sample_member["phone"]
        })
        assert response.status_code == 409
    
    def test_list_members(self, client, sample_member):
        """Test listing all members."""
        response = client.get("/members")
        assert response.status_code == 200
        data = response.json()
        assert data["total"] >= 1
        assert len(data["members"]) >= 1
    
    def test_list_members_filter_by_status(self, client, sample_member):
        """Test filtering members by status."""
        response = client.get("/members?status=active")
        assert response.status_code == 200
        data = response.json()
        for member in data["members"]:
            assert member["status"] == "active"
    
    def test_get_member(self, client, sample_member):
        """Test getting a specific member."""
        response = client.get(f"/members/{sample_member['id']}")
        assert response.status_code == 200
        assert response.json()["id"] == sample_member["id"]
    
    def test_get_member_not_found(self, client):
        """Test 404 for non-existent member."""
        response = client.get("/members/99999")
        assert response.status_code == 404


class TestPlans:
    """Tests for Plan endpoints."""
    
    def test_create_plan(self, client):
        """Test creating a new plan."""
        response = client.post("/plans", json={
            "name": "Quarterly Plan",
            "description": "90 days access",
            "price": 249.99,
            "duration_days": 90
        })
        assert response.status_code == 201
        data = response.json()
        assert data["name"] == "Quarterly Plan"
        assert data["duration_days"] == 90
    
    def test_create_plan_invalid_price(self, client):
        """Test that price must be positive."""
        response = client.post("/plans", json={
            "name": "Invalid Plan",
            "price": -10,
            "duration_days": 30
        })
        assert response.status_code == 422
    
    def test_list_plans(self, client, sample_plan):
        """Test listing all plans."""
        response = client.get("/plans")
        assert response.status_code == 200
        data = response.json()
        assert data["total"] >= 1


class TestSubscriptions:
    """Tests for Subscription endpoints."""
    
    def test_create_subscription(self, client, sample_member, sample_plan):
        """Test creating a subscription."""
        start = date.today()
        response = client.post("/subscriptions", json={
            "member_id": sample_member["id"],
            "plan_id": sample_plan["id"],
            "start_date": start.isoformat()
        })
        assert response.status_code == 201
        data = response.json()
        assert data["member_id"] == sample_member["id"]
        # Check end_date is calculated correctly
        expected_end = start + timedelta(days=sample_plan["duration_days"])
        assert data["end_date"] == expected_end.isoformat()
    
    def test_create_subscription_invalid_member(self, client, sample_plan):
        """Test subscription with non-existent member."""
        response = client.post("/subscriptions", json={
            "member_id": 99999,
            "plan_id": sample_plan["id"],
            "start_date": date.today().isoformat()
        })
        assert response.status_code == 404
    
    def test_get_current_subscription(self, client, sample_subscription):
        """Test getting current subscription."""
        member_id = sample_subscription["member_id"]
        response = client.get(f"/members/{member_id}/current-subscription")
        assert response.status_code == 200
        data = response.json()
        assert data["is_active"] == True
    
    def test_get_current_subscription_none(self, client, sample_member):
        """Test when member has no active subscription."""
        response = client.get(f"/members/{sample_member['id']}/current-subscription")
        assert response.status_code == 200
        data = response.json()
        assert data["is_active"] == False


class TestAttendance:
    """Tests for Attendance endpoints."""
    
    def test_check_in_with_active_subscription(self, client, sample_subscription):
        """Test successful check-in."""
        member_id = sample_subscription["member_id"]
        response = client.post("/attendance/check-in", json={
            "member_id": member_id
        })
        assert response.status_code == 201
        data = response.json()
        assert data["success"] == True
        assert data["attendance"]["member_id"] == member_id
    
    def test_check_in_without_subscription(self, client, sample_member):
        """Test check-in fails without active subscription."""
        response = client.post("/attendance/check-in", json={
            "member_id": sample_member["id"]
        })
        assert response.status_code == 400
        assert "No active subscription" in response.json()["detail"]
    
    def test_check_in_increments_counter(self, client, sample_subscription):
        """Test that check-in increments total_check_ins via trigger."""
        member_id = sample_subscription["member_id"]
        
        # Get initial count
        member = client.get(f"/members/{member_id}").json()
        initial_count = member["total_check_ins"]
        
        # Check in
        client.post("/attendance/check-in", json={"member_id": member_id})
        
        # Verify count increased
        member = client.get(f"/members/{member_id}").json()
        assert member["total_check_ins"] == initial_count + 1
    
    def test_get_member_attendance(self, client, sample_subscription):
        """Test getting attendance records for a member."""
        member_id = sample_subscription["member_id"]
        
        # Create some check-ins
        client.post("/attendance/check-in", json={"member_id": member_id})
        client.post("/attendance/check-in", json={"member_id": member_id})
        
        # Get attendance
        response = client.get(f"/members/{member_id}/attendance")
        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 2
        assert len(data["attendances"]) == 2


class TestTrigger:
    """Tests specifically for database trigger functionality."""
    
    def test_trigger_increments_on_multiple_checkins(self, client, sample_subscription):
        """Test trigger works correctly for multiple check-ins."""
        member_id = sample_subscription["member_id"]
        
        # Multiple check-ins
        for i in range(5):
            response = client.post("/attendance/check-in", json={
                "member_id": member_id
            })
            assert response.status_code == 201
        
        # Verify count
        member = client.get(f"/members/{member_id}").json()
        assert member["total_check_ins"] == 5