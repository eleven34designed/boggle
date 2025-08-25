# test_app.py
from unittest import TestCase
from unittest.mock import patch
from flask import session
from app import app

class FlaskTests(TestCase):
    def setUp(self):
        app.config["TESTING"] = True
        self.client = app.test_client()

    def test_homepage_sets_board(self):
        """GET / should render and stash a board in session."""
        resp = self.client.get("/")
        self.assertEqual(resp.status_code, 200)
        with self.client.session_transaction() as sess:
            self.assertIn("board", sess)
            self.assertIsInstance(sess["board"], list)

    @patch("app.WORDS", {"cat", "dog"})
    def test_check_word_not_a_word(self):
        """check-word: word not in dictionary -> not-a-word."""
        self.client.get("/")  # ensures session["board"] exists
        resp = self.client.get("/check-word", query_string={"word": "zzzzz"})
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(resp.get_json()["result"], "not-a-word")

    @patch("app.WORDS", {"cat"})
    @patch("app.boggle_game.check_valid_word", lambda board, w: False)
    def test_check_word_not_on_board(self):
        """check-word: in dict but not on board -> not-on-board."""
        self.client.get("/")
        resp = self.client.get("/check-word", query_string={"word": "cat"})
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(resp.get_json()["result"], "not-on-board")

    @patch("app.WORDS", {"cat"})
    @patch("app.boggle_game.check_valid_word", lambda board, w: True)
    def test_check_word_ok(self):
        """check-word: in dict and on board -> ok."""
        self.client.get("/")
        resp = self.client.get("/check-word", query_string={"word": "cat"})
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(resp.get_json()["result"], "ok")
