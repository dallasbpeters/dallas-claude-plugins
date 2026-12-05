#!/usr/bin/env python3
"""Nightly: move design rules from the Almanac Desk inbox into the dallas-os
`design` skill, then commit and push the plugin repo.

Ticked rules (- [x]) are kept, filed by category. Unticked rules are dropped
and remembered, so the capture hook does not find them again.

  design-rules-publish.py             run now
  design-rules-publish.py --if-due    run in the background if no run since the last 11:30 PM
                                      (the SessionStart hook does this)
  design-rules-publish.py --dry-run   show what would happen, change nothing

A launchd job can't do this: macOS won't let a background Python read the
inbox in iCloud. A Claude session can, so the first session after 11:30 PM runs it.
"""
import json
import os
import re
import subprocess
import sys
from datetime import date, datetime, timedelta

HOME = os.path.expanduser("~")
REPO = f"{HOME}/Development/dallas-claude-plugins"
SKILL = f"{REPO}/plugins/dallas-os/skills/design"
REFS = f"{SKILL}/references"
INBOX = f"{HOME}/.almanac-desk/assistant/memory/notes/design-rules-inbox.md"
DROPPED = f"{HOME}/.claude/hooks/design-rules-dropped.md"
LOG = f"{HOME}/.claude/hooks/design-rules.log"
LAST_RUN = f"{HOME}/.claude/hooks/design-rules-last-publish"
DRY = "--dry-run" in sys.argv

# Category slug -> (reference file, heading). The capture hook uses these slugs.
CATEGORIES = {
    "process-tools": ("process", "Process and code"),
    "color": ("color", "Color"),
    "typography": ("typography", "Typography"),
    "spacing-layout": ("spacing-layout", "Spacing and layout"),
    "components": ("components", "Components"),
    "icons-imagery": ("icons-imagery", "Icons and imagery"),
    "charts-data": ("charts-data", "Charts and data"),
    "ux-patterns": ("ux-patterns", "UX patterns"),
    "ui-copy": ("ui-copy", "UI copy"),
    "brand": ("brand", "Brand"),
    "motion": ("motion", "Motion"),
    "accessibility": ("accessibility", "Accessibility"),
}
INBOX_HEADER = """# Design rules inbox

New design rules found in your Claude sessions. A check scores each rule from 1 to 5 (`★`) against the rules the skill already has. Rules that score 3 or more come in ticked; weaker ones come in unticked with the reason. A rule that says an old one better lists it under Replaces. Untick any rule you do not want, or edit its words.

After 11:30 PM each night, the first Claude session you start sends ticked rules to the `design` skill in the dallas-os plugin, which is then committed and pushed. Unticked rules are dropped.
"""


def log(msg):
    print(msg)
    if not DRY:
        with open(LOG, "a") as f:
            f.write(f"{date.today()} publish: {msg}\n")


def _load_check():
    import importlib.util
    spec = importlib.util.spec_from_file_location("design_rules_check", os.path.join(os.path.dirname(os.path.realpath(__file__)), "design_rules_check.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


CHECK = _load_check()
norm = CHECK.norm


def sort_bullets(lines, ranks):
    """Sort each run of bullet lines best first. Unranked rules count as 3; ties keep their order."""
    out, run = [], []
    for line in lines + [""]:
        if line.startswith("- "):
            run.append(line)
            continue
        run.sort(key=lambda l: -ranks.get(norm(l[2:]), 3))
        out += run
        run = []
        out.append(line)
    return out[:-1]


def add_rules(kept):
    """kept: ticked, checked Items. Applies removals and replacements, adds new rules,
    and sorts each touched file best first. Returns how many rules were new."""
    ranks = CHECK.load_rank()
    files = {}  # name -> lines
    for slug, (name, heading) in CATEGORIES.items():
        p = f"{REFS}/{name}.md"
        files[name] = open(p).read().splitlines() if os.path.exists(p) else [f"# {heading}", ""]
    before = {n: list(l) for n, l in files.items()}

    def drop(text):
        key = norm(text)
        for name, lines in files.items():
            files[name] = [l for l in lines if not (l.startswith("- ") and norm(l[2:]) == key)]

    seen = {norm(l[2:]) for lines in files.values() for l in lines if l.startswith("- ")}
    added = 0
    for it in kept:
        if it.removal:
            drop(it.text[len(CHECK.REMOVE):])
            continue
        for old in it.replaces:
            drop(old)
            seen.discard(norm(old))
        key = norm(it.text)
        if it.score:
            ranks[key] = it.score
        if key in seen:
            continue
        seen.add(key)
        name = CATEGORIES.get(it.slug, CATEGORIES["ux-patterns"])[0]
        files[name].append(f"- {it.text}")
        added += 1
    for name, lines in files.items():
        lines = sort_bullets(lines, ranks)
        if lines == before[name] or DRY:
            continue
        open(f"{REFS}/{name}.md", "w").write("\n".join(lines).rstrip("\n") + "\n")
    if not DRY:
        CHECK.save_rank(ranks)
    return added


def drop_rules(dropped):
    if dropped and not DRY:
        with open(DROPPED, "a") as f:
            if f.tell() == 0:
                f.write("# Dropped design rules\n\nThe capture hook skips these.\n\n")
            f.writelines(f"- **{it.slug}:** {it.text}\n" for it in dropped)


def read_inbox():
    """Returns raw text, parts, kept, dropped, waiting. Waiting rules have no score yet:
    the check did not reach them, so they stay in the inbox for the next run."""
    if not os.path.exists(INBOX):
        return "", [], [], [], []
    raw = open(INBOX).read()
    parts = CHECK.parse(raw)
    kept, dropped, waiting = [], [], []
    for it in CHECK.items(parts):
        if it.score is None and not it.removal:
            waiting.append(it)
        elif it.ticked:
            kept.append(it)
        elif not it.removal:  # an unticked removal just keeps the old rule
            dropped.append(it)
    return raw, parts, kept, dropped, waiting


def clear_inbox(raw, parts):
    if DRY:
        return
    # Keep the rules still waiting for a check, under their headings.
    body, heading, pending = [], None, []
    for p in parts + ["## end"]:
        if isinstance(p, str) and p.startswith("## "):
            if pending:
                body += ["", heading, ""] + [l for it in pending for l in it.render()]
            heading, pending = p, []
        elif isinstance(p, CHECK.Item) and p.score is None and not p.removal:
            pending.append(p)
    # The capture hook may have appended while we worked. Keep anything new.
    now = open(INBOX).read()
    tail = now[len(raw):] if now.startswith(raw) else ""
    open(INBOX, "w").write(INBOX_HEADER + ("\n".join(body) + "\n" if body else "") + tail)


def git(*args):
    return subprocess.run(["git", "-C", REPO, *args], capture_output=True, text=True)


def bump_version():
    """Bump the dallas-os patch version in plugin.json and the marketplace."""
    pj = f"{REPO}/plugins/dallas-os/.claude-plugin/plugin.json"
    mj = f"{REPO}/.claude-plugin/marketplace.json"
    data = json.load(open(pj))
    a, b, c = (int(x) for x in data["version"].split("."))
    version = f"{a}.{b}.{c + 1}"
    data["version"] = version
    json.dump(data, open(pj, "w"), indent=2)
    open(pj, "a").write("\n")
    market = json.load(open(mj))
    for p in market["plugins"]:
        if p["name"] == "dallas-os":
            p["version"] = version
    json.dump(market, open(mj, "w"), indent=2)
    open(mj, "a").write("\n")
    return version


def publish(count):
    paths = ["plugins/dallas-os/skills/design"]
    if not git("status", "--porcelain", "--", *paths).stdout.strip():
        log("nothing to publish")
        return
    if DRY:
        log(f"would commit and push {count} new rules")
        return
    version = bump_version()
    paths += ["plugins/dallas-os/.claude-plugin/plugin.json", ".claude-plugin/marketplace.json"]
    git("add", "--", *paths)
    msg = f"dallas-os {version}: {count} design rules from {date.today()}" if count else f"dallas-os {version}: update the design skill"
    # Commit only these paths, so other uncommitted work stays out of it.
    r = git("commit", "-m", msg, "--", *paths)
    if r.returncode:
        log(f"commit failed: {r.stderr.strip() or r.stdout.strip()}")
        return
    r = git("push")
    if r.returncode:
        log(f"push failed: {r.stderr.strip()}")
        warn(f"The design rules were committed, but `git push` failed. Run `git -C {REPO} push` to publish them.")
        return
    log(f"published {version} ({count} new rules)")
    # Pull the new version into this Mac's Claude, so /design has the rules tomorrow.
    env = dict(os.environ, DESIGN_RULES_HOOK="1")
    for cmd in ([CHECK.claude_bin(), "plugin", "marketplace", "update", "dallas-claude-plugins"],
                [CHECK.claude_bin(), "plugin", "update", "dallas-os@dallas-claude-plugins"]):
        r = subprocess.run(cmd, capture_output=True, text=True, env=env, cwd=HOME)
        if r.returncode:
            log(f"{' '.join(cmd[1:])} failed: {(r.stderr or r.stdout).strip()}")
            return
    log(f"installed {version}")


def warn(text):
    if not DRY:
        with open(INBOX, "a") as f:
            f.write(f"\n> [!warning] Publish problem · {datetime.now():%Y-%m-%d %H:%M}\n> {text}\n")


def main():
    os.makedirs(REFS, exist_ok=True)
    # Check any rules that came in since the last check, so nothing unscored is published.
    if not DRY:
        try:
            CHECK.check_inbox()
        except Exception as e:
            log(f"check failed: {e}")
            warn(f"The check could not run ({e}). Unchecked rules wait for the next night.")
    raw, parts, kept, dropped, waiting = read_inbox()
    count = add_rules(kept)
    drop_rules(dropped)
    if raw:
        clear_inbox(raw, parts)
    log(f"inbox: {len(kept)} kept ({count} new), {len(dropped)} dropped, {len(waiting)} waiting")
    publish(count)
    # Then fill the inbox for tomorrow from sessions that are still open.
    subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.realpath(__file__)), "capture.py"), "--sweep"], timeout=3600)


def start_if_due():
    """Start a detached run if none happened since the last 11:30 PM."""
    now = datetime.now()
    cutoff = now.replace(hour=23, minute=30, second=0, microsecond=0)
    if now < cutoff:
        cutoff -= timedelta(days=1)
    try:
        last = datetime.fromisoformat(open(LAST_RUN).read().strip())
    except Exception:
        last = datetime.min
    if last >= cutoff:
        return
    # Claim the run first, so two sessions starting together don't both publish.
    open(LAST_RUN, "w").write(now.isoformat(timespec="seconds"))
    subprocess.Popen(
        [sys.executable, __file__],
        stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        start_new_session=True,
    )


if __name__ == "__main__":
    if "--if-due" in sys.argv:
        start_if_due()
        sys.exit(0)
    try:
        main()
    except Exception as e:
        log(f"error: {e}")
        warn(f"The nightly publish stopped: {e}")
