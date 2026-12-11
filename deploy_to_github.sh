#!/usr/bin/env bash
set -euo pipefail
REPO_URL="${1:-https://github.com/jaeyong-planner/vlam-service-labs.git}"
git init -b main
git add .
git commit -m "Add VLAM 18-chapter interactive simulator, Colab workbook, and README"
git remote remove origin 2>/dev/null || true
git remote add origin "$REPO_URL"
git push -u origin main
echo "Done! Enable GitHub Pages (Settings -> Pages -> Branch: main / root) to launch index.html."
