# OSINT Telegram Bot (Fixed)

A Telegram bot that looks up phone numbers using the OSINT API.

## Features
- `/start` command: Greeting + instructions
- `/lookup <number>`: Lookup phone number
- Auto-detect plain number messages
- Calls API: https://osint.stormx.pw/index.cpp?key=dark&number=XXXXXXXX

## Setup
1. Clone the repo
2. Install requirements:
   ```bash
   pip install -r requirements.txt
   ```
3. Set your Telegram bot token as environment variable:
   ```bash
   export BOT_TOKEN=123456:ABC-DEF...
   ```
4. Run the bot:
   ```bash
   python api_bot.py
   ```
