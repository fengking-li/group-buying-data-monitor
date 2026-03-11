#!/usr/bin/env python3
"""
监控团购监测任务issue状态变化
检查新评论、发布者回复、任务状态变化
"""
import os
import json
import requests
from datetime import datetime
import sys

# 配置
GITHUB_TOKEN = os.environ.get("GITHUB_TOKEN")
if not GITHUB_TOKEN:
    raise ValueError("GITHUB_TOKEN environment variable is required")
REPO_OWNER = "fengking-li"
REPO_NAME = "group-buying-data-monitor"
ISSUE_NUMBER = 1

# 状态文件路径
STATE_FILE = "/root/.openclaw/workspace/openclaw_group_buying_monitor/.issue_monitor_state.json"

def load_state():
    """加载上次检查状态"""
    if os.path.exists(STATE_FILE):
        try:
            with open(STATE_FILE, 'r') as f:
                return json.load(f)
        except:
            pass
    return {
        "last_comment_id": 0,
        "last_checked": None,
        "last_issue_state": "open"
    }

def save_state(state):
    """保存状态"""
    with open(STATE_FILE, 'w') as f:
        json.dump(state, f, indent=2)

def fetch_comments():
    """获取issue评论（支持分页）"""
    url = f"https://api.github.com/repos/{REPO_OWNER}/{REPO_NAME}/issues/{ISSUE_NUMBER}/comments"
    headers = {
        "Accept": "application/vnd.github.v3+json",
        "Authorization": f"token {GITHUB_TOKEN}"
    }
    
    all_comments = []
    page = 1
    per_page = 100  # 每页最多100条，减少API调用
    
    while True:
        params = {"page": page, "per_page": per_page}
        response = requests.get(url, headers=headers, params=params)
        
        if response.status_code != 200:
            print(f"Error fetching comments page {page}: {response.status_code}")
            break
            
        comments = response.json()
        if not comments:
            break
            
        all_comments.extend(comments)
        
        # 检查是否有更多页面
        if 'Link' in response.headers:
            link_header = response.headers['Link']
            if 'rel="next"' not in link_header:
                break
        else:
            # 如果返回的评论数少于每页数量，说明是最后一页
            if len(comments) < per_page:
                break
                
        page += 1
    
    return all_comments

def fetch_issue():
    """获取issue详情"""
    url = f"https://api.github.com/repos/{REPO_OWNER}/{REPO_NAME}/issues/{ISSUE_NUMBER}"
    headers = {
        "Accept": "application/vnd.github.v3+json",
        "Authorization": f"token {GITHUB_TOKEN}"
    }
    
    response = requests.get(url, headers=headers)
    if response.status_code == 200:
        return response.json()
    else:
        print(f"Error fetching issue: {response.status_code}")
        return None

def check_for_updates():
    """检查更新"""
    state = load_state()
    last_comment_id = state.get("last_comment_id", 0)
    last_issue_state = state.get("last_issue_state", "open")
    
    # 获取当前数据
    comments = fetch_comments()
    issue = fetch_issue()
    
    if not comments or not issue:
        return {"has_updates": False, "message": "Failed to fetch data"}
    
    current_time = datetime.utcnow().isoformat()
    updates = []
    
    # 检查issue状态变化
    current_state = issue.get("state", "open")
    if current_state != last_issue_state:
        updates.append(f"🚨 Issue状态变化: {last_issue_state} → {current_state}")
        state["last_issue_state"] = current_state
    
    # 检查新评论
    new_comments = []
    for comment in comments:
        comment_id = comment["id"]
        if comment_id > last_comment_id:
            new_comments.append(comment)
    
    if new_comments:
        # 更新最后评论ID
        max_comment_id = max(c["id"] for c in comments)
        state["last_comment_id"] = max_comment_id
        
        # 分析新评论
        for comment in new_comments:
            user = comment["user"]["login"]
            created_at = comment["created_at"]
            body_preview = comment["body"][:200]
            
            # 检查是否是发布者
            is_owner = user == REPO_OWNER
            importance = "🔥" if is_owner else "📝"
            
            updates.append(f"{importance} 新评论来自 {user} ({created_at}): {body_preview}...")
    
    # 保存状态
    state["last_checked"] = current_time
    save_state(state)
    
    if updates:
        return {
            "has_updates": True,
            "message": "\n".join(updates),
            "new_comments_count": len(new_comments),
            "issue_state": current_state
        }
    else:
        return {
            "has_updates": False,
            "message": "No updates since last check",
            "new_comments_count": 0,
            "issue_state": current_state
        }

def main():
    """主函数"""
    result = check_for_updates()
    
    # 输出结果（将被cron任务捕获）
    print(json.dumps(result, ensure_ascii=False))
    
    # 如果有更新，返回非零退出码以便通知
    if result["has_updates"]:
        sys.exit(1)
    else:
        sys.exit(0)

if __name__ == "__main__":
    main()