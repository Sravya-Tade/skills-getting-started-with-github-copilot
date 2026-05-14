"""Tests for the signup endpoint."""

import pytest


class TestSignup:
    """Tests for POST /activities/{activity_name}/signup endpoint."""

    def test_signup_valid_email_and_activity(self, client):
        """Test successful signup with valid email and activity."""
        response = client.post(
            "/activities/Basketball Team/signup",
            params={"email": "student@mergington.edu"}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "message" in data
        assert "student@mergington.edu" in data["message"]
        assert "Basketball Team" in data["message"]

    def test_signup_adds_participant_to_activity(self, client):
        """Test that signup actually adds the participant to the activity."""
        email = "newstudent@mergington.edu"
        activity = "Soccer Club"
        
        # Get initial state
        initial_response = client.get("/activities")
        initial_participants = initial_response.json()[activity]["participants"]
        initial_count = len(initial_participants)
        
        # Sign up
        signup_response = client.post(
            f"/activities/{activity}/signup",
            params={"email": email}
        )
        
        assert signup_response.status_code == 200
        
        # Verify participant was added
        final_response = client.get("/activities")
        final_participants = final_response.json()[activity]["participants"]
        
        assert email in final_participants
        assert len(final_participants) == initial_count + 1

    def test_signup_invalid_activity_returns_404(self, client):
        """Test that signup with invalid activity returns 404."""
        response = client.post(
            "/activities/NonexistentClub/signup",
            params={"email": "student@mergington.edu"}
        )
        
        assert response.status_code == 404
        data = response.json()
        assert "detail" in data
        assert "Activity not found" in data["detail"]

    def test_signup_duplicate_email_returns_400(self, client):
        """Test that signup with duplicate email returns 400."""
        # Try to sign up someone already in Chess Club
        response = client.post(
            "/activities/Chess Club/signup",
            params={"email": "michael@mergington.edu"}
        )
        
        assert response.status_code == 400
        data = response.json()
        assert "detail" in data
        assert "already signed up" in data["detail"].lower()

    def test_signup_preserves_existing_participants(self, client):
        """Test that signup doesn't remove existing participants."""
        activity = "Art Club"
        new_email = "artiststudent@mergington.edu"
        
        # Get existing participants
        before_response = client.get("/activities")
        existing_participants = before_response.json()[activity]["participants"].copy()
        
        # Sign up new participant
        client.post(
            f"/activities/{activity}/signup",
            params={"email": new_email}
        )
        
        # Verify existing participants still there
        after_response = client.get("/activities")
        participants_after = after_response.json()[activity]["participants"]
        
        for participant in existing_participants:
            assert participant in participants_after

    def test_signup_url_encodes_activity_name(self, client):
        """Test that endpoint works with URL-encoded activity names."""
        response = client.post(
            "/activities/Basketball%20Team/signup",
            params={"email": "athlete@mergington.edu"}
        )
        
        assert response.status_code == 200
        
        # Verify it was added correctly
        activities_response = client.get("/activities")
        assert "athlete@mergington.edu" in activities_response.json()["Basketball Team"]["participants"]

    def test_signup_multiple_students_same_activity(self, client):
        """Test that multiple different students can sign up for the same activity."""
        activity = "Drama Club"
        
        emails = ["actor1@mergington.edu", "actor2@mergington.edu", "actor3@mergington.edu"]
        
        for email in emails:
            response = client.post(
                f"/activities/{activity}/signup",
                params={"email": email}
            )
            assert response.status_code == 200
        
        # Verify all were added
        activities_response = client.get("/activities")
        participants = activities_response.json()[activity]["participants"]
        
        for email in emails:
            assert email in participants
