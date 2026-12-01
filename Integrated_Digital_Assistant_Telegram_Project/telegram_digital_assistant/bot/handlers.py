import logging
from datetime import datetime, timedelta
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (Application, CommandHandler, MessageHandler, CallbackQueryHandler,
    ContextTypes, ConversationHandler, filters)
from . import services

WAIT_RESTAURANT, WAIT_TRANSLATE, WAIT_MATH, WAIT_GK, WAIT_MOVIE = range(5)
WELCOME = ("👋 Welcome to Integrated Digital Assistant!\n\n"
    "Useful tools, learning and entertainment in one Telegram chat. Type /help to explore.")

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [
        [InlineKeyboardButton("📰 News", callback_data="news"), InlineKeyboardButton("😂 Joke", callback_data="joke")],
        [InlineKeyboardButton("🎬 Movie", callback_data="movie"), InlineKeyboardButton("📚 Book", callback_data="book")],
        [InlineKeyboardButton("💪 Workout", callback_data="workout"), InlineKeyboardButton("🧠 Trivia", callback_data="trivia")]
    ]
    await update.message.reply_text(WELCOME, reply_markup=InlineKeyboardMarkup(keyboard))
       
async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "🤖 INTEGRATED DIGITAL ASSISTANT\n\n"
        "📰 NEWS\n"
        "/news - Latest world headlines\n"
        "/news_on 60 - Automatic news every 60 minutes\n"
        "/news_off - Stop automatic news updates\n\n"
        "🎬 MOVIES AND ENTERTAINMENT\n"
        "/movie - Search movie information using OMDb\n"
        "/joke - Get a random joke\n"
        "/trivia - Get an interesting fact\n"
        "/book - Get a book suggestion\n\n"
        "💪 HEALTH AND FITNESS\n"
        "/workout - Beginner workout plan\n"
        "/workout intermediate - Intermediate plan\n"
        "/workout advanced - Advanced plan\n\n"
        "🧠 OTHER TOOLS\n"
        "/restaurant - Find restaurants\n"
        "/translate - Translate text\n"
        "/math - Solve mathematical expressions\n"
        "/ask - Ask general knowledge questions\n"
        "/alarm 5m Drink water - Set a reminder\n\n"
        "/cancel - Cancel an active conversation"
    )
async def news(update, context, from_callback=False):
    msg = update.callback_query.message if from_callback else update.message
    try: await msg.reply_text("📰 Latest world headlines\n\n" + "\n\n".join(services.get_news()))
    except Exception: await msg.reply_text("News is temporarily unavailable. Please try again later.")

async def automatic_news(context: ContextTypes.DEFAULT_TYPE):
    chat_id = context.job.chat_id

    try:
        headlines = services.get_news()
        message = "📰 Automatic News Update\n\n" + "\n\n".join(headlines)

        await context.bot.send_message(
            chat_id=chat_id,
            text=message
        )

    except Exception:
        logging.getLogger(__name__).exception("Automatic news update failed")


async def news_on(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        await update.message.reply_text(
            "Usage: /news_on 60\nExample: /news_on 30"
        )
        return

    try:
        minutes = int(context.args[0])

        if minutes < 1 or minutes > 1440:
            raise ValueError

    except ValueError:
        await update.message.reply_text(
            "Please enter a number between 1 and 1440 minutes."
        )
        return

    chat_id = update.effective_chat.id
    job_name = f"automatic_news_{chat_id}"

    # Remove an existing news schedule for this chat.
    existing_jobs = context.job_queue.get_jobs_by_name(job_name)

    for job in existing_jobs:
        job.schedule_removal()

    # Start the new news schedule.
    context.job_queue.run_repeating(
        automatic_news,
        interval=minutes * 60,
        first=0,
        chat_id=chat_id,
        name=job_name
    )

    await update.message.reply_text(
        f"✅ Automatic news updates enabled!\n"
        f"You will receive news every {minutes} minutes.\n\n"
        "Use /news_off to stop updates."
    )


async def news_off(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    job_name = f"automatic_news_{chat_id}"

    existing_jobs = context.job_queue.get_jobs_by_name(job_name)

    if not existing_jobs:
        await update.message.reply_text(
            "ℹ️ Automatic news updates are not currently enabled."
        )
        return

    for job in existing_jobs:
        job.schedule_removal()

    await update.message.reply_text(
        "🛑 Automatic news updates have been stopped."
    )


async def joke(update, context, from_callback=False):
    msg = update.callback_query.message if from_callback else update.message
    await msg.reply_text("😂 " + services.get_joke())

async def trivia(update, context, from_callback=False):
    msg = update.callback_query.message if from_callback else update.message
    await msg.reply_text("🧠 Did you know?\n" + services.get_trivia())

async def movie(update, context, from_callback=False):
    msg = update.callback_query.message if from_callback else update.message
    await msg.reply_text(services.get_movie())

async def movie_start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.effective_message.reply_text(
        "🎬 Which movie would you like information about?\n\n"
        "Enter a movie name, for example: Salaar\n\n"
        "Type /cancel whenever you want to stop."
    )
    return WAIT_MOVIE


async def movie_receive(update: Update, context: ContextTypes.DEFAULT_TYPE):
    title = update.message.text.strip()

    await update.message.reply_text(
        f"🔎 Searching for {title}..."
    )

    result = services.get_movie_details(title)

    if "error" in result:
        await update.message.reply_text(
            f"❌ {result['error']}\n\n"
            "Please try another movie title."
        )
        return WAIT_MOVIE

    poster = result["poster"]

    if poster != "N/A":
        try:
            await update.message.reply_photo(photo=poster)
        except Exception:
            await update.message.reply_text(
                "⚠️ Movie poster could not be displayed."
            )

    details = (
        f"🎬 {result['title']}\n\n"
        f"📅 Year: {result['year']}\n"
        f"🗓️ Release date: {result['released']}\n"
        f"🎥 Director: {result['director']}\n"
        f"👥 Actors: {result['actors']}\n"
        f"🎭 Genre: {result['genre']}\n\n"
        f"📖 Plot:\n{result['plot']}\n\n"
        f"⭐ IMDb Rating: {result['rating']}/10\n"
        f"🗳️ IMDb Votes: {result['votes']}\n\n"
        f"💡 Recommendation: {result['recommendation']}"
    )

    await update.message.reply_text(details)

    await update.message.reply_text(
        "Would you like information about another movie?\n\n"
        "Enter another movie name, or type /cancel to stop."
    )

    return WAIT_MOVIE


async def book(update, context, from_callback=False):
    msg = update.callback_query.message if from_callback else update.message
    await msg.reply_text(services.get_book())

async def workout(update, context, from_callback=False):
    msg = update.callback_query.message if from_callback else update.message
    level = context.args[0] if context.args else "beginner"
    await msg.reply_text(services.make_workout(level))

async def menu_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    funcs = {"news": news, "joke": joke, "trivia": trivia, "movie": movie, "book": book, "workout": workout}
    await funcs[q.data](update, context, from_callback=True)

async def restaurant_start(update, context):
    await update.message.reply_text("📍 Send a city, area or neighbourhood name.")
    return WAIT_RESTAURANT

async def restaurant_receive(update, context):
    await update.message.reply_text("Searching OpenStreetMap…")
    try: result = services.get_restaurants(update.message.text.strip())
    except Exception: result = ["Restaurant search is temporarily unavailable. Please try again."]
    await update.message.reply_text("🍽️ Nearby mapped places\n\n" + "\n".join(result))
    return ConversationHandler.END

async def translate_start(update, context):
    await update.message.reply_text("Send: language-code | text\nExample: te | Good morning")
    return WAIT_TRANSLATE

async def translate_receive(update, context):
    value = update.message.text
    if "|" not in value:
        await update.message.reply_text("Use: language-code | text")
        return WAIT_TRANSLATE
    target, text = [x.strip() for x in value.split("|", 1)]
    try: result = services.translate_text(text, target)
    except Exception: result = "Translation failed. Check the language code and try again."
    await update.message.reply_text("🌐 Translation:\n" + result)
    return ConversationHandler.END

async def math_start(update, context):
    await update.message.reply_text("Send an expression, e.g. 25*(4+2) or sqrt(144).")
    return WAIT_MATH

async def math_receive(update, context):
    await update.message.reply_text("🧮 Result: " + services.solve_math(update.message.text))
    return ConversationHandler.END

async def gk_start(update, context):
    await update.message.reply_text("Ask a general-knowledge question.")
    return WAIT_GK

async def gk_receive(update, context):
    await update.message.reply_text("🧠 " + services.answer_gk(update.message.text))
    return ConversationHandler.END

def parse_duration(value):
    units = {"s": 1, "m": 60, "h": 3600, "d": 86400}
    if len(value) < 2 or value[-1].lower() not in units:
        raise ValueError("Use 30s, 5m, 2h or 1d.")
    amount = int(value[:-1])
    seconds = amount * units[value[-1].lower()]
    if amount <= 0 or seconds > 7 * 86400:
        raise ValueError("Duration must be positive and no more than 7 days.")
    return seconds

async def alarm(update, context):
    if not context.args:
        await update.message.reply_text("Usage: /alarm 5m Drink water")
        return
    try: seconds = parse_duration(context.args[0])
    except ValueError as exc:
        await update.message.reply_text(str(exc)); return
    message = " ".join(context.args[1:]) or "Your reminder is due."
    context.job_queue.run_once(alarm_callback, when=seconds,
        chat_id=update.effective_chat.id, data={"message": message})
    due = datetime.now() + timedelta(seconds=seconds)
    await update.message.reply_text(f"⏰ Reminder set for {due.strftime('%H:%M:%S')}.")

async def alarm_callback(context):
    await context.bot.send_message(chat_id=context.job.chat_id,
        text=f"⏰ Reminder: {context.job.data['message']}")

async def cancel(update, context):
    await update.message.reply_text("Cancelled.")
    return ConversationHandler.END

async def unknown(update, context):
    await update.message.reply_text("Unknown command. Type /help.")


def register_handlers(app: Application):
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_command))

    app.add_handler(
        CallbackQueryHandler(
            menu_callback,
            pattern="^(news|joke|trivia|book|workout)$"
        )
    )

    for command, callback in [
        ("news", news),
        ("news_on", news_on),
        ("news_off", news_off),
        ("joke", joke),
        ("trivia", trivia),
        ("book", book),
        ("workout", workout),
        ("alarm", alarm)
    ]:
        app.add_handler(CommandHandler(command, callback))

    conversations = [
        ("restaurant", restaurant_start, WAIT_RESTAURANT, restaurant_receive),
        ("translate", translate_start, WAIT_TRANSLATE, translate_receive),
        ("math", math_start, WAIT_MATH, math_receive),
        ("ask", gk_start, WAIT_GK, gk_receive),
        ("movie", movie_start, WAIT_MOVIE, movie_receive),
]

    for name, start_func, state, receive_func in conversations:
        conversation = ConversationHandler(
            entry_points=[CommandHandler(name, start_func)],
            states={
                state: [
                    MessageHandler(filters.TEXT & ~filters.COMMAND, receive_func)
                ]
            },
            fallbacks=[CommandHandler("cancel", cancel)]
        )
        app.add_handler(conversation)

    app.add_handler(MessageHandler(filters.COMMAND, unknown))

    app.add_handler(CommandHandler(command, callback))
    conversations = [
        ("restaurant", restaurant_start, WAIT_RESTAURANT, restaurant_receive),
        ("translate", translate_start, WAIT_TRANSLATE, translate_receive),
        ("math", math_start, WAIT_MATH, math_receive),
        ("ask", gk_start, WAIT_GK, gk_receive)
        
    ]
    app.add_handler(ConversationHandler(
    entry_points=[
        CommandHandler("movie", movie_start),
        CallbackQueryHandler(movie_start, pattern="^movie$")
    ],
    states={
        WAIT_MOVIE: [
            MessageHandler(filters.TEXT & ~filters.COMMAND, movie_receive)
        ]
    },
    fallbacks=[CommandHandler("cancel", cancel)]
))
    for command, entry, state, receiver in conversations:
        app.add_handler(ConversationHandler(entry_points=[CommandHandler(command, entry)],
            states={state: [MessageHandler(filters.TEXT & ~filters.COMMAND, receiver)]},
            fallbacks=[CommandHandler("cancel", cancel)]))
    app.add_handler(MessageHandler(filters.COMMAND, unknown))
