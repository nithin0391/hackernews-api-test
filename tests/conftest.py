"""
Pytest configuration and fixtures for Hacker News API tests.
"""

import pytest
import requests
from typing import Optional


class HackerNewsAPI:
    """Client for interacting with Hacker News API."""
    
    BASE_URL = "https://hacker-news.firebaseio.com/v0"
    
    def __init__(self, timeout: int = 10):
        self.timeout = timeout
        self.session = requests.Session()
    
    def _get(self, endpoint: str) -> requests.Response:
        """Make a GET request to the API."""
        url = f"{self.BASE_URL}/{endpoint}"
        return self.session.get(url, timeout=self.timeout)
    
    def get_top_stories(self) -> list:
        """Get top stories."""
        response = self._get("topstories.json")
        response.raise_for_status()
        return response.json()
    
    def get_new_stories(self) -> list:
        """Get new stories."""
        response = self._get("newstories.json")
        response.raise_for_status()
        return response.json()
    
    def get_best_stories(self) -> list:
        """Get best stories."""
        response = self._get("beststories.json")
        response.raise_for_status()
        return response.json()
    
    def get_ask_stories(self) -> list:
        """Get Ask HN stories."""
        response = self._get("askstories.json")
        response.raise_for_status()
        return response.json()
    
    def get_show_stories(self) -> list:
        """Get Show HN stories."""
        response = self._get("showstories.json")
        response.raise_for_status()
        return response.json()
    
    def get_job_stories(self) -> list:
        """Get job stories."""
        response = self._get("jobstories.json")
        response.raise_for_status()
        return response.json()
    
    def get_item(self, item_id: int) -> Optional[dict]:
        """Get item details by ID."""
        response = self._get(f"item/{item_id}.json")
        response.raise_for_status()
        return response.json()
    
    def get_user(self, username: str) -> Optional[dict]:
        """Get user profile by username."""
        response = self._get(f"user/{username}.json")
        response.raise_for_status()
        return response.json()
    
    def get_max_item(self) -> int:
        """Get the current largest item ID."""
        response = self._get("maxitem.json")
        response.raise_for_status()
        return response.json()
    
    def get_updates(self) -> dict:
        """Get recently changed items and profiles."""
        response = self._get("updates.json")
        response.raise_for_status()
        return response.json()
    
    def close(self):
        """Close the session."""
        self.session.close()


@pytest.fixture(scope="session")
def api_client():
    """Provide an API client for tests."""
    client = HackerNewsAPI()
    yield client
    client.close()


@pytest.fixture(scope="session")
def sample_story_id(api_client):
    """Get a sample story ID from top stories."""
    top_stories = api_client.get_top_stories()
    return top_stories[0] if top_stories else None


@pytest.fixture(scope="session")
def sample_user():
    """Return a known active user for testing."""
    return "pg"  # Paul Graham, founder of YC


@pytest.fixture
def valid_item_types():
    """Return valid item types."""
    return ["story", "comment", "poll", "pollopt", "job"]


@pytest.fixture
def story_required_fields():
    """Return required fields for story items."""
    return ["id", "type", "by", "time", "title"]


@pytest.fixture
def comment_required_fields():
    """Return required fields for comment items."""
    return ["id", "type", "by", "time", "text", "parent"]


@pytest.fixture
def user_required_fields():
    """Return required fields for user profiles."""
    return ["id", "created", "karma"]
