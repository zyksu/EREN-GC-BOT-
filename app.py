import os
import time
import random
import threading
from datetime import datetime
from flask import Flask, render_template
from instagrapi import Client
from apscheduler.schedulers.background import BackgroundScheduler
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)

# ── CONFIGURATION ─────────────────────────────────────────────
BOT_USERNAME = os.environ.get("BOT_USERNAME", "suspicious._bot")
GROUP_ID = os.environ.get("GROUP_ID", "2961421587561271")
ADMIN_USERNAME = os.environ.get("ADMIN_USERNAME", "y0a1p")
NETSCAPE_COOKIES = os.environ.get("NETSCAPE_COOKIES", "").strip('"').replace('\\n', '\n')

# ── PROXY LIST ────────────────────────────────────────────────
PROXIES = [
    "http://jgtngnmv:tk9i1hgf0xfd@45.38.107.97:6014",
    "http://jgtngnmv:tk9i1hgf0xfd@198.23.243.226:6361",
    "http://jgtngnmv:tk9i1hgf0xfd@38.154.185.97:6370",
    "http://jgtngnmv:tk9i1hgf0xfd@198.46.161.42:5092",
    "http://jgtngnmv:tk9i1hgf0xfd@64.137.10.153:5803",
    "http://jgtngnmv:tk9i1hgf0xfd@104.164.49.38:7693",
    "http://jgtngnmv:tk9i1hgf0xfd@23.26.71.145:5628",
    "http://jgtngnmv:tk9i1hgf0xfd@104.239.107.47:5699",
    "http://jgtngnmv:tk9i1hgf0xfd@23.27.208.120:5830",
    "http://jgtngnmv:tk9i1hgf0xfd@23.229.19.94:8689",
    "http://wncymmbw:bsolsmf0moxr@45.38.107.97:6014",
    "http://wncymmbw:bsolsmf0moxr@198.23.243.226:6361",
    "http://wncymmbw:bsolsmf0moxr@38.154.185.97:6370",
    "http://wncymmbw:bsolsmf0moxr@198.46.161.42:5092",
    "http://wncymmbw:bsolsmf0moxr@64.137.10.153:5803",
    "http://wncymmbw:bsolsmf0moxr@104.164.49.38:7693",
    "http://wncymmbw:bsolsmf0moxr@23.26.71.145:5628",
    "http://wncymmbw:bsolsmf0moxr@104.239.107.47:5699",
    "http://wncymmbw:bsolsmf0moxr@23.27.208.120:5830",
    "http://wncymmbw:bsolsmf0moxr@23.229.19.94:8689"
]

bot_running = False
cl = Client()
last_seen_msg_id = None
welcome_cooldowns = {}
error_log = "Starting..."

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
                    
                now = time.time()
                last_welcome = welcome_cooldowns.get(user_id, 0)
                if now - last_welcome > 86400:
                    welcome_cooldowns[user_id] = now
                    emoji_str = get_random_emojis(EMOJIS)
                    reply_text = f"WELCOME BACK TO OUR GC @{username} KESE HO AAP {emoji_str}"
                    cl.direct_send(reply_text, thread_ids=[GROUP_ID], reply_to_message_id=msg.id)
                    continue
                    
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
    global bot_running, cl, error_log
    random.shuffle(PROXIES)
    
    if not NETSCAPE_COOKIES:
        error_log = "Cookies are empty! Check Environment Variables."
        return

    for proxy in PROXIES:
        try:
            print(f"[Proxy] Trying {proxy}...")
            cl = Client()
            cl.set_proxy(proxy)
            
            cookies = parse_netscape_cookies(NETSCAPE_COOKIES)
            session_id = cookies.get('sessionid')
            if not session_id:
                raise Exception("sessionid not found in cookies")

            # instagrapi me login_by_sessionid use karte hain
            cl.login_by_sessionid(session_id)
            
            user_info = cl.user_info(cl.user_id)
            print(f"[IG] Logged in as {user_info.username} via proxy {proxy}")
            error_log = f"Logged in as {user_info.username}"
            
            bot_running = True
            threading.Thread(target=bot_loop, daemon=True).start()
            
            scheduler = BackgroundScheduler(timezone="Asia/Kolkata")
            scheduler.add_job(scheduled_messages, 'cron', minute='*')
            scheduler.start()
            break
            
        except Exception as e:
            error_log = f"Proxy failed: {str(e)}"
            print(f"[Startup Error] {error_log}")
            continue

@app.route('/')
def index():
    return render_template('index.html', status=bot_running, error=error_log)

start_bot()

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=int(os.environ.get('PORT', 3000)))