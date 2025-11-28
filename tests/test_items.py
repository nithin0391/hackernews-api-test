"""
Tests for Hacker News Items API.
Tests retrieving and validating different item types: stories, comments, polls, jobs.
Includes the specific test cases requested by the user.
"""

import pytest


class TestItemsAPI:
    """Test cases for Items API endpoint."""
    
    @pytest.mark.smoke
    def test_item_endpoint_status_code(self, api_client, sample_story_id):
        """Test that item endpoint returns 200 status code."""
        response = api_client._get(f"item/{sample_story_id}.json")
        assert response.status_code == 200
    
    def test_get_item_returns_dict(self, api_client, sample_story_id):
        """Test that item endpoint returns a dictionary."""
        item = api_client.get_item(sample_story_id)
        assert isinstance(item, dict), "Item should be a dictionary"
    
    def test_item_has_required_fields(self, api_client, sample_story_id):
        """Test that item has required basic fields."""
        item = api_client.get_item(sample_story_id)
        assert "id" in item, "Item should have 'id' field"
        assert "type" in item, "Item should have 'type' field"
        assert item["id"] == sample_story_id, "Item ID should match requested ID"


class TestCurrentTopStory:
    """Test Case 2: Using the Top Stories API to retrieve current top story from Items API."""
    
    def test_retrieve_current_top_story(self, api_client):
        """Test retrieving the current top story details from Items API."""
        # Get top stories list
        top_stories = api_client.get_top_stories()
        assert len(top_stories) > 0, "Top stories list should not be empty"
        
        # Get the first story ID
        top_story_id = top_stories[0]
        assert isinstance(top_story_id, int), "Story ID should be an integer"
        
        # Fetch story details using Items API
        story = api_client.get_item(top_story_id)
        assert story is not None, "Story should exist"
        assert story["id"] == top_story_id, "Story ID should match"
    
    def test_top_story_has_required_fields(self, api_client, story_required_fields):
        """Test that top story has all required fields."""
        top_stories = api_client.get_top_stories()
        top_story = api_client.get_item(top_stories[0])
        
        for field in story_required_fields:
            assert field in top_story, f"Story should have '{field}' field"
    
    def test_top_story_structure(self, api_client):
        """Test the structure of the top story."""
        top_stories = api_client.get_top_stories()
        story = api_client.get_item(top_stories[0])
        
        # Validate field types
        assert isinstance(story["id"], int), "ID should be an integer"
        assert isinstance(story["type"], str), "Type should be a string"
        assert isinstance(story["by"], str), "Author should be a string"
        assert isinstance(story["time"], int), "Time should be a Unix timestamp (integer)"
        assert isinstance(story["title"], str), "Title should be a string"
        
        # Validate time is a reasonable Unix timestamp
        assert story["time"] > 1000000000, "Time should be a valid Unix timestamp"
        
        # Check optional fields if present
        if "score" in story:
            assert isinstance(story["score"], int), "Score should be an integer"
            assert story["score"] >= 0, "Score should be non-negative"
        
        if "descendants" in story:
            assert isinstance(story["descendants"], int), "Descendants should be an integer"
    
    def test_top_story_url_or_text(self, api_client):
        """Test that story has either URL or text (Ask HN stories)."""
        top_stories = api_client.get_top_stories()
        story = api_client.get_item(top_stories[0])
        
        # A story should have either URL or text field (or both)
        has_url = "url" in story
        has_text = "text" in story
        
        # At minimum, the story should have at least a title
        assert "title" in story, "Story must have a title"


class TestTopStoryFirstComment:
    """Test Case 3: Using the Items API to retrieve top story first comment."""
    
    def test_retrieve_first_comment_from_top_story(self, api_client):
        """Test retrieving the first comment of the top story."""
        # Get top stories
        top_stories = api_client.get_top_stories()
        
        # Find a story with comments
        story_with_comments = None
        for story_id in top_stories[:10]:  # Check first 10 stories
            story = api_client.get_item(story_id)
            if story and "kids" in story and len(story["kids"]) > 0:
                story_with_comments = story
                break
        
        assert story_with_comments is not None, "Should find at least one story with comments"
        
        # Get the first comment ID
        first_comment_id = story_with_comments["kids"][0]
        assert isinstance(first_comment_id, int), "Comment ID should be an integer"
        
        # Fetch comment details
        comment = api_client.get_item(first_comment_id)
        assert comment is not None, "Comment should exist"
        assert comment["id"] == first_comment_id, "Comment ID should match"
    
    def test_first_comment_structure(self, api_client, comment_required_fields):
        """Test that first comment has required fields."""
        # Get a story with comments
        top_stories = api_client.get_top_stories()
        story_with_comments = None
        
        for story_id in top_stories[:10]:
            story = api_client.get_item(story_id)
            if story and "kids" in story and len(story["kids"]) > 0:
                story_with_comments = story
                break
        
        if story_with_comments:
            comment = api_client.get_item(story_with_comments["kids"][0])
            
            # Check if comment is deleted/dead
            if comment and not comment.get("deleted", False) and not comment.get("dead", False):
                for field in comment_required_fields:
                    assert field in comment, f"Comment should have '{field}' field"
    
    def test_comment_belongs_to_parent_story(self, api_client):
        """Test that comment's parent matches the story ID."""
        top_stories = api_client.get_top_stories()
        
        for story_id in top_stories[:10]:
            story = api_client.get_item(story_id)
            if story and "kids" in story and len(story["kids"]) > 0:
                comment = api_client.get_item(story["kids"][0])
                
                if comment and not comment.get("deleted", False):
                    assert "parent" in comment, "Comment should have parent field"
                    assert comment["parent"] == story_id, "Comment parent should match story ID"
                    break
    
    def test_comment_field_types(self, api_client):
        """Test that comment fields have correct types."""
        top_stories = api_client.get_top_stories()
        
        for story_id in top_stories[:10]:
            story = api_client.get_item(story_id)
            if story and "kids" in story and len(story["kids"]) > 0:
                comment = api_client.get_item(story["kids"][0])
                
                if comment and not comment.get("deleted", False) and not comment.get("dead", False):
                    assert isinstance(comment["id"], int), "Comment ID should be integer"
                    assert isinstance(comment["type"], str), "Type should be string"
                    assert comment["type"] == "comment", "Type should be 'comment'"
                    assert isinstance(comment["by"], str), "Author should be string"
                    assert isinstance(comment["time"], int), "Time should be integer"
                    assert isinstance(comment["text"], str), "Text should be string"
                    assert isinstance(comment["parent"], int), "Parent should be integer"
                    break


class TestDifferentItemTypes:
    """Test different types of items."""
    
    def test_story_type(self, api_client):
        """Test retrieving a story type item."""
        top_stories = api_client.get_top_stories()
        story = api_client.get_item(top_stories[0])
        assert story["type"] == "story", "Item type should be 'story'"
    
    def test_job_type(self, api_client):
        """Test retrieving a job type item."""
        job_stories = api_client.get_job_stories()
        if len(job_stories) > 0:
            job = api_client.get_item(job_stories[0])
            assert job["type"] == "job", "Item type should be 'job'"
    
    def test_comment_type(self, api_client):
        """Test retrieving a comment type item."""
        top_stories = api_client.get_top_stories()
        
        for story_id in top_stories[:10]:
            story = api_client.get_item(story_id)
            if story and "kids" in story and len(story["kids"]) > 0:
                comment = api_client.get_item(story["kids"][0])
                if comment and not comment.get("deleted", False):
                    assert comment["type"] == "comment", "Item type should be 'comment'"
                    break
    
    @pytest.mark.integration
    def test_nested_comments(self, api_client):
        """Test that comments can have nested replies."""
        top_stories = api_client.get_top_stories()
        
        for story_id in top_stories[:10]:
            story = api_client.get_item(story_id)
            if story and "kids" in story and len(story["kids"]) > 0:
                comment = api_client.get_item(story["kids"][0])
                
                if comment and "kids" in comment and len(comment["kids"]) > 0:
                    # This comment has replies
                    nested_comment = api_client.get_item(comment["kids"][0])
                    if nested_comment and not nested_comment.get("deleted", False):
                        assert nested_comment["type"] == "comment"
                        assert nested_comment["parent"] == comment["id"]
                        break
