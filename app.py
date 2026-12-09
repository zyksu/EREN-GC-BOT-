import os
import time
import random
import threading
from datetime import datetime
from flask import Flask, render_template
from instagrapi import Client
from apscheduler.schedulers.background import BackgroundScheduler

app = Flask(__name__)

# ── CONFIGURATION ──
GROUP_ID = "2961421587561271"

SESSION_ID = "66596838529%3Ah2oi7C9fKuprMa%3A28%3AAYkSv9MaQTX3iVbvMHsAlsiihovqvWqynAeSWi4DKA"
CSRF_TOKEN = "NMccrGcKpXt5ax0jyklxLzLbC3o4VggI"
DS_USER_ID = "66596838529"
IG_DID = "F46B3A90-307B-46E0-8724-B70CBFFF66AC"
MID = "axlhmAABAAEJz7rg_CAI5FsOLoJb"
# ───────────────────

bot_running = False
cl = Client()
last_seen_msg_id = None
welcome_cooldowns = {}
error_log = "Starting..."

EMOJIS = ['🔥', '🤗', '🥰', '💋', '❤️‍🔥', '💞', '💖', '💝', '❤️']
HEARTS = ['❤️', '💖', '💝', '💘', '💕']

def get_random_emojis(arr):
    return random.choice(arr) + random.choice(arr)

def bot_loop():
    global last_seen_msg_id, bot_running, welcome_cooldowns, error_log
    print("[Bot] Loop started", flush=True)
    
    while bot_running:
        try:
            messages = cl.direct_messages(GROUP_ID, amount=10)
            if not messages:
                time.sleep(5)
                continue
            
            messages.reverse()
            for msg in messages:
                if msg.id == last_seen_msg_id:
                    continue
                
                if str(msg.user_id) == str(cl.user_id):
                    last_seen_msg_id = msg.id
                    continue
                
                last_seen_msg_id = msg.id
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
                    cl.direct_send(reply_text, thread_ids=[GROUP_ID])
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
                    cl.direct_send(status_text, thread_ids=[GROUP_ID])
                    continue
                    
                if text.strip().lower() == "/admin":
                    cl.direct_send("GC ADMIN: EREN OR CHIRAG", thread_ids=[GROUP_ID])
                    continue

        except Exception as e:
            error_log = f"Loop Error: {str(e)[:50]}"
            print(f"[Bot Loop Error] {e}", flush=True)
            if "login_required" in str(e) or "400" in str(e):
                bot_running = False
                return
        
        time.sleep(3)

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
        print(f"[Scheduler Error] {e}", flush=True)

def start_bot():
    global bot_running, cl, error_log
    print("[Start] Logging in with full session...", flush=True)
    try:
        cl = Client()
        
        # Fake device details set kar rahe hain taaki 400 error na aaye
        cl.set_device({
            "app_version": "269.0.0.18.75",
            "android_version": 26,
            "android_release": "8.0.0",
            "dpi": "480dpi",
            "resolution": "1080x1920",
            "manufacturer": "OnePlus",
            "device": "devitron",
            "model": "6T Dev",
            "cpu": "qcom",
            "version_code": "314665256",
            "uuid": IG_DID,
            "phone_id": "b8c1f8a8-3e1c-4f8a-bc4e-5b7a2f4c8d2e",
            "advertising_id": "6f0b4c8a-1a2b-3c4d-5e6f-7a8b9c0d1e2f"
        })
        
        # Direct session ID login
        cl.login_by_sessionid(SESSION_ID)
        
        user_info = cl.user_info(cl.user_id)
        print(f"[IG] Logged in as {user_info.username}", flush=True)
        error_log = f"Logged in as {user_info.username}"
        
        try:
            msgs = cl.direct_messages(GROUP_ID, amount=1)
            if msgs:
                last_seen_msg_id = msgs[0].id
        except:
            pass

        bot_running = True
        threading.Thread(target=bot_loop, daemon=True).start()
        
        scheduler = BackgroundScheduler(timezone="Asia/Kolkata")
        scheduler.add_job(scheduled_messages, 'cron', minute='*')
        scheduler.start()
        print("[Start] Scheduler started", flush=True)
        
    except Exception as e:
        error_log = f"Login Failed: {str(e)[:80]}"
        print(f"[Startup Error] {error_log}", flush=True)

@app.route('/')
def index():
    return render_template('index.html', status=bot_running, error=error_log)

start_bot()

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=int(os.environ.get('PORT', 3000)))