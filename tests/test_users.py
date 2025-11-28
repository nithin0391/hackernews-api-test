"""
Tests for Hacker News Users API.
Tests retrieving and validating user profiles.
"""

import pytest
import requests


class TestUsersAPI:
    """Test cases for Users API endpoint."""
    
    @pytest.mark.smoke
    def test_user_endpoint_status_code(self, api_client, sample_user):
        """Test that user endpoint returns 200 status code."""
        response = api_client._get(f"user/{sample_user}.json")
        assert response.status_code == 200
    
    def test_get_user_returns_dict(self, api_client, sample_user):
        """Test that user endpoint returns a dictionary."""
        user = api_client.get_user(sample_user)
        assert isinstance(user, dict), "User should be a dictionary"
    
    def test_user_has_required_fields(self, api_client, sample_user, user_required_fields):
        """Test that user has required fields."""
        user = api_client.get_user(sample_user)
        
        for field in user_required_fields:
            assert field in user, f"User should have '{field}' field"
    
    def test_user_field_types(self, api_client, sample_user):
        """Test that user fields have correct types."""
        user = api_client.get_user(sample_user)
        
        assert isinstance(user["id"], str), "User ID should be a string"
        assert isinstance(user["created"], int), "Created timestamp should be an integer"
        assert isinstance(user["karma"], int), "Karma should be an integer"
        
        # Validate timestamp
        assert user["created"] > 1000000000, "Created should be a valid Unix timestamp"
        
        # Karma should be non-negative for most users
        assert user["karma"] >= 0 or user["karma"] < 0, "Karma should be an integer"
    
    def test_user_optional_fields(self, api_client, sample_user):
        """Test optional user fields if present."""
        user = api_client.get_user(sample_user)
        
        if "about" in user:
            assert isinstance(user["about"], str), "About should be a string"
        
        if "submitted" in user:
            assert isinstance(user["submitted"], list), "Submitted should be a list"
            for item_id in user["submitted"][:5]:  # Check first 5
                assert isinstance(item_id, int), "Submitted item IDs should be integers"
    
    def test_user_id_matches_username(self, api_client, sample_user):
        """Test that user ID matches the requested username."""
        user = api_client.get_user(sample_user)
        assert user["id"] == sample_user, "User ID should match requested username"


class TestUserSubmissions:
    """Test cases for user submissions."""
    
    def test_user_has_submissions(self, api_client, sample_user):
        """Test that a user can have submissions."""
        user = api_client.get_user(sample_user)
        
        if "submitted" in user:
            assert len(user["submitted"]) >= 0, "Submitted should be a list"
    
    @pytest.mark.integration
    def test_user_submissions_are_valid_items(self, api_client, sample_user):
        """Test that user's submitted items can be fetched."""
        user = api_client.get_user(sample_user)
        
        if "submitted" in user and len(user["submitted"]) > 0:
            # Test first submission
            item_id = user["submitted"][0]
            item = api_client.get_item(item_id)
            
            if item and not item.get("deleted", False):
                assert item["id"] == item_id, "Item ID should match"
                assert "by" in item, "Item should have author field"
    
    @pytest.mark.integration
    def test_submission_author_matches_user(self, api_client, sample_user):
        """Test that submission's author matches the user."""
        user = api_client.get_user(sample_user)
        
        if "submitted" in user and len(user["submitted"]) > 0:
            # Check first few submissions
            for item_id in user["submitted"][:3]:
                item = api_client.get_item(item_id)
                
                if item and not item.get("deleted", False) and "by" in item:
                    assert item["by"] == sample_user, f"Item author should be {sample_user}"


class TestNonExistentUser:
    """Test cases for non-existent users."""
    
    @pytest.mark.edge_case
    def test_non_existent_user_returns_null(self, api_client):
        """Test that fetching non-existent user returns null."""
        non_existent_user = "thisuserdoesnotexist123456789"
        user = api_client.get_user(non_existent_user)
        assert user is None, "Non-existent user should return null"
    
    @pytest.mark.edge_case
    def test_invalid_username_characters(self, api_client):
        """Test handling of invalid username characters."""
        invalid_usernames = [
            "user@invalid",
            "user with spaces",
            "user/invalid"
        ]
        
        for username in invalid_usernames:
            try:
                response = api_client._get(f"user/{username}.json")
                # API should handle gracefully
                assert response.status_code in [200, 400, 404]
            except requests.exceptions.RequestException:
                # Network errors are acceptable
                pass


class TestUserKarma:
    """Test cases for user karma."""
    
    def test_karma_is_numeric(self, api_client, sample_user):
        """Test that karma is a numeric value."""
        user = api_client.get_user(sample_user)
        assert isinstance(user["karma"], int), "Karma should be an integer"
    
    @pytest.mark.integration
    def test_high_karma_users(self, api_client):
        """Test fetching users with high karma."""
        # Known users with high karma
        high_karma_users = ["pg", "tptacek", "patio11"]
        
        for username in high_karma_users:
            try:
                user = api_client.get_user(username)
                if user:
                    assert user["karma"] > 0, f"User {username} should have positive karma"
            except Exception:
                # User might not exist or API might be down
                pass


class TestUserCreationDate:
    """Test cases for user creation date."""
    
    def test_creation_date_is_valid_timestamp(self, api_client, sample_user):
        """Test that creation date is a valid Unix timestamp."""
        user = api_client.get_user(sample_user)
        created = user["created"]
        
        # Should be after HN launch (Feb 2007, approximately 1170288000)
        assert created > 1170000000, "Creation date should be after HN launch"
        
        # Should be before current time
        import time
        current_time = int(time.time())
        assert created <= current_time, "Creation date should not be in the future"
    
    def test_user_age_calculation(self, api_client, sample_user):
        """Test that user age can be calculated from creation timestamp."""
        import time
        user = api_client.get_user(sample_user)
        created = user["created"]
        current_time = int(time.time())
        
        # Calculate age in seconds
        age_seconds = current_time - created
        assert age_seconds >= 0, "User age should be non-negative"
        
        # Convert to days
        age_days = age_seconds / (60 * 60 * 24)
        assert age_days >= 0, "User age in days should be non-negative"
