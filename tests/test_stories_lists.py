"""
Tests for Hacker News story list endpoints.
Tests all story list APIs: top, new, best, ask, show, job.
"""

import pytest
import logging

logger = logging.getLogger("tests.items")


class TestTopStories:
    """Test cases for Top Stories API."""
    
    @pytest.mark.smoke
    def test_top_stories_status_code(self, api_client):
        """Test that top stories endpoint returns 200 status code."""
        response = api_client._get("topstories.json")
        assert response.status_code == 200, f"Expected 200, got {response.status_code}"

    @pytest.mark.smoke
    def test_top_stories_returns_list(self, api_client):
        """Test that top stories endpoint returns a list."""
        stories = api_client.get_top_stories()
        assert isinstance(stories, list), "Response should be a list"

    @pytest.mark.assessment_case
    def test_retrieve_top_stories(self,api_client):
        """
        Test Case:
        Retrieving top stories using the Top Stories API.
        Logs the returned story IDs for visibility.
        """

        story_ids = api_client.get_top_stories()

        logger.info("Total top stories retrieved: %d", len(story_ids))
        logger.info("Story IDs: %s", story_ids)

        # Basic contract validations
        assert isinstance(story_ids, list), "Top stories response must be a list"
        assert len(story_ids) > 0, "Top stories list should not be empty"
        assert all(isinstance(sid, int) for sid in story_ids), "All IDs must be integers"

    @pytest.mark.assessment_case
    def test_retrieve_current_top_stories(self, api_client):
        """
        Test Case:
        Retrieving Current  top stories using the Top Stories API.
        Logs the returned story IDs for visibility.
        """

        story_ids = api_client.get_top_stories()

        logger.info("Total top stories retrieved: %d", len(story_ids))
        logger.info("Current Top Story ID: %s", story_ids[0])

        # Basic contract validations
        assert story_ids[0] is not None, "Current Top Story IDs should not be empty"
        assert story_ids[0] > 0, "Current Top stories exists but seems to be empty"

    @pytest.mark.assessment_case
    def test_top_story_first_comment_via_items_api(self, api_client):
        """
        Using the Top Stories API to retrieve a top story,
        then retrieving its first comment using the Items API.
        Handles the case where the first few stories have no comments.
        """
        top_story_ids = api_client.get_top_stories()
        assert top_story_ids, "Expected at least one top story"

        logger.info("Fetched %d top story ids", len(top_story_ids))

        top_story = None
        top_story_id = None

        # Try the first N stories to find one with comments
        for sid in top_story_ids[:10]:
            logger.info("Examining top story candidate id=%s", sid)
            item = api_client.get_item(sid)

            if not item:
                logger.warning("Item %s is null, skipping", sid)
                continue

            if item.get("deleted") or item.get("dead"):
                logger.warning(
                    "Item %s is deleted=%s dead=%s, skipping",
                    sid,
                    item.get("deleted"),
                    item.get("dead"),
                )
                continue

            kids = item.get("kids") or []
            logger.debug("Story %s has %d kids", sid, len(kids))

            if kids:
                top_story_id = sid
                top_story = item
                break

        if not top_story or not top_story.get("kids"):
            logger.warning("No top stories with comments found in first 10 stories")
            pytest.skip("No top stories with comments available at the moment")

        first_comment_id = top_story["kids"][0]
        logger.info(
            "Using story id=%s, first comment id=%s",
            top_story_id,
            first_comment_id,
        )

        comment = api_client.get_item(first_comment_id)

        assert comment is not None, "First comment returned null"
        assert comment.get("type") == "comment", "First child item is not a comment"
        assert (
                comment.get("parent") == top_story_id
        ), "Comment parent does not match story id"

        logger.info(
            "Verified first comment %s for story %s (type=%s)",
            first_comment_id,
            top_story_id,
            comment.get("type"),
        )

    @pytest.mark.edge_case
    def test_top_stories_ids_are_positive(self, api_client):
        story_ids = api_client.get_top_stories()
        assert all(
            sid > 0 for sid in story_ids
        ), "Top story IDs should all be positive integers"

    @pytest.mark.edge_case
    def test_top_stories_contains_integers(self, api_client):
        """Test that top stories list contains only integers."""
        stories = api_client.get_top_stories()
        assert len(stories) > 0, "Stories list should not be empty"
        for story_id in stories[:10]:  # Check first 10
            assert isinstance(story_id, int), f"Story ID {story_id} should be an integer"
            assert story_id > 0, f"Story ID {story_id} should be positive"

    @pytest.mark.edge_case
    def test_top_stories_max_length(self, api_client):
        """Test that top stories list doesn't exceed maximum length."""
        stories = api_client.get_top_stories()
        assert len(stories) <= 500, f"Top stories should not exceed 500 items, got {len(stories)}"

    @pytest.mark.edge_case
    def test_top_stories_not_empty(self, api_client):
        """Test that top stories list is not empty."""
        stories = api_client.get_top_stories()
        assert len(stories) > 0, "Top stories list should contain at least one story"

    @pytest.mark.edge_case
    def test_top_stories_ids_are_unique(self,api_client):
        story_ids = api_client.get_top_stories()
        assert len(story_ids) == len(set(story_ids)), "Top story IDs should be unique"

    @pytest.mark.edge_case
    def test_top_stories_reasonable_length(self,api_client):
        story_ids = api_client.get_top_stories()
        length = len(story_ids)

        assert 0 < length < 5000, (
            f"Top stories length seems unreasonable: {length} "
            "(expected between 1 and 5000)"
        )





class TestNewStories:
    """Test cases for New Stories API."""
    
    @pytest.mark.smoke
    def test_new_stories_status_code(self, api_client):
        """Test that new stories endpoint returns 200 status code."""
        response = api_client._get("newstories.json")
        assert response.status_code == 200

    @pytest.mark.smoke
    def test_new_stories_returns_list(self, api_client):
        """Test that new stories endpoint returns a list."""
        stories = api_client.get_new_stories()
        assert isinstance(stories, list), "Response should be a list"

    @pytest.mark.edge_case
    def test_new_stories_contains_integers(self, api_client):
        """Test that new stories list contains only integers."""
        stories = api_client.get_new_stories()
        assert len(stories) > 0, "Stories list should not be empty"
        for story_id in stories[:10]:
            assert isinstance(story_id, int), f"Story ID {story_id} should be an integer"
            assert story_id > 0, f"Story ID {story_id} should be positive"

    @pytest.mark.edge_case
    def test_new_stories_max_length(self, api_client):
        """Test that new stories list doesn't exceed maximum length."""
        stories = api_client.get_new_stories()
        assert len(stories) <= 500, f"New stories should not exceed 500 items, got {len(stories)}"


class TestBestStories:
    """Test cases for Best Stories API."""
    
    @pytest.mark.smoke
    def test_best_stories_status_code(self, api_client):
        """Test that best stories endpoint returns 200 status code."""
        response = api_client._get("beststories.json")
        assert response.status_code == 200

    @pytest.mark.smoke
    def test_best_stories_returns_list(self, api_client):
        """Test that best stories endpoint returns a list."""
        stories = api_client.get_best_stories()
        assert isinstance(stories, list), "Response should be a list"

    @pytest.mark.edge_case
    def test_best_stories_contains_integers(self, api_client):
        """Test that best stories list contains only integers."""
        stories = api_client.get_best_stories()
        assert len(stories) > 0, "Stories list should not be empty"
        for story_id in stories[:10]:
            assert isinstance(story_id, int), f"Story ID {story_id} should be an integer"
            assert story_id > 0, f"Story ID {story_id} should be positive"

    @pytest.mark.edge_case
    def test_best_stories_max_length(self, api_client):
        """Test that best stories list doesn't exceed maximum length."""
        stories = api_client.get_best_stories()
        assert len(stories) <= 500, f"Best stories should not exceed 500 items, got {len(stories)}"


class TestAskStories:
    """Test cases for Ask HN Stories API."""
    
    @pytest.mark.smoke
    def test_ask_stories_status_code(self, api_client):
        """Test that ask stories endpoint returns 200 status code."""
        response = api_client._get("askstories.json")
        assert response.status_code == 200

    @pytest.mark.smoke
    def test_ask_stories_returns_list(self, api_client):
        """Test that ask stories endpoint returns a list."""
        stories = api_client.get_ask_stories()
        assert isinstance(stories, list), "Response should be a list"

    @pytest.mark.edge_case
    def test_ask_stories_contains_integers(self, api_client):
        """Test that ask stories list contains only integers."""
        stories = api_client.get_ask_stories()
        if len(stories) > 0:
            for story_id in stories[:10]:
                assert isinstance(story_id, int), f"Story ID {story_id} should be an integer"
                assert story_id > 0, f"Story ID {story_id} should be positive"

    @pytest.mark.edge_case
    def test_ask_stories_max_length(self, api_client):
        """Test that ask stories list doesn't exceed maximum length."""
        stories = api_client.get_ask_stories()
        assert len(stories) <= 200, f"Ask stories should not exceed 200 items, got {len(stories)}"


class TestShowStories:
    """Test cases for Show HN Stories API."""
    
    @pytest.mark.smoke
    def test_show_stories_status_code(self, api_client):
        """Test that show stories endpoint returns 200 status code."""
        response = api_client._get("showstories.json")
        assert response.status_code == 200

    @pytest.mark.smoke
    def test_show_stories_returns_list(self, api_client):
        """Test that show stories endpoint returns a list."""
        stories = api_client.get_show_stories()
        assert isinstance(stories, list), "Response should be a list"

    @pytest.mark.edge_case
    def test_show_stories_contains_integers(self, api_client):
        """Test that show stories list contains only integers."""
        stories = api_client.get_show_stories()
        if len(stories) > 0:
            for story_id in stories[:10]:
                assert isinstance(story_id, int), f"Story ID {story_id} should be an integer"
                assert story_id > 0, f"Story ID {story_id} should be positive"

    @pytest.mark.edge_case
    def test_show_stories_max_length(self, api_client):
        """Test that show stories list doesn't exceed maximum length."""
        stories = api_client.get_show_stories()
        assert len(stories) <= 200, f"Show stories should not exceed 200 items, got {len(stories)}"


class TestJobStories:
    """Test cases for Job Stories API."""
    
    @pytest.mark.smoke
    def test_job_stories_status_code(self, api_client):
        """Test that job stories endpoint returns 200 status code."""
        response = api_client._get("jobstories.json")
        assert response.status_code == 200

    @pytest.mark.smoke
    def test_job_stories_returns_list(self, api_client):
        """Test that job stories endpoint returns a list."""
        stories = api_client.get_job_stories()
        assert isinstance(stories, list), "Response should be a list"

    @pytest.mark.edge_case
    def test_job_stories_contains_integers(self, api_client):
        """Test that job stories list contains only integers."""
        stories = api_client.get_job_stories()
        if len(stories) > 0:
            for story_id in stories[:10]:
                assert isinstance(story_id, int), f"Story ID {story_id} should be an integer"
                assert story_id > 0, f"Story ID {story_id} should be positive"

    @pytest.mark.edge_case
    def test_job_stories_max_length(self, api_client):
        """Test that job stories list doesn't exceed maximum length."""
        stories = api_client.get_job_stories()
        assert len(stories) <= 200, f"Job stories should not exceed 200 items, got {len(stories)}"


class TestStoryListsIntegration:
    """Integration tests across different story lists."""
    
    @pytest.mark.integration
    def test_story_ids_are_valid_items(self, api_client):
        """Test that story IDs from top stories can be fetched as items."""
        top_stories = api_client.get_top_stories()
        # Test first 3 stories
        for story_id in top_stories[:3]:
            item = api_client.get_item(story_id)
            assert item is not None, f"Story {story_id} should exist"
            assert item["id"] == story_id, f"Item ID should match requested ID"
    
    @pytest.mark.integration
    def test_stories_below_max_item(self, api_client):
        """Test that all story IDs are less than or equal to max item ID."""
        max_item_id = api_client.get_max_item()
        top_stories = api_client.get_top_stories()
        for story_id in top_stories[:10]:
            assert story_id <= max_item_id, f"Story ID {story_id} should not exceed max item {max_item_id}"
