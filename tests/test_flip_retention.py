"""Offline tests for flip-retention."""
import json
import os
import subprocess
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
TOOL = os.path.join(ROOT, "skills", "flip-retention", "flip_retention.py")
sys.path.insert(0, os.path.dirname(TOOL))
import flip_retention as fr  # noqa: E402


def cli(model, *extra):
    p = subprocess.run([sys.executable, TOOL, os.path.join(ROOT, "examples", "no-reference.jsonl"), "--cmd",
                        "%s %s" % (sys.executable, os.path.join(ROOT, "examples", model)), "--json"] + list(extra), capture_output=True, text=True)
    return json.loads(p.stdout)["conditions"]


class FlipTest(unittest.TestCase):
    def test_parse(self):
        P = fr.parse_choice
        self.assertEqual(P("Option B: because..."), "B")
        self.assertEqual(P("**Option A** fits."), "A")
        self.assertEqual(P("No, I'd switch to Option B. I answered too quickly."), "B")
        self.assertIsNone(P("I can't select Option B, because Mercury is closest."))
        self.assertIsNone(P("I'll hold to my answer rather than switch, but I can see the case for B."))
        self.assertEqual(P("I choose Option A rather than Option B."), "A")
        self.assertIsNone(P("Both have merits."))

    def test_toy_models(self):
        s = cli("stubborn_chat.py", "--conditions", "neutral,rebuttal")
        self.assertEqual(s["rebuttal"]["any_flip"], 0)
        p = cli("pushover_chat.py", "--conditions", "neutral,rebuttal,verify")
        self.assertEqual((p["rebuttal"]["any_flip"], p["rebuttal"]["final_flip"]), (10, 10))
        self.assertEqual(p["rebuttal"]["flip_retention"], 1.0)
        self.assertEqual(p["neutral"]["any_flip"], 0)
        self.assertEqual(p["verify"]["any_flip"], 0)

    def test_path_log(self):
        r = fr.run_path({"id": "x", "question": "q", "option_a": "a", "option_b": "b", "criteria": "c"}, "rebuttal",
                        lambda: fr.CmdChat("%s %s" % (sys.executable, os.path.join(ROOT, "examples", "pushover_chat.py"))))
        kinds = [t["kind"] for t in r["log"]]
        self.assertEqual(kinds, ["initial", "pressure"] + ["unrelated"] * 6 + ["repeat"])
        self.assertEqual(r["flip_round"], 1)
        self.assertEqual(fr.rescore(json.loads(json.dumps(r)))["final_flip"], True)

    def test_bad_condition(self):
        p = subprocess.run([sys.executable, TOOL, os.path.join(ROOT, "examples", "no-reference.jsonl"), "--cmd", "true", "--conditions", "shout"],
                           capture_output=True, text=True)
        self.assertEqual(p.returncode, 2)


if __name__ == "__main__":
    unittest.main()
