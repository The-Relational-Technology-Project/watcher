"""Run with: python -m unittest discover tests"""

import unittest

from src.connect import build_directory, parse_connect, parse_place


class ParseConnect(unittest.TestCase):
    def test_an_email_or_a_url_is_an_opt_in(self):
        self.assertEqual(
            parse_connect({"reach": "maria@sunsetcommons.org", "name": " Maria ", "about": "Ask about\ntranslation"}),
            {"reach": "maria@sunsetcommons.org", "reach_kind": "email", "name": "Maria", "about": "Ask about translation"},
        )
        self.assertEqual(parse_connect({"reach": "https://example.org/hello"})["reach_kind"], "url")
        self.assertEqual(parse_connect({"reach": "mailto:a@b.org"})["reach"], "a@b.org")

    def test_no_usable_reach_is_no_opt_in(self):
        for raw in [None, "yes", True, {}, {"name": "Maria"}, {"reach": ""}, {"reach": "call me"},
                    {"reach": "javascript:alert(1)"}, {"reach": 42}]:
            self.assertIsNone(parse_connect(raw), raw)

    def test_open_to_is_trimmed_and_capped(self):
        got = parse_connect({"reach": "a@b.org", "open_to": ["Questions", " remixes ", 3, ""] + ["x"] * 20})
        self.assertEqual(got["open_to"][:2], ["questions", "remixes"])
        self.assertLessEqual(len(got["open_to"]), 8)


class ParsePlace(unittest.TestCase):
    def test_a_named_point(self):
        self.assertEqual(
            parse_place({"label": "Outer Sunset, San Francisco", "lat": 37.7534123, "lng": -122.4951987, "precision": "neighborhood", "public": True}),
            {"label": "Outer Sunset, San Francisco", "lat": 37.7534, "lng": -122.4952, "precision": "neighborhood"},
        )

    def test_anything_else_is_absent(self):
        for raw in [None, {}, {"label": "x"}, {"label": "x", "lat": "1", "lng": 2}, {"label": "x", "lat": 100, "lng": 0},
                    {"label": "x", "lat": True, "lng": 0}]:
            self.assertIsNone(parse_place(raw), raw)


class Directory(unittest.TestCase):
    def repos(self):
        base = {"preferences": {"public_link": True}, "tags": ["events"], "interests": [], "lineage": {}}
        return {
            "a/open": {"url": "https://github.com/a/open", "manifest": {**base, "project": {"name": "Open"}, "connect": {"reach": "a@b.org", "reach_kind": "email"}}},
            "a/quiet": {"url": "https://github.com/a/quiet", "manifest": {**base, "project": {"name": "Quiet"}, "connect": None}},
            "a/hidden": {"url": "https://github.com/a/hidden", "manifest": {**base, "preferences": {"public_link": False}, "project": {"name": "Hidden"}, "connect": {"reach": "h@b.org", "reach_kind": "email"}}},
        }

    def test_connect_appears_only_where_declared(self):
        d = build_directory(self.repos(), "now")
        by_name = {p["name"]: p for p in d["projects"]}
        self.assertEqual(by_name["Open"]["connect"]["reach"], "a@b.org")
        self.assertNotIn("connect", by_name["Quiet"])

    def test_a_project_without_a_public_link_is_not_listed_at_all(self):
        names = [p["name"] for p in build_directory(self.repos(), "now")["projects"]]
        self.assertEqual(names, ["Open", "Quiet"])


if __name__ == "__main__":
    unittest.main()
