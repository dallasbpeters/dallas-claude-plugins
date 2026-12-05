# Design rules scripts

These scripts let the `design` skill learn from your Claude Code sessions.

1. **Capture** (`capture.py`, a SessionEnd hook): reads what you typed in the session, and asks Claude Haiku for design decisions you would want in new projects. They go to an inbox note as ticked rules.
2. **Check** (`design_rules_check.py`): Claude Sonnet scores each new rule from 1 to 5 against the rules the skill already has. It unticks feature requests, vague rules, and duplicates, with the reason. If a rule says an old one better, it lists the old rule under `Replaces:`. `--audit` does the same for the rules already in the skill, and proposes merges and removals.
3. **Publish** (`publish.py`, nightly): adds the ticked rules to `references/`, removes replaced ones, sorts each file best rule first, then commits, pushes, and updates the installed plugin. Unticked rules are remembered, so capture does not find them again.

## Set up

The paths at the top of each script assume Almanac Desk (`~/.almanac-desk/assistant/memory/notes/design-rules-inbox.md`) and this repo at `~/Development/dallas-claude-plugins`. Change `INBOX`, `REFS`, and `REPO` to fit your setup.

Link the scripts where the hooks expect them, then add the hooks to `~/.claude/settings.json`:

```sh
S=~/Development/dallas-claude-plugins/plugins/dallas-os/skills/design/scripts
ln -sf $S/capture.py ~/.claude/hooks/design-rules-capture.py
ln -sf $S/publish.py ~/.claude/hooks/design-rules-publish.py
ln -sf $S/design_rules_check.py ~/.claude/hooks/design_rules_check.py
```

```json
"SessionEnd":   [{"hooks": [{"type": "command", "command": "python3 \"$HOME/.claude/hooks/design-rules-capture.py\"", "timeout": 15}]}],
"SessionStart": [{"hooks": [{"type": "command", "command": "python3 \"$HOME/.claude/hooks/design-rules-publish.py\" --if-due", "timeout": 10}]}]
```

Publish runs from a Claude session (the first one after 11:30 PM), not launchd: macOS does not let a background job read an inbox in iCloud.

## Tests

- Free, no Claude calls: `python3 -m unittest discover -s plugins/dallas-os/skills/design/scripts/tests -q` (also part of `scripts/test.sh`).
- Eval, a few cents: `python3 plugins/dallas-os/skills/design/scripts/tests/design_rules_eval.py`. Thirteen labeled rules run through the real check; it must agree 85% of the time. On 2026-12-05 it agreed 26 of 26 over two runs.
