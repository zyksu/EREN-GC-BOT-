import os
import time
import random
import threading
import traceback
from datetime import datetime
from flask import Flask, render_template, jsonify, request
from instagrapi import Client
from apscheduler.schedulers.background import BackgroundScheduler
import config

app = Flask(__name__)

bot_status = "stopped"
bot_running = False
cl = Client()
last_seen_msg_id = None
welcome_cooldowns = {}
scheduler = None
error_log = ""

stats = {
    "total_welcomes": 0,
    "total_admin_dms": 0,
    "total_messages_today": 0,
    "members_added": 0,
    "members_removed": 0,
    "active_users_today": set(),
    "last_activity": "Never",
}
current_members = set()

def get_random_emojis(arr):
    return random.choice(arr) + random.choice(arr)

def parse_netscape(cookie_text):
    cookies = {}
    for line in cookie_text.split('\n'):
        line = line.strip()
        if not line or line.startswith('#'):
            continue
        parts = line.split('\t')
        if len(parts) >= 7:
            cookies[parts[5]] = parts[6]
    return cookies

def safe_send(thread_id, text):
    try:
        time.sleep(random.uniform(config.MIN_DELAY, config.MAX_DELAY))
        cl.direct_send(text, thread_ids=[thread_id])
        stats["last_activity"] = datetime.now().strftime("%H:%M:%S")
        print(f"[Send] {text[:60]}", flush=True)
        return True
    except Exception as e:
        print(f"[Send Error] {e}", flush=True)
        return False

def bot_loop():
    global last_seen_msg_id, bot_running, current_members, bot_status, error_log
    print("[Bot] Polling loop started", flush=True)
    while bot_running:
        try:
            messages = cl.direct_messages(config.GROUP_ID, amount=15)
            if not messages:
                time.sleep(config.POLL_INTERVAL)
                continue
            messages.reverse()
            today_start = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0).timestamp()
            for msg in messages:
                if msg.id == last_seen_msg_id:
                    continue
                if str(msg.user_id) == str(cl.user_id):
                    last_seen_msg_id = msg.id
                    continue
                last_seen_msg_id = msg.id
                user_id = str(msg.user_id)
                text = msg.text or ""
                stats["active_users_today"].add(user_id)
                stats["total_messages_today"] += 1
                try:
                    username = cl.username_from_user_id(user_id)
                except:
                    username = user_id
                now = time.time()
                last_welcome = welcome_cooldowns.get(user_id, 0)
                if now - last_welcome > config.WELCOME_COOLDOWN:
                    welcome_cooldowns[user_id] = now
                    template = random.choice(config.WELCOME_TEMPLATES)
                    emoji = get_random_emojis(config.EMOJIS)
                    reply = template.format(username=username, emoji=emoji)
                    if safe_send(config.GROUP_ID, reply):
                        stats["total_welcomes"] += 1
                    continue
                if text.strip().lower() == "/daily":
                    today_msgs = [m for m in messages if m.timestamp.timestamp() >= today_start]
                    active = len(set(str(m.user_id) for m in today_msgs))
                    reply = (
                        f"📊 *DAILY REPORT*\n"
                        f"👋 Welcomes: {stats['total_welcomes']}\n"
                        f"💬 Messages: {len(today_msgs)}\n"
                        f"✅ Active Users: {active}\n"
                        f"➕ Added: {stats['members_added']}\n"
                        f"➖ Removed: {stats['members_removed']}\n"
                        f"👥 Total Members: {len(current_members)}"
                    )
                    safe_send(config.GROUP_ID, reply)
                    continue
                if text.strip().lower() == "/status":
                    reply = (
                        f"📊 *GC STATUS*\n"
                        f"👥 Members: {len(current_members)}\n"
                        f"✅ Active Today: {len(stats['active_users_today'])}\n"
                        f"💬 Messages Today: {stats['total_messages_today']}\n"
                        f"👋 Welcomes: {stats['total_welcomes']}\n"
                        f"📨 Admin DMs: {stats['total_admin_dms']}"
                    )
                    safe_send(config.GROUP_ID, reply)
                    continue
                if text.strip().lower() == "/admin":
                    safe_send(config.GROUP_ID, config.ADMIN_REPLY)
                    continue
            try:
                thread_info = cl.direct_thread(config.GROUP_ID)
                new_set = set(str(u.pk) for u in thread_info.users)
                if current_members:
                    added = new_set - current_members
                    removed = current_members - new_set
                    if added: stats["members_added"] += len(added)
                    if removed: stats["members_removed"] += len(removed)
                current_members = new_set
            except:
                pass
        except Exception as e:
            error_log = f"Loop Error: {str(e)[:100]}"
            print(f"[Bot Loop Error] {e}", flush=True)
            if "login_required" in str(e) or "467" in str(e):
                bot_running = False
                bot_status = "error"
                return
            time.sleep(10)
        time.sleep(config.POLL_INTERVAL)

def admin_dm_loop():
    seen_dm_ids = set()
    while bot_running:
        try:
            inbox = cl.direct_threads(amount=10)
            for thread in inbox:
                if thread.is_group:
                    continue
                for msg in thread.messages[:5]:
                    if msg.id in seen_dm_ids:
                        continue
                    seen_dm_ids.add(msg.id)
                    if str(msg.user_id) == str(cl.user_id):
                        continue
                    try:
                        uname = cl.username_from_user_id(str(msg.user_id))
                    except:
                        uname = ""
                    if uname.lower() in [a.lower() for a in config.ADMINS]:
                        text = msg.text or ""
                        if text.strip().lower().startswith("/send_gc "):
                            content = text.strip()[9:].strip()
                            if content:
                                safe_send(config.GROUP_ID, content)
                                stats["total_admin_dms"] += 1
        except Exception as e:
            print(f"[AdminDM Error] {e}", flush=True)
        time.sleep(15)

def scheduled_messages():
    if not bot_running: return
    now = datetime.now()
    t = now.strftime("%H:%M")
    if t in config.SCHEDULED:
        template = config.SCHEDULED[t]
        if "{heart}" in template:
            text = template.format(heart=get_random_emojis(config.HEARTS))
        else:
            text = template.format(emoji=get_random_emojis(config.EMOJIS))
        safe_send(config.GROUP_ID, text)

def try_login():
    global cl

    # 1) Netscape cookies (from ENV / config) — priority
    try:
        if config.NETSCAPE_COOKIES:
            print("[Login] Trying Netscape cookies...", flush=True)
            c = Client()
            if config.PROXY_URL:
                c.set_proxy(config.PROXY_URL)
            cookies = parse_netscape(config.NETSCAPE_COOKIES)
            c.set_settings({
                "cookies": cookies,
                "user_id": cookies.get("ds_user_id", config.DS_USER_ID),
                "username": config.BOT_USERNAME
            }, override_app_version=True)
            msgs = c.direct_messages(config.GROUP_ID, amount=1)
            cl = c
            print("[Success] Netscape cookies login", flush=True)
            return msgs
    except Exception as e1:
        print(f"[Netscape login fail] {e1}", flush=True)

    # 2) login_by_sessionid
    try:
        print("[Login] Trying sessionid...", flush=True)
        c = Client()
        if config.PROXY_URL:
            c.set_proxy(config.PROXY_URL)
        c.set_settings({}, override_app_version=True)
        c.login_by_sessionid(config.SESSION_ID)
        msgs = c.direct_messages(config.GROUP_ID, amount=1)
        cl = c
        print("[Success] Sessionid login", flush=True)
        return msgs
    except Exception as e2:
        print(f"[Session login fail] {e2}", flush=True)

    # 3) Password login with override_app_version
    try:
        print("[Login] Trying password login...", flush=True)
        c = Client()
        if config.PROXY_URL:
            c.set_proxy(config.PROXY_URL)
        c.set_settings({}, override_app_version=True)
        c.login(config.BOT_USERNAME, config.BOT_PASSWORD)
        msgs = c.direct_messages(config.GROUP_ID, amount=1)
        cl = c
        print("[Success] Password login", flush=True)
        return msgs
    except Exception as e3:
        print(f"[Password login fail] {e3}", flush=True)

    # 4) Cookie injection
    try:
        print("[Login] Trying cookie injection...", flush=True)
        c = Client()
        if config.PROXY_URL:
            c.set_proxy(config.PROXY_URL)
        c.set_settings({
            "cookies": {
                "sessionid": config.SESSION_ID,
                "csrftoken": config.CSRF_TOKEN,
                "ds_user_id": config.DS_USER_ID,
                "ig_did": config.IG_DID
            },
            "user_id": config.DS_USER_ID,
            "username": config.BOT_USERNAME
        }, override_app_version=True)
        msgs = c.direct_messages(config.GROUP_ID, amount=1)
        cl = c
        print("[Success] Cookie injection login", flush=True)
        return msgs
    except Exception as e4:
        print(f"[Cookie injection fail] {e4}", flush=True)

    raise Exception(f"All login methods failed: {e1} | {e2} | {e3} | {e4}")

def start_bot():
    global bot_running, cl, error_log, current_members, bot_status, scheduler, last_seen_msg_id
    if bot_status in ("starting", "running"):
        return
    bot_status = "starting"
    error_log = ""
    try:
        msgs = try_login()
        if msgs:
            last_seen_msg_id = msgs[0].id
        error_log = "Logged in successfully"
        try:
            thread_info = cl.direct_thread(config.GROUP_ID)
            current_members = set(str(u.pk) for u in thread_info.users)
        except:
            pass
        bot_running = True
        bot_status = "running"
        threading.Thread(target=bot_loop, daemon=True).start()
        threading.Thread(target=admin_dm_loop, daemon=True).start()
        scheduler = BackgroundScheduler(timezone="Asia/Kolkata")
        scheduler.add_job(scheduled_messages, 'cron', minute='*')
        scheduler.start()
        safe_send(config.GROUP_ID, "Bot is Active now 🟢")
    except Exception as e:
        bot_running = False
        bot_status = "error"
        error_log = f"Login Failed: {str(e)[:150]}"
        print(f"[Startup Error] {error_log}", flush=True)
        traceback.print_exc()

def stop_bot():
    global bot_running, bot_status, scheduler
    bot_running = False
    bot_status = "stopped"
    if scheduler:
        try: scheduler.shutdown(wait=False)
        except: pass
        scheduler = None
    print("[Stop] Bot stopped", flush=True)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/start', methods=['POST'])
def api_start():
    if bot_status in ("starting", "running"):
        return jsonify({"ok": True, "msg": "Already running or starting"})
    threading.Thread(target=start_bot, daemon=True).start()
    return jsonify({"ok": True, "msg": "Starting..."})

@app.route('/api/stop', methods=['POST'])
def api_stop():
    stop_bot()
    return jsonify({"ok": True, "msg": "Stopped"})

@app.route('/api/stats')
def api_stats():
    return jsonify({
        "status": bot_status,
        "error": error_log,
        "total_welcomes": stats["total_welcomes"],
        "total_admin_dms": stats["total_admin_dms"],
        "total_messages_today": stats["total_messages_today"],
        "members_added": stats["members_added"],
        "members_removed": stats["members_removed"],
        "active_users_today": len(stats["active_users_today"]),
        "total_members": len(current_members),
        "last_activity": stats["last_activity"],
    })

threading.Thread(target=start_bot, daemon=True).start()

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=int(os.environ.get('PORT', 3000)))