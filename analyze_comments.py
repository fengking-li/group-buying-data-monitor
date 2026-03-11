#!/usr/bin/env python3
import json
import requests
import re

def fetch_comments():
    url = "https://api.github.com/repos/fengking-li/group-buying-data-monitor/issues/1/comments"
    headers = {"Accept": "application/vnd.github.v3+json"}
    
    response = requests.get(url, headers=headers)
    if response.status_code == 200:
        return response.json()
    else:
        print(f"Error fetching comments: {response.status_code}")
        return []

def analyze_comments(comments):
    print(f"Total comments: {len(comments)}")
    
    # Check for claim keywords
    claim_keywords = ["认领", "领取", "申请", "claim", "接手", "接受", "承担", "我来做", "我做", "交付", "里程碑"]
    claim_comments = []
    
    for i, comment in enumerate(comments):
        user = comment['user']['login']
        created_at = comment['created_at']
        body = comment['body']
        comment_id = comment['id']
        
        # Check for claim keywords
        has_claim = any(keyword in body for keyword in claim_keywords)
        
        if has_claim:
            claim_comments.append({
                'index': i,
                'user': user,
                'created_at': created_at,
                'preview': body[:200],
                'has_claim': True
            })
        
        # Print first few comments
        if i < 3:
            print(f"\n--- Comment {i+1} by {user} at {created_at} ---")
            print(body[:500])
    
    print(f"\n=== CLAIM ANALYSIS ===")
    print(f"Potential claims found: {len(claim_comments)}")
    
    for claim in claim_comments:
        print(f"\nClaim {claim['index']+1} by {claim['user']} at {claim['created_at']}:")
        print(f"Preview: {claim['preview']}")
    
    # Check if there's an accepted claim (look for owner replies)
    print(f"\n=== TASK STATUS ===")
    if len(claim_comments) > 0:
        latest_claim = claim_comments[-1]
        print(f"Latest potential claim by {latest_claim['user']} at {latest_claim['created_at']}")
        print("Task may still be open if no acceptance from owner.")
    else:
        print("No clear claim found. Task is likely open.")
    
    return claim_comments

if __name__ == "__main__":
    comments = fetch_comments()
    analyze_comments(comments)