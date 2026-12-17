import os

BOT_USERNAME = os.environ.get("BOT_USERNAME", "testing_bot_eren")
GROUP_ID = os.environ.get("GROUP_ID", "2961421587561271")

_admin_env = os.environ.get("ADMINS", "eren_hi_hu_mein")
ADMINS = [a.strip() for a in _admin_env.split(",") if a.strip()]

PROXY_LIST = [
    "http://jgtngnmv:tk9i1hgf0xfd@45.38.107.97:6014",
    "http://jgtngnmv:tk9i1hgf0xfd@198.23.243.226:6361",
    "http://jgtngnmv:tk9i1hgf0xfd@38.154.185.97:6370",
    "http://jgtngnmv:tk9i1hgf0xfd@198.46.161.42:5092",
    "http://jgtngnmv:tk9i1hgf0xfd@64.137.10.153:5803",
    "http://jgtngnmv:tk9i1hgf0xfd@104.164.49.38:7693",
    "http://jgtngnmv:tk9i1hgf0xfd@23.26.71.145:5628",
    "http://jgtngnmv:tk9i1hgf0xfd@104.239.107.47:5699",
    "http://jgtngnmv:tk9i1hgf0xfd@23.229.19.94:8689",
    "http://jgtngnmv:tk9i1hgf0xfd@2.57.20.2:6983"
]

NETSCAPE_COOKIES = os.environ.get("NETSCAPE_COOKIES", """# Netscape HTTP Cookie File
#httpOnly_.instagram.com	TRUE	/	TRUE	1832003252	datr	tM4ia7VapbnV8Jn98hyQl_6b
.instagram.com	TRUE	/	TRUE	1805285491	ds_user_id	9329027663
.instagram.com	TRUE	/	TRUE	1832069486	csrftoken	_p3Gy7-9Ko7APwORha9T0r
#HttpOnly_.instagram.com	TRUE	/	TRUE	1828979252	ig_did	BA2425AE-D20F-45FE-80CB-7FE9C0528CFE
.instagram.com	TRUE	/	TRUE	1798114284	wd	360x697
.instagram.com	TRUE	/	TRUE	1832003255	mid	ayLOtAABAAHr_j-NYcPWelRZNlkw
#HttpOnly_.instagram.com	TRUE	/	TRUE	1828979270	sessionid	9329027663%3A17WvZ2mGzTrox7%3A0%3AAYntRV6j4c-ajVaRGWpbx9y9GOXx2a7iT_iBfwezzQ
.instagram.com	TRUE	/	TRUE	1798048070	dpr	2
#HttpOnly_.instagram.com	TRUE	/	TRUE	1797595893	rur	MAZ%2C9329027663%2C1798719091%3A01ff5aa20a8344794fad29bc3b0950d860e99091b11b292f7407705beedc01df1bba0c8f""")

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