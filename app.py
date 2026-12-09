import os
import time
import random
import threading
from datetime import datetime
from flask import Flask
from instagrapi import Client
from apscheduler.schedulers.background import BackgroundScheduler

app = Flask(__name__)

# ── CONFIGURATION (Auto-Start) ────────────────────────────────
BOT_USERNAME = "suspicious._bot"
GROUP_ID = "2961421587561271"
ADMIN_USERNAME = "y0a1p"
PROXY_URL = "http://jgtngnmv:tk9i1hgf0xfd@45.38.107.97:6014"
NETSCAPE_COOKIES = """.instagram.com	TRUE	/	TRUE	1831385497	datr	mGEZazE4zHJpKe5tb2Jh5euK
.instagram.com	TRUE	/	TRUE	1804602016	ds_user_id	66596838529
.instagram.com	TRUE	/	TRUE	1831386001	csrftoken	hAh5nGjIk7wpDDhcYWSGOLgQVl9OCM7H
.instagram.com	TRUE	/	TRUE	1828361497	ig_did	F46B3A90-307B-46E0-8724-B70CBFFF66AC
.instagram.com	TRUE	/	TRUE	1797430799	wd	360x697
.instagram.com	TRUE	/	TRUE	1831385501	mid	axlhmAABAAEJz7rg_CAI5FsOLoJb
.instagram.com	TRUE	/	TRUE	1828361660	sessionid	66596838529%3AnS5CaNZ5cD67xe%3A27%3AAYl_dtSykoXKY1TGbSnsozbGshM0Xchnehga3FWn9w
.instagram.com	TRUE	/	TRUE	1797430301	dpr	2
.instagram.com	TRUE	/	TRUE	1796912424	rur	HIL%2C66596838529%2C1798035615%3A01ff6b4152374d1923ce83462198defee282b1bd05f3a7c75c816df718aa582f68faa5b2
"""
# ──────────────────────────────────────────────────────────────

bot_running = False
cl = Client()
last_seen_msg_id = None
welcome_cooldowns = {}

EMOJIS = ['🔥', '🤗', '🥰', '💋', '❤️‍🔥', '💞', '💖', '💝', '❤️']
HEARTS = ['❤️', '💖', '💝', '💘', '💕']

def get_random_emojis(arr):
    return random.choice(arr) + random.choice(arr)

def parse_netscape_cookies(cookie_text):
    cookies = {}
    for line in cookie_text.split('\n'):
        line = line.strip()
        if not line or line.startswith('#'):
            continue
        parts = line.split('\t')
        if len(parts) >= 7:
            cookies[parts[5]] = parts[6]
    return cookies

def bot_loop():
    global last_seen_msg_id, bot_running, welcome_cooldowns
    while bot_running:
        try:
            messages = cl.direct_messages(GROUP_ID, amount=20)
            if not messages:
                time.sleep(5)
                continue
            
            messages.reverse()
            for msg in messages:
                if msg.id == last_seen_msg_id:
                    continue
                last_seen_msg_id = msg.id
                
                if msg.user_id == cl.user_id:
                    continue
                
                user_id = str(msg.user_id)
                text = msg.text or ""
                
                try:
                    username = cl.username_from_user_id(user_id)
                except:
                    username = user_id
                    
                # 24-Hour Welcome
                now = time.time()
                last_welcome = welcome_cooldowns.get(user_id, 0)
                if now - last_welcome > 86400:
                    welcome_cooldowns[user_id] = now
                    emoji_str = get_random_emojis(EMOJIS)
                    reply_text = f"WELCOME BACK TO OUR GC @{username} KESE HO AAP {emoji_str}"
                    cl.direct_send(reply_text, thread_ids=[GROUP_ID], reply_to_message_id=msg.id)
                    continue
                    
                # /status Command
                if text.strip().lower() == "/status":
                    today_start = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0).timestamp()
                    today_msgs = [m for m in messages if m.timestamp.timestamp() >= today_start]
                    active_users = len(set(str(m.user_id) for m in today_msgs))
                    total_msgs = len(today_msgs)
                    
                    try:
                        thread_info = cl.direct_thread(GROUP_ID)
                        total_members = len(thread_info.users)
                    except:
                        total_members = "Unknown"
                        
                    status_text = f"📊 *GC STATUS*\n\n👥 Total Members: {total_members}\n✅ Active Today: {active_users}\n💬 Messages Today: {total_msgs}"
                    cl.direct_send(status_text, thread_ids=[GROUP_ID], reply_to_message_id=msg.id)
                    continue
                    
                # /admin Command
                if text.strip().lower() == "/admin":
                    cl.direct_send("GC ADMIN: EREN OR CHIRAG", thread_ids=[GROUP_ID], reply_to_message_id=msg.id)
                    continue

        except Exception as e:
            print(f"[Bot Loop Error] {e}")
        time.sleep(5)

def scheduled_messages():
    if not bot_running: return
    now = datetime.now()
    time_str = now.strftime("%H:%M")
    
    try:
        if time_str == "07:00":
            cl.direct_send(f"GOOD MORNING @everyone UTH JAO AB SUBAH HO GYI {get_random_emojis(EMOJIS)}", thread_ids=[GROUP_ID])
        elif time_str == "11:11":
            cl.direct_send(f"11:11 {get_random_emojis(HEARTS)}", thread_ids=[GROUP_ID])
        elif time_str == "23:11":
            cl.direct_send(f"11:11 {get_random_emojis(HEARTS)}", thread_ids=[GROUP_ID])
        elif time_str == "23:59":
            cl.direct_send(f"GOOD NIGHT @everyone SOO JAO SAB KAL MILTE HAI {get_random_emojis(EMOJIS)}", thread_ids=[GROUP_ID])
    except Exception as e:
        print(f"[Scheduler Error] {e}")

def start_bot():
    global bot_running, cl
    try:
        cl = Client()
        cl.set_proxy(PROXY_URL)
        
        cookies = parse_netscape_cookies(NETSCAPE_COOKIES)
        cl.set_cookies(cookies)
        
        user_info = cl.user_info(cl.user_id)
        print(f"[IG] Logged in as {user_info.username}")
        
        bot_running = True
        threading.Thread(target=bot_loop, daemon=True).start()
        
        scheduler = BackgroundScheduler(timezone="Asia/Kolkata")
        scheduler.add_job(scheduled_messages, 'cron', minute='*')
        scheduler.start()
        print("[Scheduler] Started")
        
    except Exception as e:
        print(f"[Startup Error] {e}")

@app.route('/')
def index():
    status = "✅ Bot is Running" if bot_running else "❌ Bot is Offline (Check Logs)"
    return f"<h1>IG GC Bot</h1><p>{status}</p>"

start_bot()

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=int(os.environ.get('PORT', 3000)))