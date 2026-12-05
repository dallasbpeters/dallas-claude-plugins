"""Free tests for the design rules inbox: parse, render, rank, and publish.
Run: python3 -m unittest discover -s plugins/dallas-os/skills/design/scripts/tests -q
No Claude calls. The judge is replaced with fixed verdicts."""
import importlib.util
import os
import tempfile
import unittest

HOOKS = os.path.dirname(os.path.dirname(os.path.realpath(__file__)))


def load(name, file):
    spec = importlib.util.spec_from_file_location(name, os.path.join(HOOKS, file))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


INBOX = """# Design rules inbox

Intro text.

## 2026-12-04 · addison-photos

- [x] **components:** Give card title and card body separate controls. (Title and body must be styled independently.)
- [x] **typography:** Use 400 weight for button labels.
- [x] **typography:** Left-align every text block. `★2`
  - Check: same as: Never center text.

> [!warning] Publish problem · 2026-12-04 23:40
> old warning
"""

TYPO = """# Typography

- Never center text. Left-align body and UI text.
- Use semibold for button labels.
- Keep line lengths short.
"""


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.check = load("design_rules_check", "design_rules_check.py")
        self.pub = load("design_rules_publish", "publish.py")
        refs = os.path.join(self.tmp, "refs")
        os.makedirs(refs)
        for mod in (self.check, self.pub, self.pub.CHECK):
            mod.INBOX = os.path.join(self.tmp, "inbox.md")
            mod.REFS = refs
            mod.DROPPED = os.path.join(self.tmp, "dropped.md")
            mod.LOG = os.path.join(self.tmp, "log")
            mod.RANK = os.path.join(self.tmp, "rank.json")
        open(self.check.INBOX, "w").write(INBOX)
        open(os.path.join(refs, "typography.md"), "w").write(TYPO)
        self.pub.DRY = False


class ParseRender(Base):
    def test_round_trip_keeps_text_and_notes(self):
        parts = self.check.parse(INBOX)
        items = self.check.items(parts)
        self.assertEqual(len(items), 3)
        self.assertEqual(items[2].score, 2)
        self.assertEqual(items[2].subs, [("Check", "same as: Never center text.")])
        out = self.check.render(parts)
        self.assertIn("> [!warning] Publish problem", out)
        self.assertIn("  - Check: same as: Never center text.", out)

    def test_render_sorts_best_first_and_unscored_last(self):
        parts = self.check.parse(INBOX)
        a, b, c = self.check.items(parts)
        a.score, b.score = 1, 5
        lines = self.check.render(parts).splitlines()
        rules = [l for l in lines if l.startswith("- [")]
        self.assertIn("button labels", rules[0])
        self.assertIn("Left-align", rules[1])
        self.assertIn("card title", rules[2])


class Verdicts(Base):
    def test_check_inbox_scores_unticks_and_links_replacement(self):
        def fake_judge(cands, rules):
            self.assertEqual(len(cands), 2)  # the scored rule is not judged again
            old = [i for i, (_, t) in rules.items() if "semibold" in t][0]
            return [
                {"i": 0, "score": 1, "category": "components", "check": "a feature request for one app"},
                {"i": 1, "score": 4, "category": "typography", "rule": "Use normal weight (400) for button labels.",
                 "why": "semibold looked heavy", "replaces": [old]},
            ]
        self.check.judge = fake_judge
        self.assertEqual(self.check.check_inbox(), 2)
        out = open(self.check.INBOX).read()
        self.assertIn("- [ ] **components:** Give card title", out)
        self.assertIn("`★1`\n  - Check: a feature request for one app", out)
        self.assertIn("- [x] **typography:** Use normal weight (400) for button labels. (semibold looked heavy.) `★4`", out)
        self.assertIn("  - Replaces: Use semibold for button labels.", out)
        rules = [l for l in out.splitlines() if l.startswith("- [")]
        self.assertIn("★4", rules[0])  # best first

    def test_check_keeps_lines_appended_while_judging(self):
        def fake_judge(cands, rules):
            with open(self.check.INBOX, "a") as f:
                f.write("\n## 2026-12-05 · other\n\n- [x] **color:** Late rule.\n")
            return [{"i": i, "score": 3} for i in range(len(cands))]
        self.check.judge = fake_judge
        self.check.check_inbox()
        self.assertIn("Late rule.", open(self.check.INBOX).read())


class Publish(Base):
    def run_publish(self, inbox):
        open(self.check.INBOX, "w").write(inbox)
        raw, parts, kept, dropped, waiting = self.pub.read_inbox()
        n = self.pub.add_rules(kept)
        self.pub.drop_rules(dropped)
        self.pub.clear_inbox(raw, parts)
        return n, open(os.path.join(self.pub.REFS, "typography.md")).read(), open(self.check.INBOX).read()

    def test_replace_remove_rank_and_waiting(self):
        inbox = """# Design rules inbox

## 2026-12-05 · a

- [x] **typography:** Use normal weight (400) for button labels. `★5`
  - Replaces: Use semibold for button labels.
- [x] **typography:** Remove: Keep line lengths short.
  - Check: too vague
- [ ] **typography:** Set every label in all caps. `★1`
- [x] **color:** Not checked yet.
"""
        n, typo, left = self.run_publish(inbox)
        self.assertEqual(n, 1)
        self.assertNotIn("semibold", typo)
        self.assertNotIn("line lengths", typo)
        bullets = [l for l in typo.splitlines() if l.startswith("- ")]
        self.assertEqual(bullets[0], "- Use normal weight (400) for button labels.")  # ranked 5, above the 3s
        self.assertIn("Set every label in all caps.", open(self.check.DROPPED).read())
        self.assertNotIn("★", typo)
        self.assertIn("- [x] **color:** Not checked yet.", left)  # waits for a check
        self.assertNotIn("button labels", left)

    def test_unticked_removal_keeps_rule_and_is_not_dropped(self):
        inbox = "## x\n\n- [ ] **typography:** Remove: Keep line lengths short.\n"
        _, typo, _ = self.run_publish(inbox)
        self.assertIn("Keep line lengths short.", typo)
        self.assertFalse(os.path.exists(self.check.DROPPED))

    def test_duplicate_is_not_added_twice(self):
        inbox = "## x\n\n- [x] **typography:** Never center text. Left-align body and UI text. `★4`\n"
        n, typo, _ = self.run_publish(inbox)
        self.assertEqual(n, 0)
        self.assertEqual(typo.count("Never center"), 1)


if __name__ == "__main__":
    unittest.main()
