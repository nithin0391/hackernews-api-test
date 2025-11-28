# HackerNews API Acceptance Tests

This repository contains automated acceptance tests for the public
Hacker News API.

The purpose of this project is to demonstrate:

- API contract testing
- Integration testing between endpoints
- Edge-case handling
- Clean and maintainable test structure

---
## Setup Instructions

### Step 1: Clone the Repository
```
git clone https://github.com/nithin0391/hackernews-api-test.git 
cd hackernews-api-test
```

### Step 2: Create & Activate Virtual Environment (Recommended)

```
python -m venv venv 
source venv/bin/activate
```
if Windows OS : venv\Scripts\activate

### Step 3: Install Dependencies

```
pip install -r requirements.txt
```
---

## Project Structure

```text
hackernews-api-test
├── requirements.txt
├── pytest.ini
└── README.md
├──tests
  ├── conftest.py               # API client & shared fixtures
  ├── test_stories_lists.py     # Tests for top stories
  ├── test_items.py             # Tests for stories & comments
  ├── test_users.py             # Tests for user data

```
---

## Running Test Cases

This project uses `pytest` to execute API tests.

---
### Run Tests asked in Assessment
```
pytest -m assessment_case
```

---
### Run Edge Cases
```
pytest -m edge_case
```

### Run all test cases
```
pytest
```

### Run Smoke Tests
```
pytest -m smoke
```

### Run Integration Tests
```
pytest -m integration
```

---

## APIs Tested

HackerNews public API documentation:  
https://github.com/HackerNews/API

---

## Assessment Requirements Coverage

### ✅ Functional Requirements Implemented

This project implements all required scenarios:

1. Retrieving top stories using the **Top Stories API**
2. Retrieving the current top story using the **Items API**
3. Retrieving the first comment of a top story using the **Items API**
4. Edge-case handling

### ✅ Edge Cases Covered

- Story with no comments (graceful skip)
- Deleted or dead items
- Missing or malformed fields
- Timeout protection
- Defensive schema validation

---

## Covered Scenarios

### ✅ Positive / Functional Tests
- Retrieve top stories (Top Stories API)
- Retrieve the current top story (Items API)
- Retrieve the first comment of a top story (Items API)

### ✅ Edge Case Tests
- Invalid item ID handling
- Stories with no comments
- Deleted / dead items
- Response integrity validation

---

## Tech Stack

- Python 3.10+
- pytest
- requests
- pytest-html (HTML reporting)
- pytest-timeout (timeout protection)
- pytest-xdist (parallel execution)

---
