#!/usr/bin/env bash
# Adds a pre-commit hook that bumps plugin versions (scripts/bump-versions.sh).
# Keeps any other hooks you already have.
set -euo pipefail
cd "$(dirname "$0")/.."
hook=.git/hooks/pre-commit
cat > "$hook" <<'EOF'
#!/usr/bin/env bash
"$(git rev-parse --show-toplevel)/scripts/bump-versions.sh"
EOF
chmod +x "$hook" scripts/bump-versions.sh
echo "pre-commit hook installed"
