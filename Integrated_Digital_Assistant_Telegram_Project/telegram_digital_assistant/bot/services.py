import random
import requests
import feedparser
from deep_translator import GoogleTranslator
from sympy import sympify, SympifyError
from .config import REQUEST_TIMEOUT, OMDB_API_KEY

JOKES = [
    "Why did the computer go to the doctor? It had a virus.",
    "Why do programmers prefer dark mode? Because light attracts bugs.",
    "I told my computer I needed a break. It said: 'No problem, I'll go to sleep.'"
]
TRIVIA = [
    "Octopuses have three hearts.",
    "A day on Venus is longer than its year.",
    "Jupiter is the largest planet in our Solar System."
]
MOVIES = [
    ("The Martian", "Science fiction", "An astronaut uses science and ingenuity to survive on Mars."),
    ("Hidden Figures", "Drama", "The story of mathematicians who helped NASA make history."),
    ("The Imitation Game", "Biography / Drama", "A story about codebreaking during World War II."),
    ("Inside Out", "Animation", "An imaginative look at emotions and growing up."),
    ("The Pursuit of Happyness", "Drama", "A story of persistence through difficult circumstances.")
]
BOOKS = [
    ("Atomic Habits", "James Clear", "A practical guide to building good habits."),
    ("The Alchemist", "Paulo Coelho", "A philosophical novel about following a personal quest."),
    ("Wings of Fire", "A. P. J. Abdul Kalam and Arun Tiwari", "An autobiography about learning, science and public service.")
]
WORKOUTS = {
    "beginner": ["5-minute warm-up walk", "2 sets of 10 bodyweight squats", "2 sets of 8 wall push-ups", "2 sets of 10 glute bridges", "5-minute cool-down stretch"],
    "intermediate": ["5-minute dynamic warm-up", "3 sets of 12 squats", "3 sets of 10 push-ups", "3 sets of 12 lunges", "3 × 30-second plank", "5-minute cool-down"],
    "advanced": ["8-minute dynamic warm-up", "4 sets of 15 squats", "4 sets of 12 push-ups", "3 sets of 12 reverse lunges per side", "3 × 45-second plank", "5-minute cool-down"]
}
GK = {
    "capital of india": "New Delhi is the capital of India.",
    "largest planet": "Jupiter is the largest planet in our Solar System.",
    "red planet": "Mars is commonly called the Red Planet.",
    "python": "Python is a high-level, general-purpose programming language known for readable syntax.",
    "photosynthesis": "Photosynthesis is the process by which plants use light energy to convert carbon dioxide and water into sugars and oxygen.",
    "cpu": "The CPU (Central Processing Unit) executes instructions and performs core processing tasks in a computer."
}

def get_news(limit=5):
    feed = feedparser.parse("https://feeds.bbci.co.uk/news/world/rss.xml")
    if not feed.entries:
        return ["News feed is temporarily unavailable. Please try again later."]
    return [f"• {e.title}\n{e.link}" for e in feed.entries[:limit]]

def get_joke(): return random.choice(JOKES)
def get_trivia(): return random.choice(TRIVIA)


def get_movie_details(title):
    """Retrieve detailed movie information from the OMDb API."""

    if not OMDB_API_KEY:
        return {"error": "OMDb API key is missing. Please check your .env file."}

    if not title or not title.strip():
        return {"error": "Please enter a valid movie title."}

    url = "https://www.omdbapi.com/"

    params = {
        "apikey": OMDB_API_KEY,
        "t": title.strip(),
        "plot": "full"
    }

    try:
        response = requests.get(
            url,
            params=params,
            timeout=REQUEST_TIMEOUT
        )

        response.raise_for_status()
        data = response.json()

        if data.get("Response") == "False":
            return {"error": data.get("Error", "Movie not found.")}

        rating = data.get("imdbRating", "N/A")

        if rating != "N/A":
            try:
                score = float(rating)

                if score >= 8:
                    recommendation = "Highly recommended! ⭐"
                elif score >= 7:
                    recommendation = "Recommended! 👍"
                elif score >= 5:
                    recommendation = "Worth considering."
                else:
                    recommendation = "Below-average IMDb rating."

            except ValueError:
                recommendation = "IMDb rating is unavailable."
        else:
            recommendation = "IMDb rating is unavailable."

        return {
            "title": data.get("Title", "N/A"),
            "year": data.get("Year", "N/A"),
            "released": data.get("Released", "N/A"),
            "director": data.get("Director", "N/A"),
            "actors": data.get("Actors", "N/A"),
            "genre": data.get("Genre", "N/A"),
            "plot": data.get("Plot", "N/A"),
            "rating": rating,
            "votes": data.get("imdbVotes", "N/A"),
            "poster": data.get("Poster", "N/A"),
            "recommendation": recommendation
        }

    except requests.exceptions.Timeout:
        return {"error": "OMDb request timed out. Please try again."}

    except requests.exceptions.RequestException:
        return {"error": "Unable to connect to OMDb. Please try again later."}

    except ValueError:
        return {"error": "Invalid response received from OMDb."}

def get_book():
    title, author, desc = random.choice(BOOKS)
    return f"📚 {title} — {author}\n{desc}"

def get_restaurants(place):
    headers = {"User-Agent": "IntegratedDigitalAssistant/1.0 (student project)"}
    geo = requests.get("https://nominatim.openstreetmap.org/search",
        params={"q": place, "format": "json", "limit": 1},
        headers=headers, timeout=REQUEST_TIMEOUT)
    geo.raise_for_status()
    locations = geo.json()
    if not locations:
        return ["I couldn't locate that place. Try a city or neighbourhood name."]
    lat, lon = float(locations[0]["lat"]), float(locations[0]["lon"])
    query = f"""[out:json][timeout:15];(node["amenity"~"restaurant|cafe|fast_food"](around:2500,{lat},{lon}););out center tags 12;"""
    response = requests.post("https://overpass-api.de/api/interpreter",
        data={"data": query}, headers=headers, timeout=20)
    response.raise_for_status()
    output = []
    for item in response.json().get("elements", [])[:8]:
        tags = item.get("tags", {})
        output.append(f"• {tags.get('name', 'Unnamed place')} ({tags.get('amenity', 'eatery').replace('_', ' ')})")
    return output or ["No mapped restaurants were found nearby. Try another location."]

def make_workout(level="beginner"):
    level = level.lower().strip()
    if level not in WORKOUTS: level = "beginner"
    return f"💪 {level.title()} workout plan\n\n" + "\n".join(
        f"{i+1}. {x}" for i, x in enumerate(WORKOUTS[level])
    ) + "\n\nAdjust to your ability, rest as needed, and stop if you feel pain."

def translate_text(text, target="en"):
    return GoogleTranslator(source="auto", target=target).translate(text)

def solve_math(expression):
    try:
        return str(sympify(expression).evalf())
    except (SympifyError, SyntaxError, TypeError, ValueError, ZeroDivisionError):
        return "I couldn't solve that expression. Try 2*(5+3) or sqrt(81)."

def answer_gk(question):
    q = question.lower().strip().rstrip("?!.")
    for key, answer in GK.items():
        if key in q: return answer
    return ("I don't have a prepared answer for that question yet. Try: capital of India, "
            "largest planet, Red Planet, Python, photosynthesis, or CPU.")
