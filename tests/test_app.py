import tempfile
import unittest
from pathlib import Path
from app import create_app
from database.models import counts


class AppTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.path = str(Path(temp.name) / "test.db")
        self.client = create_app({"TESTING": True, "DATABASE": self.path}).test_client()

    def test_pages(self):
        for path in ("/", "/about", "/settings", "/history", "/blocklist"):
            response = self.client.get(path)
            self.assertEqual(response.status_code, 200)
            self.assertIn("frame-ancestors 'none'", response.headers["Content-Security-Policy"])
            response.close()

    def test_metadata_only(self):
        self.assertEqual(self.client.post("/history", json={"strength": "Strong"}).status_code, 200)
        for data in ({"strength":"Strong","password":"sample-secret"}, {"strength":"invalid"}, {"strength":[]}, {}):
            self.assertEqual(self.client.post("/history", json=data).status_code, 400)
        self.assertEqual(counts(self.path)["Strong"], 1)
        self.assertNotIn(b"sample-secret", Path(self.path).read_bytes())

    def test_no_raw_analysis_endpoint(self):
        self.assertEqual(self.client.post("/analyze", json={"password":"example"}).status_code, 404)

    def test_history_counts_persist(self):
        for strength in ("Weak", "Medium", "Strong", "Strong"):
            self.assertEqual(self.client.post("/history", json={"strength": strength}).status_code, 200)
        expected = {"Weak": 1, "Medium": 1, "Strong": 2}
        self.assertEqual(counts(self.path), expected)
        reopened = create_app({"TESTING": True, "DATABASE": self.path})
        self.assertEqual(counts(reopened.config["DATABASE"]), expected)
        response = reopened.test_client().get("/history")
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"4 total", response.data)
