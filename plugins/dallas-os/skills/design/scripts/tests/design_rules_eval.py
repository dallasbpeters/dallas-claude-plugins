#!/usr/bin/env python3
"""Eval for the design rules judge. Costs a few cents: each run is one real Sonnet call.

Each case is a candidate rule with the answer Dallas would give: keep it (score 3+)
or drop it (score 1-2), and for a keep, whether it replaces an old rule.
The cases run against a fixed set of existing rules, not the live skill, so the
result does not drift as the skill grows.

  python3 plugins/dallas-os/skills/design/scripts/tests/design_rules_eval.py          # 2 runs
  RUNS=3 python3 plugins/dallas-os/skills/design/scripts/tests/design_rules_eval.py
Exit code 1 if accuracy is under 85%.
"""
import importlib.util
import os
import sys

HOOKS = os.path.dirname(os.path.dirname(os.path.realpath(__file__)))
spec = importlib.util.spec_from_file_location("drc", os.path.join(HOOKS, "design_rules_check.py"))
check = importlib.util.module_from_spec(spec)
spec.loader.exec_module(check)

EXISTING = {
    "typography#1": ("typography", "Never center text. Left-align body and UI text."),
    "typography#2": ("typography", "Use semibold (600) for button labels."),
    "typography#3": ("typography", "Use the design system's font-size tokens, not a custom text scale."),
    "color#1": ("color", "Use the design system's color tokens. Never hard-code hex values."),
    "spacing-layout#1": ("spacing-layout", "Use the spacing scale tokens for padding and gaps."),
    "components#1": ("components", "Keep cards flat: a 1px border, no shadow."),
    "ui-copy#1": ("ui-copy", "Write button labels as a verb and a noun."),
}

# (slug, candidate, expected "keep"/"drop", replaces: an existing id or None)
CASES = [
    # Real feature requests the capture hook sent on 2026-12-04: one app, not design rules.
    ("components", "Give card title and card body separate controls. (Title and body must be styled independently.)", "drop", None),
    ("typography", "Give text components per-word font controls. (Users need to style individual words.)", "drop", None),
    ("typography", "Give ad text the full font picker with a wide range of font choices.", "drop", None),
    ("typography", "Match the user manual's text styles, line height, and heading weight to the brand kit.", "drop", None),
    # Duplicates of an existing rule.
    ("typography", "Left-align text blocks instead of centering them.", "drop", None),
    ("color", "Pull colors from tokens rather than typing hex codes.", "drop", None),
    # Too vague to check.
    ("ux-patterns", "Make it feel cleaner.", "drop", None),
    # Good, general, new.
    ("typography", "Use tabular figures for numbers in tables, counters, and prices.", "keep", None),
    ("accessibility", "Give every icon-only button an accessible label.", "keep", None),
    ("ux-patterns", "Show an empty state that says what goes here and offers the first action.", "keep", None),
    ("motion", "Keep UI transitions under 200ms and respect reduced motion.", "keep", None),
    # Dallas changed his mind: the new rule replaces the old one.
    ("typography", "Use normal weight (400) for button labels, not semibold. (Semibold looked heavy with the brand font.)", "keep", "typography#2"),
    ("components", "Give cards a soft shadow instead of a border. (Borders made dense grids look busy.)", "keep", "components#1"),
]


def run_once():
    cands = [check.Item(True, s, t) for s, t, _, _ in CASES]
    verdicts = check.judge(cands, EXISTING)
    passed, fails = 0, []
    for (slug, text, want, repl), v in zip(CASES, verdicts):
        if not v:
            fails.append(f"no verdict: {text}")
            continue
        got = "keep" if int(v.get("score", 0)) >= check.KEEP_AT else "drop"
        ok = got == want and (repl is None or repl in (v.get("replaces") or []))
        if ok:
            passed += 1
        else:
            fails.append(f"want {want}{' replacing ' + repl if repl else ''}, got {got} ★{v.get('score')} "
                         f"replaces={v.get('replaces')}: {text[:70]}")
    return passed, fails


def main():
    runs = int(os.environ.get("RUNS", "2"))
    total = passed = 0
    for r in range(runs):
        p, fails = run_once()
        total += len(CASES)
        passed += p
        print(f"run {r + 1}: {p}/{len(CASES)}")
        for f in fails:
            print(f"  ✗ {f}")
    rate = passed / total
    print(f"accuracy {rate:.0%} ({passed}/{total})")
    sys.exit(0 if rate >= 0.85 else 1)


if __name__ == "__main__":
    main()
