## Problem Statement

This app is a URL shortener — it takes long URLs and produces short, shareable codes that redirect to the original. It's built for developers and general users who want clean, trackable links that run locally without any external services.

## Requirements

### Functional
- [x] Feature 1: Shorten a long URL into a unique short code
- [x] Feature 2: Redirect a short code to the original URL and increment click count
- [x] Feature 3: View stats (original URL + click count) for a given short code

### Non-Functional
- Language: Python 3
- No external database (use SQLite)
- Must run locally

## Tech Stack

| Layer     | Choice    |
|-----------|-----------|
| Language  | Python 3  |
| Framework | Flask     |
| Storage   | SQLite    |
| Testing   | pytest    |

## Project Structure

url-shortener/
├── app.py            # Main entry point + Flask app
├── models.py         # Data models (URL entity)
├── routes.py         # API endpoints
├── db.py             # Database setup and connection
├── tests/
│   └── test_app.py   # Unit + integration tests
└── requirements.txt

## Data Model

### Entities
- **URL**: id (INTEGER PK), original_url (TEXT), short_code (TEXT UNIQUE),
           created_at (DATETIME), click_count (INTEGER DEFAULT 0)

## API Contracts

### POST /shorten
- Body:    { "url": "https://example.com" }
- Returns: { "short_code": "abc123", "short_url": "http://localhost:5000/abc123" }
- Errors:  400 if URL is missing or doesn't start with http:// or https://

### GET /:short_code
- Effect:  Redirects (302) to original URL, increments click_count
- Errors:  404 if short_code not found

### GET /stats/:short_code
- Returns: { "original_url": "...", "short_code": "...", "clicks": 42, "created_at": "..." }
- Errors:  404 if short_code not found

## Testing Plan

### Unit Tests
- [x] Shortening a valid URL returns a short code
- [x] Shortening an invalid URL (no http/https) returns 400
- [x] Shortening a missing URL body returns 400

### Integration Tests
- [x] Full flow: shorten → redirect → check stats (click count increments)

### How to Run
pytest tests/ -v

