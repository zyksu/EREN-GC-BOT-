# Instagram GC Welcome Bot 🤖

A fully automated Instagram Group Chat bot built with Python, Flask, and `instagrapi`. It automatically welcomes members, sends scheduled messages, and responds to admin commands.

## ✨ Features

- **24-Hour Welcome Cooldown**: Welcomes users when they send a message. A specific user will only be welcomed once every 24 hours to prevent spam.
- **Auto-Scheduled Messages**:
  - `7:00 AM`: Good Morning message with random emojis.
  - `11:11 AM`: 11:11 message with heart emojis.
  - `11:11 PM`: 11:11 message with heart emojis.
  - `11:59 PM`: Good Night message with random emojis.
- **Admin Commands (In GC)**:
  - `/status`: Shows total members, active users today, and total messages today.
  - `/admin`: Shows the current GC Admins.
- **Auto-Start**: The bot automatically starts as soon as it is deployed on Render. No dashboard or manual login required.
- **Proxy Support**: Hardcoded proxy configuration to keep the bot safe from Instagram IP bans.
- **Status Page**: A simple web page to check if the bot is online and running.

## 🛠️ Tech Stack

- **Python 3.10+**
- **Flask** (For the status web server)
- **instagrapi** (Instagram Private API wrapper)
- **APScheduler** (For scheduled messages)
- **Render** (Deployment platform)

## 🚀 Deployment on Render

1. Fork or clone this repository to your GitHub account.
2. Create a new **Web Service** on [Render](https://render.com/).
3. Connect your GitHub repository.
4. Set the following:
   - **Build Command:** `pip install -r requirements.txt`
   - **Start Command:** `python app.py`
5. Click **Deploy**.

The bot will automatically log in using the provided Netscape Cookies and start working.

## ⚠️ Important Notes

- **Credentials:** The Bot Username, Group ID, Proxy, and Netscape Cookies are currently hardcoded in `app.py`. Make sure to update them if you change accounts.
- **Proxy:** Instagram aggressively blocks datacenter IPs (like Render's). A proxy is mandatory for the bot to stay online without getting banned.
- **Session:** If the bot shows offline, the Netscape Cookies might have expired. Generate new cookies and update them in `app.py`.

## 📄 License

This project is for educational purposes. Use it at your own risk. The developer is not responsible for any account bans.