#!/usr/bin/env bash
# Bumps the patch version of every plugin with staged changes, in its
# plugin.json and in the marketplace, unless the version was already changed
# by hand in this commit. Run by the pre-commit hook (scripts/install-hooks.sh).
#   scripts/bump-versions.sh          bump plugins with staged changes
#   scripts/bump-versions.sh life-admin   bump one plugin now
set -euo pipefail
cd "$(dirname "$0")/.."

market=.claude-plugin/marketplace.json

if [ $# -gt 0 ]; then
  plugins="$*"
  force=1
else
  plugins=$(git diff --cached --name-only -- plugins/ \
    | grep -v '/evals/results/' | cut -d/ -f2 | sort -u)
  force=0
fi

for p in $plugins; do
  manifest="plugins/$p/.claude-plugin/plugin.json"
  [ -f "$manifest" ] || continue
  now=$(python3 -c "import json,sys;print(json.load(open(sys.argv[1]))['version'])" "$manifest")
  before=$(git show "HEAD:$manifest" 2>/dev/null \
    | python3 -c "import json,sys;print(json.load(sys.stdin)['version'])" 2>/dev/null || echo "")
  if [ "$force" = 0 ] && [ -n "$before" ] && [ "$now" != "$before" ]; then
    echo "  $p already at $now"
    continue
  fi
  new=$(python3 - "$manifest" "$market" "$p" <<'EOF'
import json, sys
manifest, market, name = sys.argv[1:4]
m = json.load(open(manifest))
major, minor, patch = (int(x) for x in m["version"].split("."))
new = f"{major}.{minor}.{patch + 1}"
m["version"] = new
open(manifest, "w").write(json.dumps(m, indent=2, ensure_ascii=False) + "\n")
mk = json.load(open(market))
for entry in mk["plugins"]:
    if entry["name"] == name:
        entry["version"] = new
open(market, "w").write(json.dumps(mk, indent=2, ensure_ascii=False) + "\n")
print(new)
EOF
)
  git add "$manifest" "$market"
  echo "  $p $now → $new"
done
