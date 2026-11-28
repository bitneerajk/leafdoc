#!/usr/bin/env bash
# Usage:  ./push_to_github.sh <github-username> <your-email>
# Needs the GitHub CLI (gh) logged in:  gh auth login
set -e
USER_NAME="$1"; EMAIL="$2"
[ -z "$USER_NAME" ] || [ -z "$EMAIL" ] && { echo "usage: $0 <github-username> <email>"; exit 1; }
git config user.name  "Neeraj"
git config user.email "$EMAIL"
git add -A
git commit -m "Initial commit: LeafDoc – AI Plant Disease Detection System (MCSP-232)" || true
gh repo create "$USER_NAME/leafdoc" --public --source=. --remote=origin --push
echo "Done: https://github.com/$USER_NAME/leafdoc"
