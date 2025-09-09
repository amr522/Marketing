#!/usr/bin/env bash
set -euo pipefail

# Create a new GitHub repo for this project and set it as origin.
# Requires env var GITHUB_TOKEN with repo scope. Optional: GITHUB_ORG.

REPO_NAME=${1:-$(basename "$(pwd)")}
VISIBILITY=${VISIBILITY:-private} # private|public
# Choose remote protocol: ssh|https (default ssh per request)
REMOTE=${REMOTE:-ssh}

if [[ -z "${GITHUB_TOKEN:-}" ]]; then
  echo "ERROR: GITHUB_TOKEN is not set."
  echo "Create a classic token with 'repo' scope: https://github.com/settings/tokens"
  echo "Then: export GITHUB_TOKEN=YOUR_TOKEN"
  exit 1
fi

API=https://api.github.com
HDRS=( -H "Authorization: token ${GITHUB_TOKEN}" -H "Accept: application/vnd.github+json" )

if ! command -v jq >/dev/null 2>&1; then
  echo "ERROR: 'jq' is required. Install with:"
  echo "  brew install jq     # macOS (Homebrew)"
  echo "  sudo apt-get install jq  # Debian/Ubuntu"
  exit 1
fi

if [[ -n "${GITHUB_ORG:-}" ]]; then
  OWNER="$GITHUB_ORG"
  URL_PATH="/orgs/${OWNER}/repos"
else
  OWNER=$(curl -fsSL "${API}/user" "${HDRS[@]}" | jq -r .login)
  if [[ -z "$OWNER" || "$OWNER" == "null" ]]; then
    echo "ERROR: Unable to fetch authenticated user. Check GITHUB_TOKEN."
    exit 1
  fi
  URL_PATH="/user/repos"
fi

echo "Creating GitHub repo: ${OWNER}/${REPO_NAME} (visibility: ${VISIBILITY})"
PAYLOAD=$(jq -n --arg name "$REPO_NAME" --arg vis "$VISIBILITY" --arg desc "Marketing automation and pipeline for 41 Bistro" '{name:$name, private:($vis=="private"), description:$desc, has_issues:true, has_wiki:false, auto_init:false}')

RESP=$(curl -fsS -X POST "${API}${URL_PATH}" "${HDRS[@]}" -d "$PAYLOAD" )
HTML_URL=$(echo "$RESP" | jq -r .html_url)
CLONE_URL=$(echo "$RESP" | jq -r .clone_url)
SSH_URL=$(echo "$RESP" | jq -r .ssh_url)

if [[ -z "$HTML_URL" || "$HTML_URL" == "null" ]]; then
  echo "$RESP" | jq '.' || true
  echo "ERROR: Repo creation appears to have failed."
  exit 1
fi

echo "Repo created: $HTML_URL"

# Initialize git repo if needed
if ! git rev-parse --git-dir >/dev/null 2>&1; then
  git init
fi

# Set remote origin based on protocol preference
if [[ "$REMOTE" == "ssh" ]]; then
  REMOTE_URL="$SSH_URL"
else
  REMOTE_URL="$CLONE_URL"
fi

if git remote get-url origin >/dev/null 2>&1; then
  git remote set-url origin "$REMOTE_URL"
else
  git remote add origin "$REMOTE_URL"
fi

echo
echo "Next steps:"
echo "  1) Review .gitignore for sensitive files (already added)."
echo "  2) Stage and commit your files:"
echo "     git add -A && git commit -m 'Initial commit'"
echo "  3) Push to GitHub:"
echo "     git push -u origin master  # or main depending on default branch"
echo
echo "Current remote: $(git remote get-url origin)"
echo "(Set protocol via REMOTE=ssh|https)"
echo
