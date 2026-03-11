#!/bin/bash
set -e

# GitHub token from environment variable
if [ -z "$GITHUB_TOKEN" ]; then
    echo "❌ Error: GITHUB_TOKEN environment variable is not set"
    echo "Please set your GitHub token: export GITHUB_TOKEN=your_token_here"
    exit 1
fi

REPO_OWNER="fengking-li"
REPO_NAME="group-buying-data-monitor"
ISSUE_NUMBER=1

COMMENT_FILE="github_reply.md"
COMMENT_BODY=$(cat "$COMMENT_FILE" | jq -Rs .)

echo "Sending comment to GitHub issue..."
echo "Comment length: ${#COMMENT_BODY} characters"

RESPONSE=$(curl -s -X POST \
  -H "Accept: application/vnd.github.v3+json" \
  -H "Authorization: token $GITHUB_TOKEN" \
  "https://api.github.com/repos/$REPO_OWNER/$REPO_NAME/issues/$ISSUE_NUMBER/comments" \
  -d "{\"body\": $(echo $COMMENT_BODY)}")

echo "Response: $RESPONSE"

# Check if successful
COMMENT_URL=$(echo "$RESPONSE" | jq -r '.html_url // empty')
if [ -n "$COMMENT_URL" ]; then
    echo "✅ Comment posted successfully!"
    echo "Comment URL: $COMMENT_URL"
else
    echo "❌ Failed to post comment"
    echo "Error: $RESPONSE"
    exit 1
fi