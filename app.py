# app.py
import os
from datetime import datetime, timedelta

import requests
from flask import Flask, jsonify, render_template, request
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "dev-secret-change-me")

CLAUDE_API_KEY = os.environ.get("CLAUDE_API_KEY", "")
CLAUDE_BASE_URL = os.environ.get("CLAUDE_BASE_URL", "https://api.anthropic.com/v1")

# ============================================================
# 占位数据（后续替换为数据库查询）
# ============================================================

FAKE_ACCOUNT = {
    "name": "示例用户",
    "email": "user@example.com",
    "registered_at": "2025-01-01",
    "expires_at": "2026-01-01",
    "email_verified": False,
    "tokens_remaining": 12_500_000,
    "tokens_month_used": 3_500_000,
    "tokens_total_used": 42_500_000,
    "balance_remaining": 128.50,
    "balance_month_used": 42.30,
    "balance_total_used": 471.70,
}

API_ENDPOINTS = [
    {"id": "anthropic", "name": "Anthropic Claude", "base_url": CLAUDE_BASE_URL,
     "docs": "https://docs.anthropic.com"},
]

MODELS = [
    {"provider": "Anthropic", "name": "claude-opus-4-20250514",   "context": "200K", "type": "文本/图像", "status": "可用"},
    {"provider": "Anthropic", "name": "claude-sonnet-4-20250514", "context": "200K", "type": "文本/图像", "status": "可用"},
    {"provider": "Anthropic", "name": "claude-3-7-sonnet-20250219","context": "200K", "type": "文本/图像", "status": "可用"},
    {"provider": "Anthropic", "name": "claude-3-5-haiku-20241022", "context": "200K", "type": "文本",     "status": "可用"},
    {"provider": "Anthropic", "name": "claude-3-5-sonnet-20241022","context": "200K", "type": "文本/图像", "status": "可用"},
]

API_KEYS = [
    {"name": "默认密钥", "key": "sk-ant-****************abcd", "created_at": "2025-01-10",
     "last_used": "2025-06-01 12:30", "status": "启用"},
    {"name": "测试密钥", "key": "sk-ant-****************wxyz", "created_at": "2025-03-22",
     "last_used": "—", "status": "停用"},
]


# ============================================================
# 页面
# ============================================================

@app.route("/")
def index():
    return render_template(
        "dashboard.html",
        account=FAKE_ACCOUNT,
        endpoints=API_ENDPOINTS,
        models=MODELS,
        api_keys=API_KEYS,
    )


# ============================================================
# API
# ============================================================

@app.get("/api/summary")
def api_summary():
    return jsonify(FAKE_ACCOUNT)


@app.get("/api/hourly-usage")
def api_hourly_usage():
    hours = min(int(request.args.get("hours", 24)), 168)
    now = datetime.now().replace(minute=0, second=0, microsecond=0)
    labels, tokens, cost = [], [], []
    for i in range(hours - 1, -1, -1):
        t = now - timedelta(hours=i)
        labels.append(t.strftime("%m-%d %H:00"))
        tokens.append(0)   # TODO: 从数据库读取
        cost.append(0.0)
    return jsonify({"labels": labels, "tokens": tokens, "cost": cost})


@app.post("/api/test-connection")
def api_test_connection():
    data = request.get_json(silent=True) or {}
    provider = data.get("provider", "anthropic")

    if not CLAUDE_API_KEY:
        return jsonify({"ok": False, "status": 0,
                        "error": "未配置 CLAUDE_API_KEY，请在 .env 中设置"})

    try:
        if provider == "anthropic":
            resp = requests.get(
                f"{CLAUDE_BASE_URL}/models",
                headers={
                    "x-api-key": CLAUDE_API_KEY,
                    "anthropic-version": "2023-06-01",
                },
                timeout=15,
            )
        else:
            return jsonify({"ok": False, "status": 0, "error": f"未知供应商: {provider}"})

        return jsonify({
            "ok": resp.status_code < 400,
            "status": resp.status_code,
            "body": resp.text[:300],
        })
    except requests.RequestException as exc:
        return jsonify({"ok": False, "status": 0, "error": str(exc)})


@app.post("/api/change-password")
def api_change_password():
    data = request.get_json(silent=True) or {}
    old = data.get("old_password", "")
    new = data.get("new_password", "")
    if not old or not new:
        return jsonify({"ok": False, "message": "请填写完整"}), 400
    if len(new) < 8:
        return jsonify({"ok": False, "message": "新密码至少 8 位"}), 400
    # TODO: 校验旧密码、写库
    return jsonify({"ok": True, "message": "密码已更新（演示，未真正修改）"})


@app.post("/api/send-verification")
def api_send_verification():
    # TODO: 发送验证邮件
    return jsonify({"ok": True, "message": "验证邮件已发送（演示）"})


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)