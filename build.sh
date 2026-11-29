#!/usr/bin/env bash
# Build the public site into _site/. Used by Cloudflare Pages
# (build command: bash build.sh, output directory: _site) and by the
# GitHub Pages workflow. No installs: Python standard library only.
set -euo pipefail
cd "$(dirname "$0")"

# Rebuild the all-guides page from the guide folders.
python3 tools/build-guides.py

# Copy only the public files, so docs, mockups, tools/ and the guide
# template never get published.
rm -rf _site
mkdir _site
cp -R CNAME index.html 404.html .nojekyll favicon.svg favicon-32.png apple-touch-icon.png \
  assets g which-ai claude-master guides _site/
rm -rf _site/g/_template

echo "Built _site/"
