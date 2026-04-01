# API Endpoint Testing Guide

## Complete Testing Workflow

This guide walks through testing all 6 endpoints in the correct order as they would be used in the frontend.

---

## 1. Screen 1: POST /api/profile/onboarding

### Test the onboarding preferences endpoint

```bash
curl -X POST http://localhost:8000/api/profile/onboarding \
  -H "Content-Type: application/json" \
  -d '{
    "country": "United States",
    "ott_services": ["Netflix", "Prime Video", "HBO Max"],
    "languages": ["English", "Spanish"],
    "genres": ["Sci-Fi", "Thriller", "Drama"],
    "content_types": ["movie", "series"]
  }'
```

### Expected Response (save the `user_id` for subsequent requests)

```json
{
  "user_id": "550e8400-e29b-41d4-a716-446655440000",
  "step": "onboarding",
  "message": "Preferences saved successfully"
}
```

### Using Swagger UI

1. Go to http://localhost:8000/docs
2. Click on `POST /api/profile/onboarding`
3. Click "Try it out"
4. Fill in the request body
5. Click "Execute"

---

## 2. Screen 2: POST /api/profile/psychometric

### Test the psychometric assessment endpoint

Replace `<USER_ID>` with the ID from Step 1:

```bash
curl -X POST http://localhost:8000/api/profile/psychometric \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": "<USER_ID>",
    "answers": [
      {
        "question_id": "q1",
        "answer_id": "a1"
      },
      {
        "question_id": "q2",
        "answer_id": "a3"
      },
      {
        "question_id": "q3",
        "answer_id": "a2"
      }
    ]
  }'
```

### Example with Real User ID

```bash
curl -X POST http://localhost:8000/api/profile/psychometric \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": "550e8400-e29b-41d4-a716-446655440000",
    "answers": [
      {"question_id": "q1", "answer_id": "a1"},
      {"question_id": "q2", "answer_id": "a3"},
      {"question_id": "q3", "answer_id": "a2"}
    ]
  }'
```

### Expected Response

```json
{
  "user_id": "550e8400-e29b-41d4-a716-446655440000",
  "step": "psychometric",
  "message": "Assessment completed successfully",
  "traits": [
    {
      "trait": "introverted",
      "score": 0.65
    },
    {
      "trait": "analytical",
      "score": 0.78
    }
  ]
}
```

---

## 3. Screen 3: POST /api/profile/title-feedback

### Test the title feedback endpoint

```bash
curl -X POST http://localhost:8000/api/profile/title-feedback \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": "550e8400-e29b-41d4-a716-446655440000",
    "feedbacks": [
      {
        "title": "Inception",
        "feedback_type": "interested",
        "reason": "Love mind-bending sci-fi"
      },
      {
        "title": "Avengers: Endgame",
        "feedback_type": "interested",
        "reason": "Epic action sequences"
      },
      {
        "title": "The Notebook",
        "feedback_type": "not-for-me",
        "reason": "Too much romance"
      },
      {
        "title": "Oppenheimer",
        "feedback_type": "interested",
        "reason": "Historical drama"
      },
      {
        "title": "Barbie",
        "feedback_type": "watched-already",
        "reason": "Already seen in theater"
      }
    ]
  }'
```

### Expected Response

```json
{
  "user_id": "550e8400-e29b-41d4-a716-446655440000",
  "step": "title-feedback",
  "message": "Feedback recorded successfully",
  "feedback_count": 5
}
```

---

## 4. Screen 4: POST /api/profile/confirm

### Test the profile confirmation endpoint

```bash
curl -X POST http://localhost:8000/api/profile/confirm \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": "550e8400-e29b-41d4-a716-446655440000"
  }'
```

### Expected Response

```json
{
  "user_id": "550e8400-e29b-41d4-a716-446655440000",
  "step": "confirm",
  "message": "Profile confirmed. Ready for recommendations!",
  "profile_complete": true
}
```

### Troubleshooting

If you get `profile_complete: false`, ensure you've completed steps 1-3 with the same user ID.

---

## 5. Screen 5: POST /api/recommendations

### Test the recommendation generation endpoint

```bash
curl -X POST http://localhost:8000/api/recommendations \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": "550e8400-e29b-41d4-a716-446655440000"
  }'
```

### Expected Response (with 3 sample movies)

```json
{
  "user_id": "550e8400-e29b-41d4-a716-446655440000",
  "generated_at": "2024-01-15T15:30:45.123456Z",
  "total_count": 3,
  "recommendations": [
    {
      "id": "rec-1",
      "rank": 1,
      "match_score": 100,
      "movie": {
        "id": "mov-1",
        "title": "Inception",
        "year": 2010,
        "runtime": 148,
        "genres": ["Action", "Sci-Fi", "Thriller"],
        "rating": 8.8,
        "content_rating": "PG-13",
        "directors": ["Christopher Nolan"],
        "cast": ["Leonardo DiCaprio", "Marion Cotillard", "Tom Hardy"],
        "language": "English",
        "poster_url": "https://m.media-amazon.com/images/...",
        "backdrop_url": "https://example.com/inception-backdrop.jpg",
        "available_on": [
          {
            "name": "Netflix",
            "logo": "🎬",
            "url": "https://netflix.com/inception",
            "region": "US"
          },
          {
            "name": "Prime Video",
            "logo": "📺",
            "url": "https://prime.video/inception",
            "region": "US"
          }
        ],
        "imdb_id": "tt1375666",
        "tmdb_id": "27205"
      },
      "explanations": [
        {
          "explanation_type": "genre-match",
          "text": "Matches your interest in Action, Sci-Fi, Thriller",
          "confidence": 0.9
        },
        {
          "explanation_type": "rating-match",
          "text": "Highly rated by users with similar preferences",
          "confidence": 0.78
        }
      ]
    }
  ]
}
```

### With jq (parse JSON nicely)

```bash
curl -s -X POST http://localhost:8000/api/recommendations \
  -H "Content-Type: application/json" \
  -d '{"user_id": "550e8400-e29b-41d4-a716-446655440000"}' | jq '.'
```

---

## 6. User Feedback: POST /api/feedback

### Test the feedback submission endpoint

```bash
curl -X POST http://localhost:8000/api/feedback \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": "550e8400-e29b-41d4-a716-446655440000",
    "recommendation_id": "rec-1",
    "feedback_type": "interested",
    "notes": "Adding to my watchlist"
  }'
```

### Expected Response

```json
{
  "user_id": "550e8400-e29b-41d4-a716-446655440000",
  "recommendation_id": "rec-1",
  "feedback_type": "interested",
  "message": "Feedback recorded successfully",
  "recorded_at": "2024-01-15T15:31:20.456789Z"
}
```

### Test Multiple Feedbacks

```bash
# Feedback type: "interested"
curl -X POST http://localhost:8000/api/feedback \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": "550e8400-e29b-41d4-a716-446655440000",
    "recommendation_id": "rec-1",
    "feedback_type": "interested"
  }'

# Feedback type: "not-for-me"
curl -X POST http://localhost:8000/api/feedback \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": "550e8400-e29b-41d4-a716-446655440000",
    "recommendation_id": "rec-2",
    "feedback_type": "not-for-me",
    "notes": "Not really into this genre"
  }'

# Feedback type: "watched-already"
curl -X POST http://localhost:8000/api/feedback \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": "550e8400-e29b-41d4-a716-446655440000",
    "recommendation_id": "rec-3",
    "feedback_type": "watched-already",
    "notes": "Watched on Netflix last week"
  }'
```

---

## Additional Endpoints

### GET /health - Health Check

```bash
curl http://localhost:8000/health
```

Response:
```json
{
  "success": true,
  "data": {
    "status": "healthy",
    "database": "connected",
    "timestamp": "2024-01-15T15:32:00Z"
  }
}
```

### GET /api/feedback/{user_id}/history - Feedback History

```bash
curl http://localhost:8000/api/feedback/550e8400-e29b-41d4-a716-446655440000/history?limit=10
```

### GET / - Root Endpoint

```bash
curl http://localhost:8000/
```

Response shows available endpoints overview.

---

## Using Postman (Alternative)

### Import Collection

1. Open Postman
2. Create new environment with variable:
   - Name: `base_url` = `http://localhost:8000`
   - Name: `user_id` = (save from first response)

3. Create requests:
   ```
   POST {{base_url}}/api/profile/onboarding
   ```

### Test Flow in Postman

1. Run Onboarding request
2. Copy `user_id` from response → Set environment variable
3. Run Psychometric request (uses `{{user_id}}`)
4. Run Title Feedback request
5. Run Confirm request
6. Run Recommendations request
7. Run Feedback requests

---

## Bulk Testing with Python

```python
import requests
import json

BASE_URL = "http://localhost:8000"

# 1. Onboarding
response = requests.post(
    f"{BASE_URL}/api/profile/onboarding",
    json={
        "country": "US",
        "ott_services": ["Netflix"],
        "languages": ["English"],
        "genres": ["Sci-Fi"],
        "content_types": ["movie"]
    }
)
user_data = response.json()
user_id = user_data['user_id']
print(f"Created user: {user_id}")

# 2. Psychometric
response = requests.post(
    f"{BASE_URL}/api/profile/psychometric",
    json={
        "user_id": user_id,
        "answers": [
            {"question_id": "q1", "answer_id": "a1"}
        ]
    }
)
print(f"Assessment: {response.json()['message']}")

# 3. Title Feedback
response = requests.post(
    f"{BASE_URL}/api/profile/title-feedback",
    json={
        "user_id": user_id,
        "feedbacks": [
            {"title": "Inception", "feedback_type": "interested"}
        ]
    }
)
print(f"Feedback: {response.json()['message']}")

# 4. Confirm
response = requests.post(
    f"{BASE_URL}/api/profile/confirm",
    json={"user_id": user_id}
)
print(f"Confirm: {response.json()['message']}")

# 5. Recommendations
response = requests.post(
    f"{BASE_URL}/api/recommendations",
    json={"user_id": user_id}
)
recs = response.json()
print(f"Recommendations: {recs['total_count']} movies generated")

# 6. Feedback on first recommendation
if recs['recommendations']:
    rec_id = recs['recommendations'][0]['id']
    response = requests.post(
        f"{BASE_URL}/api/feedback",
        json={
            "user_id": user_id,
            "recommendation_id": rec_id,
            "feedback_type": "interested"
        }
    )
    print(f"Feedback submitted: {response.json()['message']}")
```

---

## Error Testing

### Missing Required Fields

```bash
curl -X POST http://localhost:8000/api/profile/onboarding \
  -H "Content-Type: application/json" \
  -d '{"country": "US"}'
```

Response (422 Unprocessable Entity):
```json
{
  "detail": [
    {
      "loc": ["body", "ott_services"],
      "msg": "field required",
      "type": "value_error.missing"
    }
  ]
}
```

### Invalid User ID

```bash
curl -X POST http://localhost:8000/api/profile/psychometric \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": "nonexistent-id",
    "answers": []
  }'
```

Response (404 Not Found):
```json
{
  "detail": "User not found"
}
```

### Invalid Feedback Type

```bash
curl -X POST http://localhost:8000/api/feedback \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": "550e8400-e29b-41d4-a716-446655440000",
    "recommendation_id": "rec-1",
    "feedback_type": "invalid-type"
  }'
```

---

## Database Inspection

After testing, inspect the database:

```bash
sqlite3 app.db

# See all tables
.tables

# Check users
SELECT id, created_at FROM users LIMIT 5;

# Check assessments
SELECT user_id, responses FROM assessments;

# Check feedback
SELECT user_id, feedback_type, timestamp FROM recommendation_feedbacks;

# Exit
.quit
```

---

## Performance Testing

### Check response time

```bash
time curl -X POST http://localhost:8000/api/recommendations \
  -H "Content-Type: application/json" \
  -d '{"user_id": "550e8400-e29b-41d4-a716-446655440000"}'
```

Expected: < 100ms for local testing

---

## Common Issues & Solutions

### 404 Not Found on `/api/` endpoints
- Ensure backend is running: `python -m uvicorn app.main:app --reload`
- Check URL path carefully

### CORS Error in Browser
- Backend running on port 8000?
- Frontend running on port 5173 or 3000?
- Check `.env` CORS_ORIGINS setting

### "User not found" on step 2-6
- Copy exact `user_id` from step 1 response
- Don't create new users between requests

### Invalid JSON Response
- Check Content-Type header is `application/json`
- Validate JSON with `json-linter`

---

**Version**: 1.0.0  
**Last Updated**: January 2024
