"""Tests for the activities endpoint."""

import pytest


class TestGetActivities:
    """Tests for GET /activities endpoint."""

    def test_get_activities_returns_all_activities(self, client):
        """Test that GET /activities returns all activities."""
        response = client.get("/activities")
        
        assert response.status_code == 200
        activities = response.json()
        
        # Verify all expected activities are present
        expected_activities = [
            "Chess Club",
            "Programming Class",
            "Gym Class",
            "Basketball Team",
            "Soccer Club",
            "Art Club",
            "Drama Club",
            "Debate Club",
            "Science Club"
        ]
        
        for activity_name in expected_activities:
            assert activity_name in activities

    def test_get_activities_returns_correct_structure(self, client):
        """Test that each activity has the required fields."""
        response = client.get("/activities")
        
        assert response.status_code == 200
        activities = response.json()
        
        required_fields = ["description", "schedule", "max_participants", "participants"]
        
        for activity_name, activity_data in activities.items():
            for field in required_fields:
                assert field in activity_data, f"Activity '{activity_name}' missing field '{field}'"
                
            # Verify field types
            assert isinstance(activity_data["description"], str)
            assert isinstance(activity_data["schedule"], str)
            assert isinstance(activity_data["max_participants"], int)
            assert isinstance(activity_data["participants"], list)

    def test_get_activities_participants_are_strings(self, client):
        """Test that all participants in activities are email strings."""
        response = client.get("/activities")
        
        assert response.status_code == 200
        activities = response.json()
        
        for activity_name, activity_data in activities.items():
            participants = activity_data["participants"]
            for participant in participants:
                assert isinstance(participant, str)
                assert "@" in participant, f"Participant '{participant}' doesn't look like an email"

    def test_get_activities_max_participants_is_positive(self, client):
        """Test that max_participants is a positive integer."""
        response = client.get("/activities")
        
        assert response.status_code == 200
        activities = response.json()
        
        for activity_name, activity_data in activities.items():
            max_participants = activity_data["max_participants"]
            assert max_participants > 0, f"Activity '{activity_name}' has non-positive max_participants"

    def test_get_activities_participants_not_exceeding_max(self, client):
        """Test that participant count never exceeds max_participants."""
        response = client.get("/activities")
        
        assert response.status_code == 200
        activities = response.json()
        
        for activity_name, activity_data in activities.items():
            participant_count = len(activity_data["participants"])
            max_participants = activity_data["max_participants"]
            assert participant_count <= max_participants, \
                f"Activity '{activity_name}' exceeds max participants"
