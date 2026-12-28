# SPDX-FileCopyrightText: 2026 wubingshuazi
# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (C) 2026 wubingshuazi | https://github.com/wubingshuazi/agent-pc-lite
# See NOTICE.md for GNU AGPLv3 section 7 terms. No warranty.

import io
import json
import unittest
from contextlib import redirect_stdout
from itertools import product
from unittest.mock import patch
from agent_pc_lite import Conditions, advise
from agent_pc_lite.policy import GIB
from agent_pc_lite.__main__ import main
from agent_pc_lite.windows import _game_running


class PolicyTests(unittest.TestCase):
    def test_boundaries(self):
        for full, game, ac, idle, free, commit in product(
            (True, False), (True, False), (True, False), (599, 600, 601),
            (3 * GIB - 1, 3 * GIB, 3 * GIB + 1), (89.9, 90, 91)
        ):
            s = Conditions(ac, idle, free, commit, full, game)
            with self.subTest(inputs=s):
                r = advise(s)
                tight = free < 3 * GIB or commit >= 90
                away = idle >= 600 and ac
                self.assertEqual(r.mode, "game" if full or game else "away" if away else "work")
                self.assertEqual(r.defer_heavy, full or game or tight or not ac)
                self.assertEqual(r.cpu_percent, 3 if full or game else 4 if tight else
                                 6 if not ac else 10 if away else 20)

    def test_invalid(self):
        for v in (-1, 101, float("nan"), True, "88"):
            with self.assertRaises(ValueError):
                Conditions(True, 0, GIB, v)
        with self.assertRaises(ValueError):
            Conditions(False, -1, GIB, 40)

    def test_demo_has_no_live_reads(self):
        out = io.StringIO()
        with patch("agent_pc_lite.windows.observe", side_effect=AssertionError), redirect_stdout(out):
            self.assertEqual(main(["demo", "--json"]), 0)
        self.assertEqual([r["cpu_percent"] for r in json.loads(out.getvalue())], [20, 3, 6, 4, 10])

    def test_private_names_not_returned(self):
        fake = Conditions(True, 0, GIB, 10, game_running=True)
        out = io.StringIO()
        with patch("agent_pc_lite.windows.observe", return_value=fake), redirect_stdout(out):
            self.assertEqual(main(["status", "--game-exe", "example.exe", "--json"]), 0)
        self.assertNotIn("example.exe", out.getvalue())
        self.assertEqual(json.loads(out.getvalue())[0]["cpu_percent"], 3)

    def test_no_process_enumeration_by_default(self):
        self.assertFalse(_game_running(None, []))
        with self.assertRaises(ValueError):
            _game_running(None, ["folder/test.exe"])


if __name__ == "__main__":
    unittest.main()
