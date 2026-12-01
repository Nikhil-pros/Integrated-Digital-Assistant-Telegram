# Integrated Digital Assistant for Telegram

A modular Python Telegram bot inspired by the supplied abstract. It brings everyday utilities, learning, entertainment and lightweight automation into one chat interface.

## Features and commands

| Feature | Command | How it works |
|---|---|---|
| Latest world news | `/news` | BBC public RSS feed |
| Jokes and trivia | `/joke`, `/trivia` | Built-in content collections |
| Movie and book recommendations | `/movie`, `/book` | Curated starter datasets |
| Restaurant discovery | `/restaurant` | OpenStreetMap Nominatim + Overpass |
| Workout plans | `/workout beginner` | Beginner/intermediate/advanced plans |
| Alarms/reminders | `/alarm 5m Drink water` | Telegram JobQueue |
| Translation | `/translate` | deep-translator |
| Maths solver | `/math` | SymPy |
| General knowledge | `/ask` | Local rule-based Q&A knowledge base |

**Scope note:** The screenshot provides a project abstract, not original source code or API credentials. This is a fresh implementation of the described functions. The general-knowledge feature is a starter rule-based knowledge base, not an AI/LLM chatbot. Movie and book suggestions use local sample data. News, translation and restaurant discovery need internet access and depend on third-party public services.

## Requirements
- Windows 10/11, macOS or Linux
- Python 3.10 or 3.11 recommended
- Internet connection
- Telegram account

## Windows installation and running

1. Install Python from https://www.python.org/downloads/ and tick **Add Python to PATH**.
2. Extract this ZIP.
3. Open the extracted project folder in File Explorer.
4. Click the address bar, type `cmd`, press Enter.
5. Create a virtual environment:
   ```bat
   py -m venv .venv
   ```
6. Activate it:
   ```bat
   .venv\Scripts\activate
   ```
7. Install dependencies:
   ```bat
   python -m pip install --upgrade pip
   pip install -r requirements.txt
   ```
8. In Telegram, open **@BotFather**, send `/newbot`, follow its prompts, and copy the bot token. Keep it private.
9. Copy `.env.example` to a new file named `.env`.
10. Open `.env` in Notepad and replace `YOUR_TELEGRAM_BOT_TOKEN` with your token.
11. Start the bot:
   ```bat
   python run.py
   ```
12. Open your bot in Telegram, press Start, then send `/help`.

## Examples

```text
/start
/help
/news
/joke
/trivia
/movie
/book
/workout intermediate
/alarm 10m Take a water break
/restaurant
/translate
/math
/ask
```

For translation, send `language-code | text`, for example `te | Good morning`.
For maths, send `sqrt(144) + 5**2`.
For restaurants, send a city or neighbourhood when prompted.

## Project structure

```text
telegram_digital_assistant/
├── bot/
│   ├── __init__.py
│   ├── config.py
│   ├── handlers.py
│   ├── main.py
│   └── services.py
├── tests/
│   └── test_services.py
├── .env.example
├── .gitignore
├── README.md
├── requirements.txt
└── run.py
```

## Tests

```bat
pip install pytest
pytest -q
```

## Troubleshooting
- **Invalid token:** check `.env`; remove extra spaces and confirm the token with @BotFather.
- **No module named telegram:** activate `.venv` and run `pip install -r requirements.txt`.
- **News/translation/restaurant search fails:** check internet access and retry; public services can be rate-limited or unavailable.
- **Alarm not received:** keep the bot process running. Scheduled jobs are in memory and are lost when the bot stops or restarts.
- **Bot not responding:** leave the Command Prompt window open while `python run.py` is running.

## Security and deployment
- Never commit `.env` or your Telegram token to GitHub.
- The bot uses polling and can run on your PC; the PC and Python process must stay on for reminders.
- Before public deployment, add persistent reminder storage, timezone support, rate limiting, monitoring and a privacy notice.
- Respect OpenStreetMap Nominatim/Overpass usage policies; avoid rapid repeated searches.

## Resume-ready project description

**Integrated Digital Assistant for Telegram | Python, Telegram Bot API, REST APIs, SymPy**

Developed a multifunctional Telegram chatbot that combines news retrieval, translation, mathematical computation, restaurant discovery, entertainment recommendations, workout planning and scheduled reminders in a unified conversational interface. Integrated public web services and Python libraries, implemented command-based handlers and interactive menus, and organized the application into reusable modules.

## Future enhancements
- Store users and reminders in SQLite.
- Add recurring alarms and timezone support.
- Expand movie/book datasets or connect official catalog APIs.
- Expand the knowledge base or add an optional LLM provider.
- Add admin tools, analytics and deployment automation.
