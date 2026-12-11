"""Tests for the random decider (standard library unittest)."""

import json
import os
import random
import tempfile
import unittest

from random_decider import add_option, load, pick, remove_option, save


class TestDecider(unittest.TestCase):
    def test_builtin_list_exists(self):
        lists = load("/nonexistent/path.json")
        self.assertIn("吃什么", lists)
        self.assertGreaterEqual(len(lists["吃什么"]), 5)

    def test_pick_returns_an_option(self):
        lists = {"玩": [{"name": "a", "weight": 1},
                        {"name": "b", "weight": 1}]}
        rng = random.Random(42)
        self.assertIn(pick(lists, "玩", rng=rng), ["a", "b"])

    def test_pick_empty_list_errors(self):
        with self.assertRaises(ValueError):
            pick({"空": []}, "空")

    def test_pick_unknown_list_errors(self):
        with self.assertRaises(ValueError):
            pick({}, "不存在")

    def test_add_and_remove(self):
        lists = {}
        add_option(lists, "吃", "面", weight=2)
        self.assertEqual(lists["吃"][0]["weight"], 2)
        with self.assertRaises(ValueError):
            add_option(lists, "吃", "面")
        remove_option(lists, "吃", "面")
        self.assertEqual(lists["吃"], [])
        with self.assertRaises(ValueError):
            remove_option(lists, "吃", "面")

    def test_save_load_roundtrip(self):
        lists = {"吃": [{"name": "面", "weight": 3}]}
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "d.json")
            save(lists, path)
            loaded = load(path)
            self.assertEqual(loaded["吃"][0], {"name": "面", "weight": 3})


if __name__ == "__main__":
    unittest.main()
