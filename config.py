import os

BOT_USERNAME = os.environ.get("BOT_USERNAME", "testing_bot_eren")
BOT_PASSWORD = os.environ.get("BOT_PASSWORD", "BOTXEREN")
GROUP_ID = os.environ.get("GROUP_ID", "2961421587561271")

SESSION_ID = os.environ.get("SESSION_ID", "9329027663%3A17WvZ2mGzTrox7%3A0%3AAYntRV6j4c-ajVaRGWpbx9y9GOXx2a7iT_iBfwezzQ")
CSRF_TOKEN = os.environ.get("CSRF_TOKEN", "_p3Gy7-9Ko7APwORha9T0r")
DS_USER_ID = os.environ.get("DS_USER_ID", "9329027663")
IG_DID = os.environ.get("IG_DID", "BA2425AE-D20F-45FE-80CB-7FE9C0528CFE")

# Netscape cookies from Render ENV (priority)
NETSCAPE_COOKIES = os.environ.get("NETSCAPE_COOKIES", "")

_admin_env = os.environ.get("ADMINS", "eren_hi_hu_mein")
ADMINS = [a.strip() for a in _admin_env.split(",") if a.strip()]

PROXY_URL = os.environ.get("PROXY_URL", "")

WELCOME_COOLDOWN = int(os.environ.get("WELCOME_COOLDOWN", 86400))

WELCOME_TEMPLATES = [
    "WELCOME BACK TO OUR GC @{username} KESE HO AAP {emoji}",
    "HEYYY @{username} WELCOME BACK! KESE HO {emoji}",
    "AAGYE WAPAS @{username}? KESE HO AAP {emoji}",
    "WELCOME TO THE FAMILY @{username} KESE HO {emoji}",
    "BACK AGAIN @{username}? MISS KIYA TUMHE {emoji}",
    "HELLO @{username} WELCOME BACK TO GC {emoji}",
]

SCHEDULED = {
    "07:00": "GOOD MORNING @everyone UTH JAO AB SUBAH HO GYI {emoji}",
    "11:11": "11:11 {heart}",
    "23:11": "11:11 {heart}",
    "23:59": "GOOD NIGHT @everyone SOO JAO SAB KAL MILTE HAI {emoji}",
}

EMOJIS = ['🔥', '🤗', '🥰', '💋', '❤️‍🔥', '💞', '💖', '💝', '❤️']
HEARTS = ['❤️', '💖', '💝', '💘', '💕']

ADMIN_REPLY = os.environ.get("ADMIN_REPLY", "GC ADMIN: EREN OR CHIRAG")

MIN_DELAY = 2.5
MAX_DELAY = 6.0
POLL_INTERVAL = 5