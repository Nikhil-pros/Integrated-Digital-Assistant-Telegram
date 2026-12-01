from bot.services import make_workout, solve_math, answer_gk
from bot.handlers import parse_duration

def test_math():
    assert solve_math("2*(5+3)").startswith("16")

def test_workout_fallback():
    assert "Beginner workout plan" in make_workout("unknown")

def test_gk():
    assert "Jupiter" in answer_gk("What is the largest planet?")

def test_duration():
    assert parse_duration("5m") == 300
    assert parse_duration("30s") == 30
