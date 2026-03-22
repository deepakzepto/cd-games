"""Game state initialization helpers for Zepto mini-games."""

from __future__ import annotations

import json
import random
from typing import Any

# Popular Hindi/Bollywood releases (roughly last 10 years from 2025). Letters only — no digits,
# so single-letter guessing stays fair (see hangman_engine.all_letters_revealed).
HANGMAN_WORDS = [
    "DANGAL",
    "BAJRANGI BHAIJAAN",
    "SULTAN",
    "SANJU",
    "RAAZI",
    "PADMAAVAT",
    "ANDHADHUN",
    "BADHAAI HO",
    "STREE",
    "KABIR SINGH",
    "GULLY BOY",
    "TANHAJI",
    "SHERSHAH",
    "SOORYAVANSHI",
    "PUSHPA",
    "BRAHMASTRA",
    "DRISHYAM",
    "PATHAAN",
    "JAWAN",
    "ANIMAL",
    "DUNKI",
    "JUGJUGG JEEYO",
    "ROCKY AUR RANI KI PREM KAHANI",
    "FIGHTER",
    "CREW",
]

EMOJI_DECODE_ROUNDS: list[tuple[str, str]] = [
    ("🥔➕🔥➕🧂", "Lays Classic Salted"),
    ("🌽➕🍋➕🌶️", "Kurkure"),
    ("🍫➕🥛", "Dairy Milk"),
    ("🧅➕🟡", "Onion Rings (Bingo)"),
    ("🌾➕🍯", "Digestive Biscuits"),
    ("🐄➕🍬", "Milkmaid"),
    ("☕➕🍪", "Bourbon Biscuit"),
    ("🥜➕🧈", "Peanut Butter"),
]

SPELLING_WORDS: list[tuple[str, str]] = [
    ("CHARCUTERIE", "A fancy spread of cured meats and cheeses"),
    ("TURMERIC", "The golden spice in every Indian kitchen"),
    ("KOMBUCHA", "A fizzy fermented tea drink"),
    ("MASCARPONE", "Italian cream cheese used in tiramisu"),
    ("GHEE", "Clarified butter used in Indian cooking"),
    ("QUINOA", "A protein-rich Andean grain"),
    ("JALAPEÑO", "A spicy Mexican pepper"),
    ("SOURDOUGH", "Bread made with a fermented starter"),
    ("EDAMAME", "Japanese steamed green soybeans"),
    ("PROSCIUTTO", "Italian dry-cured ham, sliced thin"),
]


def _new_game_state(base: dict[str, Any]) -> dict[str, Any]:
    return dict(base)


def init_hangman(game_state: dict[str, Any]) -> dict[str, Any]:
    used: list[str] = list(game_state.get("hangman_words_used") or [])
    pool = [w for w in HANGMAN_WORDS if w not in used]
    if not pool:
        used = []
        pool = list(HANGMAN_WORDS)
    word = random.choice(pool)
    used.append(word)
    return _new_game_state(
        {
            "hangman_words_used": used,
            "word": word,
            "guessed_letters": [],
            "wrong_count": 0,
            "status": "playing",
        }
    )


def init_two_truths(game_state: dict[str, Any]) -> dict[str, Any]:
    round_num = int(game_state.get("two_truths_round") or 0) + 1
    return _new_game_state(
        {
            "two_truths_round": round_num,
            "max_rounds": 4,
            "status": "playing",
        }
    )


def init_emoji_decode(game_state: dict[str, Any]) -> dict[str, Any]:
    used_idx: list[int] = list(game_state.get("emoji_used_indices") or [])
    available = [i for i in range(len(EMOJI_DECODE_ROUNDS)) if i not in used_idx]
    if not available:
        used_idx = []
        available = list(range(len(EMOJI_DECODE_ROUNDS)))
    idx = random.choice(available)
    used_idx.append(idx)
    emojis, answer = EMOJI_DECODE_ROUNDS[idx]
    score = int(game_state.get("emoji_score") or 0)
    total = int(game_state.get("emoji_total") or 0)
    return _new_game_state(
        {
            "emoji_used_indices": used_idx,
            "current_index": idx,
            "current_emojis": emojis,
            "current_answer": answer,
            "emoji_score": score,
            "emoji_total": total,
            "status": "playing",
        }
    )


def init_spelling_bee(game_state: dict[str, Any]) -> dict[str, Any]:
    used_idx: list[int] = list(game_state.get("spelling_used_indices") or [])
    available = [i for i in range(len(SPELLING_WORDS)) if i not in used_idx]
    if not available:
        used_idx = []
        available = list(range(len(SPELLING_WORDS)))
    idx = random.choice(available)
    used_idx.append(idx)
    word, definition = SPELLING_WORDS[idx]
    score = int(game_state.get("spelling_score") or 0)
    total = int(game_state.get("spelling_total") or 0)
    return _new_game_state(
        {
            "spelling_used_indices": used_idx,
            "current_word": word,
            "current_definition": definition,
            "spelling_score": score,
            "spelling_total": total,
            "last_try_used": False,
            "status": "playing",
        }
    )


def init_game(game_key: str, game_state: dict[str, Any]) -> dict[str, Any]:
    if game_key == "hangman":
        return init_hangman(game_state)
    if game_key == "two_truths":
        return init_two_truths(game_state)
    if game_key == "emoji_decode":
        return init_emoji_decode(game_state)
    if game_key == "spelling_bee":
        return init_spelling_bee(game_state)
    return {}


def game_state_json(game_state: dict[str, Any]) -> str:
    """Serialize game state; omit redundant secret fields if needed by masking word for logs — LLM needs full state."""
    try:
        return json.dumps(game_state, ensure_ascii=False)
    except (TypeError, ValueError):
        return "{}"
