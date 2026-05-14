"""Tests for the participant deletion endpoint."""

import pytest


class TestRemoveParticipant:
    """Tests for DELETE /activities/{activity_name}/participants endpoint."""

    def test_remove_valid_participant(self, client):
        """Test successful removal of a valid participant."""
        activity = "Chess Club"
        email = "michael@mergington.edu"
        
        response = client.delete(
            f"/activities/{activity}/participants",
            params={"email": email}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "message" in data
        assert email in data["message"]
        assert activity in data["message"]

    def test_remove_participant_from_activity(self, client):
        """Test that removal actually removes the participant."""
        activity = "Programming Class"
        email = "emma@mergington.edu"
        
        # Verify participant exists
        before_response = client.get("/activities")
        participants_before = before_response.json()[activity]["participants"]
        assert email in participants_before
        
        # Remove participant
        delete_response = client.delete(
            f"/activities/{activity}/participants",
            params={"email": email}
        )
        
        assert delete_response.status_code == 200
        
        # Verify participant was removed
        after_response = client.get("/activities")
        participants_after = after_response.json()[activity]["participants"]
        assert email not in participants_after

    def test_remove_from_invalid_activity_returns_404(self, client):
        """Test that removing from invalid activity returns 404."""
        response = client.delete(
            "/activities/NonexistentClub/participants",
            params={"email": "student@mergington.edu"}
        )
        
        assert response.status_code == 404
        data = response.json()
        assert "detail" in data
        assert "Activity not found" in data["detail"]

    def test_remove_nonexistent_participant_returns_404(self, client):
        """Test that removing nonexistent participant returns 404."""
        activity = "Gym Class"
        email = "notarealstudent@mergington.edu"
        
        response = client.delete(
            f"/activities/{activity}/participants",
            params={"email": email}
        )
        
        assert response.status_code == 404
        data = response.json()
        assert "detail" in data
        assert "Participant not found" in data["detail"]

    def test_remove_preserves_other_participants(self, client):
        """Test that removing one participant doesn't affect others."""
        activity = "Chess Club"
        email_to_remove = "michael@mergington.edu"
        
        # Get all participants
        before_response = client.get("/activities")
        all_participants_before = before_response.json()[activity]["participants"].copy()
        other_participants = [e for e in all_participants_before if e != email_to_remove]
        
        # Remove one participant
        client.delete(
            f"/activities/{activity}/participants",
            params={"email": email_to_remove}
        )
        
        # Verify others are still there
        after_response = client.get("/activities")
        participants_after = after_response.json()[activity]["participants"]
        
        for email in other_participants:
            assert email in participants_after

    def test_remove_from_empty_participant_list(self, client):
        """Test that removing from activity with no participants returns 404."""
        activity = "Basketball Team"  # Starts with no participants
        email = "player@mergington.edu"
        
        response = client.delete(
            f"/activities/{activity}/participants",
            params={"email": email}
        )
        
        assert response.status_code == 404

    def test_remove_url_encodes_activity_name(self, client):
        """Test that endpoint works with URL-encoded activity names."""
        activity = "Basketball Team"
        email = "athlete@mergington.edu"
        
        # First sign up the participant
        client.post(
            f"/activities/{activity}/signup",
            params={"email": email}
        )
        
        # Then remove using URL-encoded name
        response = client.delete(
            "/activities/Basketball%20Team/participants",
            params={"email": email}
        )
        
        assert response.status_code == 200

    def test_remove_then_readd_same_participant(self, client):
        """Test that a participant can be removed and added again."""
        activity = "Gym Class"
        email = "john@mergington.edu"
        
        # Remove
        delete_response = client.delete(
            f"/activities/{activity}/participants",
            params={"email": email}
        )
        assert delete_response.status_code == 200
        
        # Verify removed
        check_response = client.get("/activities")
        assert email not in check_response.json()[activity]["participants"]
        
        # Re-add
        signup_response = client.post(
            f"/activities/{activity}/signup",
            params={"email": email}
        )
        assert signup_response.status_code == 200
        
        # Verify re-added
        final_response = client.get("/activities")
        assert email in final_response.json()[activity]["participants"]
