"""End-to-end test for CinemaMatch API"""
import urllib.request
import json
import urllib.error

BASE_URL = "http://localhost:8000"

def api(method, path, data=None):
    url = BASE_URL + path
    body = json.dumps(data).encode() if data else None
    headers = {"Content-Type": "application/json"} if data else {}
    req = urllib.request.Request(url, data=body, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req) as resp:
            return json.loads(resp.read()), resp.status
    except urllib.error.HTTPError as e:
        return json.loads(e.read().decode()), e.code

def run_tests():
    print("=" * 60)
    print("CinemaMatch E2E Test")
    print("=" * 60)

    # 1. Health check
    result, code = api("GET", "/health")
    print(f"\n[{code}] Health check: {result}")
    assert code == 200, f"Health check failed: {result}"

    # 2. Create user profile
    result, code = api("POST", "/api/users/profile", {
        "preferences": {
            "genres": ["sci-fi", "thriller", "action"],
            "mood": "focused",
            "energy": "high",
            "platforms": ["netflix", "hbo"],
            "languages": ["English"],
            "contentTypes": ["movie", "series"]
        }
    })
    print(f"\n[{code}] Create user profile:")
    print(json.dumps(result, indent=2))
    assert code == 200, f"Create user failed: {result}"
    user_id = result.get("userId")
    assert user_id, "No userId returned"
    print(f"  → user_id: {user_id}")

    # 3. Get user profile
    result, code = api("GET", f"/api/users/profile/{user_id}")
    print(f"\n[{code}] Get user profile:")
    print(json.dumps(result, indent=2))
    assert code == 200, f"Get user failed: {result}"

    # 4. Generate recommendations
    result, code = api("POST", "/api/recommendations", {
        "user_id": user_id,
        "limit": 5
    })
    print(f"\n[{code}] Generate recommendations:")
    print(json.dumps(result, indent=2))
    assert code == 200, f"Recommendations failed: {result}"
    recs = result.get("recommendations", [])
    assert len(recs) > 0, "No recommendations returned"
    print(f"\n  → Got {len(recs)} recommendations:")
    for r in recs:
        print(f"     #{r['rank']} {r['title']} — {r['match_score']}% match")
        print(f"          \"{r['explanation']}\"")

    print("\n" + "=" * 60)
    print("ALL TESTS PASSED ✓")
    print("=" * 60)

if __name__ == "__main__":
    run_tests()
