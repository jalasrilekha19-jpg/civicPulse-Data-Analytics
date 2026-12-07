
import unittest

from src.measures import (
    calculate_volume,
    calculate_median_time_to_close,
    calculate_p90_time_to_close,
    calculate_open_backlog,
    calculate_share_closed_within_allowed_time,
)


class TestCivicPulseMeasures(unittest.TestCase):

    def setUp(self):
        self.rows = [
            {
                "DOCKET_NO": "A",
                "NATURE": "NO SUPPLY",
                "LOGGED_AT": "2026-11-01 08:00",
                "CLOSED_AT": "2026-11-01 09:00",
                "STATUS": "CLOSED",
                "AREA_TYPE": "URBAN",
                "MODE": "APP",
            },
            {
                "DOCKET_NO": "A",
                "NATURE": "NO SUPPLY",
                "LOGGED_AT": "2026-11-01 08:00",
                "CLOSED_AT": "2026-11-01 09:00",
                "STATUS": "CLOSED",
                "AREA_TYPE": "URBAN",
                "MODE": "CALL CENTRE",
            },
            {
                "DOCKET_NO": "B",
                "NATURE": "NO SUPPLY",
                "LOGGED_AT": "2026-11-01 08:00",
                "CLOSED_AT": "2026-11-01 10:00",
                "STATUS": "CLOSED",
                "AREA_TYPE": "URBAN",
            },
            {
                "DOCKET_NO": "C",
                "NATURE": "NO SUPPLY",
                "LOGGED_AT": "2026-11-01 08:00",
                "CLOSED_AT": "2026-11-01 11:00",
                "STATUS": "CLOSED",
                "AREA_TYPE": "URBAN",
            },
            {
                "DOCKET_NO": "D",
                "NATURE": "NO SUPPLY",
                "LOGGED_AT": "2026-11-01 08:00",
                "CLOSED_AT": "2026-11-01 12:00",
                "STATUS": "CLOSED",
                "AREA_TYPE": "URBAN",
            },
            {
                "DOCKET_NO": "E",
                "NATURE": "NO SUPPLY",
                "LOGGED_AT": "2026-11-01 08:00",
                "CLOSED_AT": "",
                "STATUS": "OPEN",
                "AREA_TYPE": "URBAN",
            },
            {
                "DOCKET_NO": "F",
                "NATURE": "NO SUPPLY",
                "LOGGED_AT": "2026-11-01 08:00",
                "CLOSED_AT": "",
                "STATUS": "IN PROGRESS",
                "AREA_TYPE": "URBAN",
            },
            {
                "DOCKET_NO": "G",
                "NATURE": "TEST",
                "LOGGED_AT": "2026-11-01 08:00",
                "CLOSED_AT": "2026-11-01 09:00",
                "STATUS": "CLOSED",
                "AREA_TYPE": "URBAN",
            },
            {
                "DOCKET_NO": "H",
                "NATURE": "BILLING",
                "LOGGED_AT": "2026-11-01 08:00",
                "CLOSED_AT": "2026-11-01 09:00",
                "STATUS": "CLOSED",
                "AREA_TYPE": "URBAN",
            },
            {
                "DOCKET_NO": "I",
                "NATURE": "NEW CONNECTION",
                "LOGGED_AT": "2026-11-01 08:00",
                "CLOSED_AT": "2026-11-01 09:00",
                "STATUS": "CLOSED",
                "AREA_TYPE": "URBAN",
            },
        ]

    def test_volume(self):
        self.assertEqual(calculate_volume(self.rows), 6)

    def test_median_time(self):
        self.assertEqual(
            calculate_median_time_to_close(self.rows), 2.5
        )

    def test_p90_time(self):
        self.assertAlmostEqual(
            calculate_p90_time_to_close(self.rows), 3.7
        )

    def test_open_backlog(self):
        self.assertEqual(calculate_open_backlog(self.rows), 2)

    def test_share_within_standard(self):
        standards = {
            ("NO SUPPLY", "URBAN"): 2
        }

        self.assertEqual(
            calculate_share_closed_within_allowed_time(
                self.rows, standards
            ),
            50.0
        )


if __name__ == "__main__":
    unittest.main()
