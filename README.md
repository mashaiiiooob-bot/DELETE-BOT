# tg-wipe-bot

Telegram bot that inventories and manages dialogs on a user account via Telethon.

## Setup
1. `pip install -r requirements.txt`
2. `cp config.py.example config.py` and fill values:
   - `API_ID` / `API_HASH` from my.telegram.org
   - `PHONE`, `PASSWORD` (2FA)
   - `BOT_TOKEN` from @BotFather
   - `ADMIN_IDS` — your numeric Telegram user ID
3. `python bot.py`

## Commands
- `/inventory` — list all dialogs
- `/wipe` → `/confirm` — request account dialog cleanup
- `/status` — current user client
- `/cancel` — currently a placeholder; it does not stop an operation

## Important
- Review the inventory carefully before confirming any destructive action.
- Do not commit `config.py`, `*.session`, or `.env`.
- The optimized worker uses bounded concurrency and retries Telegram FloodWait responses.
- Actual deletion and blocking actions are irreversible or may be difficult to undo.
