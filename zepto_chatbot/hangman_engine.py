"""Deterministic Bollywood Hangman: letter reveals, wrong counts, and display are computed here."""

from __future__ import annotations

import html
import re
from typing import Any

# All gallows lines same character width so monospace lines up.
_GALLOWS_W = 17


def _gallows_lines() -> list[str]:
    """Gallows using | and _; rope | under the beam (aligned in a fixed-width column)."""
    w = _GALLOWS_W
    lines = [
        "    _________    ",  # top beam
        "   |         |   ",
        "   |         |   ",
        "   |         |   ",
        "   |         |   ",
        " __|_________|__ ",  # base + beam junction
        "       |         ",  # rope (centered under beam)
    ]
    assert all(len(s) == w for s in lines), [len(s) for s in lines]
    return lines


def _center_in_field(text: str, width: int = _GALLOWS_W) -> str:
    """Center text in a fixed-width line (for emoji + ASCII alignment)."""
    t = text.strip()
    if len(t) >= width:
        return t[:width]
    pad = width - len(t)
    left = pad // 2
    right = pad - left
    return " " * left + t + " " * right


def _hangman_html_block(lines: list[str]) -> str:
    """Streamlit markdown strips newlines inside HTML; use explicit <br/> per line."""
    inner = "<br/>".join(html.escape(line) for line in lines)
    return f'<div class="zepto-hangman-pre">{inner}</div>'


def _hangman_figure_lines(wrong_count: int) -> list[str]:
    """
    Cumulative figure arranged as a person: head → shirt → hands → legs.
    wrong_count 1..6 maps to body parts added (6 = full figure before game over).
    Face is happy (🙂) until death at 6 wrong guesses (😵).
    """
    wc = max(0, min(wrong_count, 6))
    if wc <= 0:
        return []
    lines: list[str] = []
    
    # Head (centered) - happy until death
    face = "😵" if wc >= 6 else "🙂"
    lines.append(f"  {face}")
    
    # Body line: left hand + shirt + right hand
    if wc >= 2:
        body_line = ""
        if wc >= 3:  # left hand appears
            body_line += "🫲"
        else:
            body_line += "  "  # two spaces to center shirt under face
        body_line += "👕"  # shirt always in middle when body appears
        if wc >= 4:  # right hand appears
            body_line += "🫱"
        lines.append(body_line)
    
    # Legs line
    if wc >= 5:
        if wc >= 6:  # both legs
            lines.append(" 🦵🦵")
        else:  # just left leg
            lines.append(" 🦵 ")
    
    return lines


def _norm(s: str) -> str:
    return re.sub(r"\s+", " ", s.strip().upper())


def _guessed_set(letters: list[str]) -> set[str]:
    return {x.upper() for x in letters if len(x) == 1 and x.isalpha()}


def hangman_art(wrong_count: int) -> str:
    """Emoji hangman figure only; explicit <br/> so Streamlit doesn't collapse lines."""
    wc = max(0, min(wrong_count, 6))
    fig = _hangman_figure_lines(wc)
    if wc == 0:
        return "<em>(no wrong guesses yet — you're safe!)</em>"
    return _hangman_html_block(fig)


def word_count(word: str) -> int:
    return len(word.split())


def format_masked_title(word: str, guessed: set[str]) -> str:
    """One slot per letter within each word; words separated by a visible divider (markdown collapses plain spaces)."""
    words = word.upper().split()
    if not words:
        return ""
    chunks: list[str] = []
    for w in words:
        slots = " ".join(c if c in guessed else "_" for c in w)
        chunks.append(slots)
    # Middle dot + spaces — survives markdown so multi-word titles stay readable
    return "  ·  ".join(chunks)


def all_letters_revealed(word: str, guessed: set[str]) -> bool:
    for ch in word.upper():
        if ch == " ":
            continue
        if ch not in guessed:
            return False
    return True


def apply_guess(state: dict[str, Any], user_text: str) -> tuple[dict[str, Any], str]:
    """
    Apply one guess. Returns (new_state, outcome).

    outcome: duplicate | invalid | win_full | win_letters | wrong_letter | correct_letter | lose
    """
    word = (state.get("word") or "").strip()
    if not word:
        return state, "invalid"

    raw = user_text.strip()
    if not raw:
        return state, "invalid"

    guessed: list[str] = list(state.get("guessed_letters") or [])
    gset = _guessed_set(guessed)
    wrong_count = int(state.get("wrong_count") or 0)

    # Single-letter guess
    if len(raw) == 1 and raw.isalpha():
        letter = raw.upper()
        if letter in gset:
            return {**state, "guessed_letters": guessed, "wrong_count": wrong_count}, "duplicate"

        guessed = guessed + [letter]
        gset = _guessed_set(guessed)

        if letter in word.upper():
            if all_letters_revealed(word, gset):
                out = {**state, "guessed_letters": guessed, "wrong_count": wrong_count, "status": "won"}
                return out, "win_letters"
            return {**state, "guessed_letters": guessed, "wrong_count": wrong_count, "status": "playing"}, "correct_letter"

        wrong_count = min(wrong_count + 1, 6)
        st = {**state, "guessed_letters": guessed, "wrong_count": wrong_count, "status": "playing"}
        if wrong_count >= 6:
            return {**st, "status": "lost"}, "lose"
        return st, "wrong_letter"

    # Full title guess
    if _norm(raw) == _norm(word):
        return {**state, "guessed_letters": guessed, "wrong_count": wrong_count, "status": "won"}, "win_full"

    wrong_count = min(wrong_count + 1, 6)
    st = {**state, "guessed_letters": guessed, "wrong_count": wrong_count, "status": "playing"}
    if wrong_count >= 6:
        return {**st, "status": "lost"}, "lose"
    return st, "wrong_title"


def format_opening(state: dict[str, Any]) -> str:
    word = state.get("word") or ""
    gset: set[str] = set()
    masked = format_masked_title(word, gset)
    art = hangman_art(0)
    n = word_count(word)
    wc_note = f"This title has **{n}** word{'s' if n != 1 else ''} (each part is shown between **·**).\n\n"
    return (
        "Great! Let's play **Hangman** with a Bollywood movie title. 🎬\n\n"
        f"{wc_note}"
        f"**Word:** {masked}\n\n"
        f"**Hangman:**\n{art}\n\n"
        "**Letters tried:** _(none yet)_\n\n"
        "Guess **one letter** (A–Z) or try the **full title** anytime. Good luck!"
    )


def format_turn_reply(state: dict[str, Any], outcome: str, coupon_line: str | None) -> str:
    """Build assistant markdown after apply_guess."""
    word = (state.get("word") or "").strip()
    guessed: list[str] = list(state.get("guessed_letters") or [])
    gset = _guessed_set(guessed)
    wrong_count = int(state.get("wrong_count") or 0)
    masked = format_masked_title(word, gset)
    letters_str = ", ".join(sorted(gset)) if gset else "_(none yet)_"
    art = hangman_art(wrong_count)

    lines: list[str] = []

    if outcome == "duplicate":
        lines.append("You already tried that letter — pick a **new** letter or guess the full title!")

    elif outcome == "invalid":
        lines.append("Send **one letter** (A–Z) or a **full movie title** guess.")

    elif outcome == "correct_letter":
        lines.append("Nice! That letter is in the title. ✨")

    elif outcome == "wrong_letter":
        lines.append("Oops — that letter isn't in the title.")

    elif outcome == "wrong_title":
        lines.append("Not quite — that's not the title. One step closer to the hangman… 😅")

    elif outcome == "win_full":
        lines.append("🎉 **You nailed the full title!** Amazing!")
        lines.append(f"**Answer:** **{word}**")
    elif outcome == "win_letters":
        lines.append("🎉 **You revealed the whole title!** Brilliant!")
        lines.append(f"**Answer:** **{word}**")

    elif outcome == "lose":
        lines.append("💀 **Game over** — too many wrong guesses.")
        lines.append("")
        lines.append(f"**Final Hangman:**\n{art}")
        lines.append("")
        lines.append(f"**Answer:** **{word}**")

    if outcome not in ("lose", "win_full", "win_letters"):
        lines.append("")
        lines.append(f"**Word:** {masked}")
        lines.append("")
        lines.append(f"**Hangman:**\n{art}")
        lines.append("")
        lines.append(f"**Letters tried:** {letters_str}")
        lines.append("")
        lines.append(f"**Wrong guesses:** {wrong_count} / 6")

    if outcome in ("win_full", "win_letters"):
        if coupon_line:
            lines.append("")
            lines.append(coupon_line)
        lines.append("")
        lines.append("Want another round? Tap a game card or say **start hangman**.")

    if outcome == "lose":
        lines.append("")
        lines.append("Want to try again? Tap **Hangman** or say **start hangman**.")

    return "\n".join(lines).strip()
