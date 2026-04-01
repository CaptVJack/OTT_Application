import unittest

from app.api.endpoints.recommendations import (
    _effective_item_language,
    _language_matches_with_codes,
)


class RecommendationLanguageFilterTests(unittest.TestCase):
    def test_primary_language_match_is_allowed(self) -> None:
        self.assertTrue(
            _language_matches_with_codes(
                "English",
                ["en", "ta"],
                ["English"],
            )
        )

    def test_primary_language_mismatch_is_rejected_even_if_alt_code_matches(self) -> None:
        self.assertFalse(
            _language_matches_with_codes(
                "English",
                ["en", "ta"],
                ["Tamil"],
            )
        )

    def test_unknown_primary_language_falls_back_to_language_codes(self) -> None:
        self.assertTrue(
            _language_matches_with_codes(
                "unknown",
                ["ta", "en"],
                ["Tamil"],
            )
        )

    def test_unknown_primary_language_can_match_hindi_code(self) -> None:
        self.assertTrue(
            _language_matches_with_codes(
                "unknown",
                ["hi", "en"],
                ["Hindi"],
            )
        )

    def test_missing_effective_language_is_rejected_when_preferences_exist(self) -> None:
        self.assertFalse(
            _language_matches_with_codes(
                None,
                [],
                ["Tamil"],
            )
        )

    def test_effective_language_prefers_primary_language(self) -> None:
        self.assertEqual(
            _effective_item_language("Tamil", ["en", "ta"]),
            "tamil",
        )

    def test_effective_language_falls_back_to_first_known_code(self) -> None:
        self.assertEqual(
            _effective_item_language("unknown", ["ta", "en"]),
            "tamil",
        )

    def test_effective_language_uses_hindi_code_when_present(self) -> None:
        self.assertEqual(
            _effective_item_language("unknown", ["hi", "en"]),
            "hindi",
        )


if __name__ == "__main__":
    unittest.main()