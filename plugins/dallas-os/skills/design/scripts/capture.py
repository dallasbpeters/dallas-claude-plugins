#!/usr/bin/env python3
"""SessionEnd hook: find design decisions Dallas made in the session and add
them as rule candidates to the Almanac Desk inbox note.

The hook returns at once. A detached worker asks Claude (Haiku, no tools)
to turn the messages into rules, then appends them to the inbox.
"""
import glob
import json
import os
import re
import subprocess
import sys
import time
from datetime import date

HOME = os.path.expanduser("~")
INBOX = f"{HOME}/.almanac-desk/assistant/memory/notes/design-rules-inbox.md"
REFS = f"{HOME}/Development/dallas-claude-plugins/plugins/dallas-os/skills/design/references"
DROPPED = f"{HOME}/.claude/hooks/design-rules-dropped.md"
STATE = f"{HOME}/.claude/hooks/design-rules-state.json"
LOG = f"{HOME}/.claude/hooks/design-rules.log"

KW = re.compile(r"\b(colou?rs?|font|typo|type ?scale|weight|bold|spacing|padding|margin|gap|radius|rounded|corner|shadow|border|align|center|layout|grid|column|width|height|size|bigger|smaller|larger|darker|lighter|contrast|hover|animation|motion|transition|icon|button|card|modal|header|nav|sidebar|whitespace|dense|cramped|clean|minimal|brand|token|optics|theme|dark mode|light mode|gradient|opacity|blur|logo|image|photo|chart|label|copy|wording|tone|placeholder|empty state|mobile|responsive|breakpoint|ui|ux|design|looks?|feel|ugly|pretty|style|css)\b", re.I)
CUE = re.compile(r"\b(don'?t|do not|never|always|instead|prefer|should|make it|too |not |no,|less|more|remove|use |i want|i like|i don'?t like|rather|change|why (is|did|are))\b", re.I)
SKIP = re.compile(r"^(<command-|<local-command|Caveat:|\[Request interrupted|<system-reminder|<task-notification|This session is being continued)")
CATEGORIES = "typography, color, spacing-layout, components, motion, icons-imagery, charts-data, ux-patterns, ui-copy, accessibility, brand, process-tools"


def claude_bin():
    import shutil
    for p in (shutil.which("claude"), f"{HOME}/.local/bin/claude", "/opt/homebrew/bin/claude", "/usr/local/bin/claude"):
        if p and os.path.exists(p):
            return p
    raise FileNotFoundError("claude CLI not found")


def log(msg):
    with open(LOG, "a") as f:
        f.write(f"{date.today()} {msg}\n")


def load_state():
    try:
        return json.load(open(STATE))
    except Exception:
        return {}


def user_messages(path, after):
    out, typed, sdk = [], 0, False
    for line in open(path, errors="ignore"):
        try:
            d = json.loads(line)
        except Exception:
            continue
        if d.get("type") != "user" or d.get("isMeta") or d.get("isSidechain"):
            continue
        sdk = sdk or str(d.get("entrypoint", "")).startswith("sdk")
        ts = d.get("timestamp", "")
        ct = d.get("message", {}).get("content")
        if isinstance(ct, list):
            ct = "\n".join(x.get("text", "") for x in ct if isinstance(x, dict) and x.get("type") == "text")
        if not isinstance(ct, str):
            continue
        t = re.sub(r"<pasted_content.*?</pasted_content[^>]*>", "[paste]", ct.strip(), flags=re.S)
        if len(t) < 12 or SKIP.match(t):
            continue
        typed += 1
        if ts > after:
            out.append((ts, t[:1500]))
    # Dallas's coding apps run Claude through the Agent SDK too. Scripted runs (lint fixes,
    # claude -p) are the SDK sessions with only a message or two.
    return [] if sdk and typed < 3 else out


def collect(path, sid, cwd):
    """The design messages typed since this session was last read, as a job, or None."""
    state = load_state()
    msgs = user_messages(path, state.get(sid, ""))
    if not msgs:
        return None
    state[sid] = msgs[-1][0]
    json.dump(state, open(STATE, "w"))
    hits = [t for _, t in msgs if KW.search(t) and CUE.search(t)]
    return {"cwd": cwd, "messages": hits} if hits else None


def hook():
    if os.environ.get("DESIGN_RULES_HOOK"):
        return
    data = json.load(sys.stdin)
    path, sid = data.get("transcript_path"), data.get("session_id", "")
    if not path or not os.path.exists(path):
        return
    job = collect(path, sid, data.get("cwd", ""))
    if not job:
        return
    subprocess.Popen(
        [sys.executable, __file__, "--worker"],
        stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        start_new_session=True,
    ).stdin.write(json.dumps(job).encode())


def sweep():
    """Read sessions that are still open. SessionEnd only fires when a session closes, and
    long sessions can stay open for days. The nightly publish runs this after it publishes."""
    since = time.time() - 3 * 86400
    for path in glob.glob(f"{HOME}/.claude/projects/*/*.jsonl"):
        if os.path.getmtime(path) < since:
            continue
        cwd = ""
        for line in open(path, errors="ignore"):
            m = re.search(r'"cwd":"([^"]*)"', line)
            if m:
                cwd = m.group(1)
                break
        job = collect(path, os.path.basename(path)[:-6], cwd)
        if job:
            extract(job)


def worker():
    extract(json.load(sys.stdin))


def extract(job):
    project = os.path.basename(job["cwd"].rstrip("/")) or "unknown"
    known = ""
    if os.path.isdir(REFS):
        known = "".join(open(os.path.join(REFS, n)).read() for n in sorted(os.listdir(REFS)) if n.endswith(".md"))
    for p in (DROPPED, INBOX):
        if os.path.exists(p):
            known += "\n" + open(p).read()
    prompt = f"""Dallas is a product designer. Below are messages he typed to Claude in one session.
Find DESIGN decisions or taste he would want applied in NEW projects too (visual design, type, color,
spacing, layout, components, motion, icons, charts, UX patterns, UI copy, accessibility, brand, design process).
Skip one-off bug reports, task steps, and anything already covered by the known rules or the dropped rules.

Reply with ONLY a JSON array (empty [] if none) of
{{"category": one of [{CATEGORIES}], "rule": short imperative sentence, "why": short reason or ""}}.

Known rules:
{known[-40000:]}

Messages:
""" + "\n---\n".join(job["messages"])[:30000]
    env = dict(os.environ, DESIGN_RULES_HOOK="1")
    try:
        r = subprocess.run(
            [claude_bin(), "-p", "--model", "haiku", "--tools", "", "--strict-mcp-config",
             "--no-session-persistence", "--settings", '{"disableAllHooks":true}'],
            input=prompt, capture_output=True, text=True, timeout=300, env=env, cwd=HOME,
        )
        m = re.search(r"\[.*\]", r.stdout, re.S)
        rules = json.loads(m.group(0)) if m else []
    except Exception as e:
        log(f"{project}: failed: {e}")
        return
    if not rules:
        log(f"{project}: no new rules")
        return
    new = not os.path.exists(INBOX)
    with open(INBOX, "a") as f:
        if new:
            f.write("# Design rules inbox\n\nNew design rules found in your Claude sessions. A check scores each rule from 1 to 5 (`★`) against the rules the skill already has. Rules that score 3 or more come in ticked; weaker ones come in unticked with the reason. A rule that says an old one better lists it under Replaces. Untick any rule you do not want, or edit its words.\n\nAfter 11:30 PM each night, the first Claude session you start sends ticked rules to the `design` skill in the dallas-os plugin, which is then committed and pushed. Unticked rules are dropped.\n")
        f.write(f"\n## {date.today()} · {project}\n\n")
        for x in rules:
            why = f" ({x['why']})" if x.get("why") else ""
            f.write(f"- [x] **{x.get('category', 'other')}:** {x['rule']}{why}\n")
    log(f"{project}: {len(rules)} rules")
    # Score and rank them now, so the inbox shows the check during the day.
    subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.realpath(__file__)), "design_rules_check.py")],
                   capture_output=True, timeout=900)


if __name__ == "__main__":
    try:
        if "--worker" in sys.argv:
            worker()
        elif "--sweep" in sys.argv:
            sweep()
        else:
            hook()
    except Exception as e:
        log(f"error: {e}")
