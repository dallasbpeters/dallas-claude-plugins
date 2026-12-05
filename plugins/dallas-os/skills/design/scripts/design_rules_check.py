#!/usr/bin/env python3
"""Check the design rules inbox before the rules reach the `design` skill.

Each new rule gets a judge pass (Claude Sonnet, no tools) against every rule the
skill already has. The judge applies four checks:

  general     fits new projects, not one app's feature request
  actionable  one command sentence that a review can check
  new         not already said by a kept rule or a dropped rule
  current     if it says an old rule better, or Dallas changed his mind, it replaces it

It scores each rule 1-5 and writes the result back into the inbox:

  - [x] **typography:** Use 400 weight for button labels. (why) `★4`
    - Replaces: Use semibold for button labels.
  - [ ] **components:** Give card title and body separate controls. `★1`
    - Check: a feature request for one app, not a design rule

Rules scored 1-2 come in unticked, so the nightly publish drops them unless
Dallas ticks them. Each day's rules are sorted best first. A rule that already
has a score is not judged again, so Dallas's edits stick.

  design_rules_check.py               check the new rules in the inbox
  design_rules_check.py --audit [cat] rank the rules the skill already has, and
                                      put merges and removals in the inbox
  design_rules_check.py --dry-run     print the result, change nothing
"""
import json
import os
import re
import shutil
import subprocess
import sys
from datetime import date

HOME = os.path.expanduser("~")
INBOX = f"{HOME}/.almanac-desk/assistant/memory/notes/design-rules-inbox.md"
REFS = f"{HOME}/Development/dallas-claude-plugins/plugins/dallas-os/skills/design/references"
DROPPED = f"{HOME}/.claude/hooks/design-rules-dropped.md"
RANK = f"{HOME}/.claude/hooks/design-rules-rank.json"
LOG = f"{HOME}/.claude/hooks/design-rules.log"
MODEL = os.environ.get("DESIGN_RULES_MODEL", "sonnet")
KEEP_AT = 3  # lowest score that comes in ticked

SLUGS = {
    "process-tools": "process", "color": "color", "typography": "typography",
    "spacing-layout": "spacing-layout", "components": "components",
    "icons-imagery": "icons-imagery", "charts-data": "charts-data",
    "ux-patterns": "ux-patterns", "ui-copy": "ui-copy", "brand": "brand",
    "motion": "motion", "accessibility": "accessibility",
}
ITEM = re.compile(r"^- \[( |x|X)\] \*\*([a-z-]+):\*\* (.+?)(?: `★(\d)`)?\s*$")
SUB = re.compile(r"^\s+- (Replaces|Check): (.+)$")
REMOVE = "Remove: "

RUBRIC = """Dallas is a product designer. His `design` skill holds rules that Claude applies to ALL his
future design work, in any project. Judge candidate rules for that skill with four checks:

1. general: it fits new projects. A feature request for one app ("give the card title its own
   font control", "add a font picker to ads") is NOT a design rule: score 1.
2. actionable: one short command sentence a reviewer can check against a screen or a diff.
3. new: an existing rule or a dropped rule does not already say it. Same meaning = score 1,
   and give the existing id in "duplicate_of".
4. current: if it says an existing rule better, more exactly, or reverses it (Dallas changed his
   mind, the newer rule wins), keep it and list the old rule ids in "replaces".

Score: 5 = applies to nearly every screen; 4 = common, clear win; 3 = useful in some contexts;
2 = narrow or vague; 1 = one-off, project-specific, or duplicate.
If two candidates say the same thing, keep the better one and score the other 1.
Rewrite each kept rule as one plain command sentence (keep Dallas's meaning; no "Dallas").
"""


def log(msg):
    with open(LOG, "a") as f:
        f.write(f"{date.today()} check: {msg}\n")


def norm(s):
    return re.sub(r"\W+", " ", s.lower()).strip()


def claude_bin():
    found = shutil.which("claude")
    for p in (found, f"{HOME}/.local/bin/claude", "/opt/homebrew/bin/claude", "/usr/local/bin/claude"):
        if p and os.path.exists(p):
            return p
    raise FileNotFoundError("claude CLI not found")


def ask(prompt, timeout=600):
    """Run Claude with no tools and return the first JSON value in its reply."""
    env = dict(os.environ, DESIGN_RULES_HOOK="1")
    r = subprocess.run(
        [claude_bin(), "-p", "--model", MODEL, "--tools", "", "--strict-mcp-config",
         "--no-session-persistence", "--settings", '{"disableAllHooks":true}'],
        input=prompt, capture_output=True, text=True, timeout=timeout, env=env, cwd=HOME,
    )
    m = re.search(r"(\[.*\]|\{.*\})", r.stdout, re.S)
    if not m:
        raise ValueError(f"no JSON in reply: {(r.stderr or r.stdout)[:200]}")
    return json.loads(m.group(1))


# ---------- the skill's current rules ----------

def ref_rules():
    """{id: (slug, text)} for every rule in the reference files. Ids look like typography#3."""
    out = {}
    for slug, name in SLUGS.items():
        p = f"{REFS}/{name}.md"
        if not os.path.exists(p):
            continue
        n = 0
        for line in open(p):
            if line.startswith("- "):
                n += 1
                out[f"{slug}#{n}"] = (slug, line[2:].strip())
    return out


def dropped_rules():
    if not os.path.exists(DROPPED):
        return []
    return [l[2:].strip() for l in open(DROPPED) if l.startswith("- ")]


def known_block(rules):
    lines = [f"{i}: {t}" for i, (_, t) in rules.items()]
    dropped = "\n".join(f"- {t}" for t in dropped_rules())
    return "EXISTING RULES (id: rule)\n" + "\n".join(lines) + "\n\nDROPPED RULES (Dallas said no)\n" + (dropped or "(none)")


# ---------- the inbox ----------

class Item:
    def __init__(self, ticked, slug, text, score=None, subs=None):
        self.ticked, self.slug, self.text, self.score = ticked, slug, text, score
        self.subs = subs or []  # [(kind, text)]

    @property
    def replaces(self):
        return [t for k, t in self.subs if k == "Replaces"]

    @property
    def removal(self):
        return self.text.startswith(REMOVE)

    def render(self):
        star = f" `★{self.score}`" if self.score else ""
        out = [f"- [{'x' if self.ticked else ' '}] **{self.slug}:** {self.text}{star}"]
        out += [f"  - {k}: {t}" for k, t in self.subs]
        return out


def parse(raw):
    """The inbox as a list of str (kept as written) and Item."""
    out = []
    for line in raw.splitlines():
        m = None if line.startswith(" ") else ITEM.match(line.strip())
        s = SUB.match(line)
        if m:
            out.append(Item(m.group(1) in "xX", m.group(2), m.group(3).strip(),
                            int(m.group(4)) if m.group(4) else None))
        elif s and out and isinstance(out[-1], Item):
            out[-1].subs.append((s.group(1), s.group(2).strip()))
        else:
            out.append(line)
    return out


def render(parts):
    """Write parts back, each run of rules sorted best first (unscored last, in order)."""
    lines, run = [], []

    def flush():
        run.sort(key=lambda it: -(it.score or 0) if it.score else 1)
        for it in run:
            lines.extend(it.render())
        run.clear()

    for p in parts:
        if isinstance(p, Item):
            run.append(p)
        else:
            flush()
            lines.append(p)
    flush()
    return "\n".join(lines) + "\n"


def items(parts):
    return [p for p in parts if isinstance(p, Item)]


# ---------- judging ----------

def judge(cands, rules):
    """cands: [Item]. Returns one verdict dict per candidate, in order."""
    listing = "\n".join(f"{i}: [{c.slug}] {c.text}" for i, c in enumerate(cands))
    prompt = f"""{RUBRIC}
{known_block(rules)}

CANDIDATES (index: [category] rule (why))
{listing}

Reply with ONLY a JSON array, one object per candidate, in order:
{{"i": index, "score": 1-5, "category": one of [{", ".join(SLUGS)}],
 "rule": rewritten rule without the why, "why": short reason or "",
 "replaces": [existing ids], "duplicate_of": existing id or "", "check": one short line on why the score}}"""
    out = ask(prompt)
    by_i = {int(v.get("i", -1)): v for v in out if isinstance(v, dict)}
    return [by_i.get(i) for i in range(len(cands))]


def apply_verdict(it, v, rules):
    score = max(1, min(5, int(v.get("score", 3))))
    it.score = score
    it.ticked = score >= KEEP_AT
    if v.get("category") in SLUGS:
        it.slug = v["category"]
    if it.ticked and v.get("rule"):
        why = v.get("why") or ""
        it.text = v["rule"].strip() + (f" ({why.strip().rstrip('.')}.)" if why else "")
    it.subs = [(k, t) for k, t in it.subs if k != "Replaces"]
    if it.ticked:
        for rid in v.get("replaces") or []:
            if rid in rules:
                it.subs.append(("Replaces", rules[rid][1]))
    note = v.get("check") or ""
    if v.get("duplicate_of") in rules:
        note = f"same as: {rules[v['duplicate_of']][1]}"
    it.subs = [(k, t) for k, t in it.subs if k != "Check"]
    if note and not it.ticked:
        it.subs.append(("Check", note))


def check_inbox(dry=False):
    if not os.path.exists(INBOX):
        return 0
    raw = open(INBOX).read()
    parts = parse(raw)
    todo = [it for it in items(parts) if it.score is None and not it.removal]
    if not todo:
        return 0
    rules = ref_rules()
    verdicts = judge(todo, rules)
    for it, v in zip(todo, verdicts):
        if v:
            apply_verdict(it, v, rules)
    text = render(parts)
    if dry:
        print(text)
        return len(todo)
    # The capture hook may have appended while Claude was judging. Keep what it added.
    now = open(INBOX).read()
    tail = now[len(raw):] if now.startswith(raw) else ""
    with open(INBOX, "w") as f:
        f.write(text + tail)
    kept = sum(1 for it in todo if it.ticked)
    log(f"{len(todo)} checked, {kept} ticked, {len(todo) - kept} unticked")
    return len(todo)


# ---------- audit of the rules the skill already has ----------

def audit(only=None, dry=False):
    rules = ref_rules()
    ranks = load_rank()
    blocks = []
    for slug in SLUGS:
        if only and slug != only:
            continue
        mine = {i: r for i, r in rules.items() if r[0] == slug}
        if not mine:
            continue
        listing = "\n".join(f"{i}: {t}" for i, (_, t) in mine.items())
        prompt = f"""{RUBRIC}
Now audit the EXISTING rules of one category. Find rules that say the same thing (merge them into one
better rule), rules that fail the checks (remove them), and score every rule 1-5.
Be conservative: only merge or remove when the case is clear. Never invent new rules.

CATEGORY: {slug}
{listing}

Reply with ONLY a JSON object:
{{"scores": {{id: 1-5}},
 "merge": [{{"ids": [ids], "rule": one merged rule}}],
 "remove": [{{"id": id, "why": short reason}}]}}"""
        try:
            v = ask(prompt)
        except Exception as e:
            log(f"audit {slug} failed: {e}")
            print(f"{slug}: failed: {e}")
            continue
        for rid, s in (v.get("scores") or {}).items():
            if rid in mine:
                ranks[norm(mine[rid][1])] = int(s)
        lines = []
        for m in v.get("merge") or []:
            ids = [i for i in m.get("ids", []) if i in mine]
            if len(ids) < 2 or not m.get("rule"):
                continue
            top = max(ranks.get(norm(mine[i][1]), 3) for i in ids)
            it = Item(True, slug, m["rule"].strip(), top, [("Replaces", mine[i][1]) for i in ids])
            lines += it.render()
        for r in v.get("remove") or []:
            if r.get("id") in mine:
                it = Item(True, slug, REMOVE + mine[r["id"]][1], None, [("Check", r.get("why", ""))])
                lines += it.render()
        if lines:
            blocks.append((slug, lines))
        print(f"{slug}: {len(mine)} rules, {len(v.get('merge') or [])} merges, {len(v.get('remove') or [])} removals")
    if dry:
        for slug, lines in blocks:
            print(f"\n## {slug}\n" + "\n".join(lines))
        return
    save_rank(ranks)
    if blocks:
        with open(INBOX, "a") as f:
            f.write(f"\n## {date.today()} · cleanup\n\nMerges and removals for the rules the skill already has. Ticked ones apply tonight. Untick any you want to keep as they are.\n\n")
            for _, lines in blocks:
                f.write("\n".join(lines) + "\n")
    log(f"audit: {sum(len(b[1]) for b in blocks)} proposal lines")


def load_rank():
    try:
        return json.load(open(RANK))
    except Exception:
        return {}


def save_rank(ranks):
    json.dump(ranks, open(RANK, "w"), indent=1, sort_keys=True)


if __name__ == "__main__":
    dry = "--dry-run" in sys.argv
    try:
        if "--audit" in sys.argv:
            rest = [a for a in sys.argv[1:] if not a.startswith("--")]
            audit(rest[0] if rest else None, dry)
        else:
            print(f"{check_inbox(dry)} rules checked")
    except Exception as e:
        log(f"error: {e}")
        print(f"error: {e}", file=sys.stderr)
        sys.exit(1)
