import json
import time
import unittest
import urllib.error
import urllib.request


BASE_URL = "http://127.0.0.1:8000"


def api(method: str, path: str, data: dict | None = None):
    body = json.dumps(data).encode("utf-8") if data is not None else None
    request = urllib.request.Request(
        BASE_URL + path,
        data=body,
        headers={"Content-Type": "application/json"},
        method=method,
    )
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            raw = response.read().decode("utf-8")
            return response.status, json.loads(raw) if raw else {}
    except urllib.error.HTTPError as error:
        raw = error.read().decode("utf-8")
        return error.code, json.loads(raw) if raw else {}


class RecommendationLanguageAgnosticApiTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        try:
            status, payload = api("GET", "/health")
        except Exception as exc:  # pragma: no cover - environment dependent
            raise unittest.SkipTest(f"Backend is not reachable: {exc}") from exc

        if status != 200 or payload.get("status") != "healthy":
            raise unittest.SkipTest("Backend health check failed")

    def _create_profile_and_fetch_recommendations(self, language: str, country: str):
        email = f"api.lang.{language.lower()}.{int(time.time() * 1000)}@example.com"

        status, register_payload = api(
            "POST",
            "/auth/register",
            {"email": email, "password": "Password123", "display_name": "Lang Test"},
        )
        self.assertEqual(status, 200)

        user_id = register_payload["user_id"]
        status, _profile_payload = api(
            "POST",
            "/users/profile",
            {
                "userId": user_id,
                "email": email,
                "preferences": {
                    "country": country,
                    "ottServices": ["Netflix"],
                    "languages": [language],
                    "genres": ["Drama", "Action"],
                    "contentTypes": ["movie", "series"],
                    "psychometricAnswers": {
                        "energy-level": "high",
                        "emotional-vibe": "thrilled",
                        "pace-craving": "snappy",
                    },
                    "titleFeedback": [],
                },
            },
        )
        self.assertEqual(status, 200)

        status, recommendations_payload = api(
            "POST",
            "/recommendations",
            {
                "user_id": user_id,
                "limit": 8,
                "exclude_previously_shown": False,
            },
        )
        self.assertEqual(status, 200)
        return recommendations_payload.get("recommendations", [])

    def test_english_preferences_still_return_recommendations(self) -> None:
        recommendations = self._create_profile_and_fetch_recommendations("English", "US")

        self.assertGreater(len(recommendations), 0)
        self.assertTrue(all(item.get("title") for item in recommendations))

    def test_tamil_preferences_still_return_recommendations(self) -> None:
        recommendations = self._create_profile_and_fetch_recommendations("Tamil", "IN")

        self.assertGreater(len(recommendations), 0)
        self.assertTrue(all(item.get("title") for item in recommendations))

    def test_hindi_preferences_still_return_recommendations(self) -> None:
        recommendations = self._create_profile_and_fetch_recommendations("Hindi", "IN")

        self.assertGreater(len(recommendations), 0)
        self.assertTrue(all(item.get("title") for item in recommendations))


if __name__ == "__main__":
    unittest.main()