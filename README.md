# Instagram GC Welcome Bot 🤖

A fully automated Instagram Group Chat bot built with Python, Flask, and `instagrapi`.

## Features
- **24-Hour Welcome Cooldown**: Welcomes users when they send a message. Only once every 24 hours.
- **Auto-Scheduled Messages**: 7 AM, 11:11 AM, 11:11 PM, 11:59 PM.
- **Admin Commands**: `/status` and `/admin`.
- **Proxy Rotator**: Automatically rotates through 20 proxies to prevent bans.

## Deployment on Render
1. Push this repo to GitHub.
2. Create a New Web Service on Render.
3. Render will automatically use `render.yaml`.
4. Set Environment Variables: `BOT_USERNAME`, `GROUP_ID`, `ADMIN_USERNAME`, `NETSCAPE_COOKIES`.
5. Click Deploy.