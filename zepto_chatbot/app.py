"""Zepto Support — Streamlit demo: delayed-order chat with mini-games."""

from __future__ import annotations

import json
import os
import re
import time

import streamlit as st
from openai import AzureOpenAI

import games as games_mod
import hangman_engine
import order_status as order_status_mod
import prompts as prompts_mod
from styles import CSS

st.set_page_config(
    page_title="Zepto Support",
    page_icon="⚡",
    layout="centered",
    initial_sidebar_state="collapsed",
)

# Azure OpenAI uses your deployment name as the `model` argument (not the public model id).
DEFAULT_AZURE_API_VERSION = "2025-01-01-preview"

GAME_LABELS = {
    "hangman": ("🎬 Hangman", "Let's play Hangman! 🎬"),
    "two_truths": ("🛒 Two Truths & a Lie", "Let's play Two Truths and a Lie! 🛒"),
    "emoji_decode": ("🍿 Emoji Decode", "Let's play Emoji Decode! 🍿"),
    "spelling_bee": ("🐝 Spelling Bee", "Let's play Spelling Bee Lite! 🐝"),
}


def init_session_state() -> None:
    if "messages" not in st.session_state:
        st.session_state.messages = []
    if "chat_ui" not in st.session_state:
        st.session_state.chat_ui = []
    if "current_game" not in st.session_state:
        st.session_state.current_game = None
    if "game_state" not in st.session_state:
        st.session_state.game_state = {}
    if "order_status" not in st.session_state:
        st.session_state.order_status = "Order Placed"
    if "last_status" not in st.session_state:
        st.session_state.last_status = "Order Placed"
    if "session_start" not in st.session_state:
        st.session_state.session_start = time.time()
    if "coupon_given" not in st.session_state:
        st.session_state.coupon_given = False


def reset_session() -> None:
    st.session_state.messages = []
    st.session_state.chat_ui = []
    st.session_state.current_game = None
    st.session_state.game_state = {}
    st.session_state.order_status = "Order Placed"
    st.session_state.last_status = "Order Placed"
    st.session_state.session_start = time.time()
    st.session_state.coupon_given = False


def _secret_first(*names: str) -> str:
    """Return first non-empty value from st.secrets[name] or os.environ[name]."""
    for name in names:
        try:
            v = st.secrets[name]
            if v is not None and str(v).strip():
                return str(v).strip()
        except Exception:
            pass
        env = os.environ.get(name, "").strip()
        if env:
            return env
    return ""


def _azure_openai_section() -> dict:
    """Optional `[azure_openai]` table in `.streamlit/secrets.toml`."""
    try:
        s = st.secrets["azure_openai"]
        if isinstance(s, dict):
            return s
    except Exception:
        pass
    return {}


def get_azure_api_key() -> str:
    v = _secret_first("AZURE_OPENAI_API_KEY", "OPENAI_API_KEY")
    if v:
        return v
    sec = _azure_openai_section()
    for k in ("api_key", "AZURE_OPENAI_API_KEY", "key"):
        x = sec.get(k)
        if x is not None and str(x).strip():
            return str(x).strip()
    return str(st.session_state.get("sidebar_azure_api_key") or "").strip()


def get_azure_endpoint() -> str:
    ep = _secret_first("AZURE_OPENAI_ENDPOINT", "AZURE_OPENAI_API_BASE")
    if not ep:
        sec = _azure_openai_section()
        for k in ("azure_endpoint", "endpoint", "AZURE_OPENAI_ENDPOINT", "base_url"):
            x = sec.get(k)
            if x is not None and str(x).strip():
                ep = str(x).strip()
                break
    if ep:
        return ep.rstrip("/")
    return str(st.session_state.get("sidebar_azure_endpoint") or "").strip().rstrip("/")


def get_azure_api_version() -> str:
    v = _secret_first("AZURE_OPENAI_API_VERSION")
    if not v:
        sec = _azure_openai_section()
        for k in ("api_version", "AZURE_OPENAI_API_VERSION"):
            x = sec.get(k)
            if x is not None and str(x).strip():
                v = str(x).strip()
                break
    if v:
        return v
    return str(st.session_state.get("sidebar_azure_api_version") or "").strip() or DEFAULT_AZURE_API_VERSION


def get_azure_deployment() -> str:
    v = _secret_first("AZURE_OPENAI_DEPLOYMENT_NAME", "AZURE_OPENAI_DEPLOYMENT")
    if not v:
        sec = _azure_openai_section()
        for k in ("deployment_name", "deployment", "AZURE_OPENAI_DEPLOYMENT_NAME", "model_deployment"):
            x = sec.get(k)
            if x is not None and str(x).strip():
                v = str(x).strip()
                break
    if v:
        return v
    return str(st.session_state.get("sidebar_azure_deployment") or "").strip()


def pill_line(status: str) -> str:
    base = "🛵 Order #Z4821 · "
    mapping = {
        "Order Placed": base + "Placed",
        "Picking items": base + "Picking items",
        "Out for delivery": base + "On the way",
        "Nearby – 2 mins away": base + "Nearby — 2 mins",
        "Delivered!": "✅ Order #Z4821 · Delivered",
    }
    return mapping.get(status, base + status)


def detect_game_from_text(text: str) -> str | None:
    t = text.lower().strip()
    if "hangman" in t and any(x in t for x in ("start", "play", "begin", "let's")):
        return "hangman"
    if ("two truths" in t or "2 truths" in t) and any(
        x in t for x in ("start", "play", "begin", "let's")
    ):
        return "two_truths"
    if ("emoji" in t and "decode" in t) or "emoji decode" in t:
        if any(x in t for x in ("start", "play", "begin", "let's")):
            return "emoji_decode"
    if "spelling" in t and any(x in t for x in ("bee", "lite", "game")):
        if any(x in t for x in ("start", "play", "begin", "let's")):
            return "spelling_bee"
    if t in ("hangman", "start hangman", "play hangman"):
        return "hangman"
    if t in ("emoji decode", "start emoji decode"):
        return "emoji_decode"
    if t in ("spelling bee", "spelling"):
        return "spelling_bee"
    return None


def maybe_stop_game(text: str) -> None:
    if not st.session_state.current_game:
        return
    p = text.lower().strip()
    stops = (
        "stop game",
        "quit game",
        "end game",
        "stop playing",
        "no more game",
        "i'm done with the game",
        "done with the game",
        "cancel the game",
    )
    if any(s in p for s in stops) or p in ("stop", "quit", "done", "i'm done", "im done"):
        st.session_state.current_game = None
        st.session_state.game_state = {}


def start_game(game_key: str) -> str:
    prev = st.session_state.current_game
    if prev is not None and prev != game_key:
        st.session_state.game_state = {}
    st.session_state.current_game = game_key
    st.session_state.game_state = games_mod.init_game(game_key, st.session_state.game_state)
    return GAME_LABELS[game_key][1]


def sync_order_status_for_llm() -> str:
    """Update session order status and return the current status."""
    new = order_status_mod.get_order_status(st.session_state.session_start)
    st.session_state.order_status = new
    return new


def inject_status_notification(new_status: str) -> None:
    old = st.session_state.last_status
    if new_status != old:
        msg = f"📦 <b>Update:</b> Your order is now {new_status}!"
        st.session_state.chat_ui.append({"role": "notify", "content": msg})
        st.session_state.last_status = new_status


def apply_delivered_rules(new_status: str) -> None:
    if new_status == "Delivered!":
        st.session_state.current_game = None
        st.session_state.game_state = {}


def build_messages_for_api(system_text: str) -> list[dict]:
    out = [{"role": "system", "content": system_text}]
    out.extend(st.session_state.messages)
    return out


def call_azure_openai(system_text: str) -> str:
    api_key = get_azure_api_key()
    endpoint = get_azure_endpoint()
    deployment = get_azure_deployment()
    api_version = get_azure_api_version()
    if not api_key:
        return (
            "⚠️ Set **Azure OpenAI API key**: `AZURE_OPENAI_API_KEY` in secrets/environment "
            "or the sidebar."
        )
    if not endpoint:
        return (
            "⚠️ Set **Azure endpoint** (e.g. `https://your-resource.openai.azure.com`): "
            "`AZURE_OPENAI_ENDPOINT` or sidebar."
        )
    if not deployment:
        return (
            "⚠️ Set **deployment name** for your chat model: `AZURE_OPENAI_DEPLOYMENT_NAME` "
            "or sidebar (this is the name in Azure AI Studio / portal, not necessarily the model id)."
        )
    client = AzureOpenAI(
        api_key=api_key,
        api_version=api_version,
        azure_endpoint=endpoint,
    )
    resp = client.chat.completions.create(
        model=deployment,
        messages=build_messages_for_api(system_text),
        temperature=0.7,
        max_tokens=400,
    )
    choice = resp.choices[0].message.content
    return (choice or "").strip()


def maybe_mark_coupon(content: str) -> str:
    if "ZPLAY20" in content and not st.session_state.coupon_given:
        st.session_state.coupon_given = True
    return content


def parse_game_state_footer(text: str) -> tuple[str, dict | None]:
    """Strip [[GAME_STATE]]{...} footer from assistant reply and parse JSON."""
    if "[[GAME_STATE]]" not in text:
        return text.strip(), None
    main, _, rest = text.partition("[[GAME_STATE]]")
    main = main.strip()
    raw = rest.strip()
    if not raw:
        return main, None
    m = re.search(r"\{.*\}\s*$", raw, re.DOTALL)
    if not m:
        return main, None
    try:
        obj = json.loads(m.group(0))
        if isinstance(obj, dict):
            return main, obj
    except json.JSONDecodeError:
        return main, None
    return main, None


def _append_assistant(reply: str) -> None:
    reply = maybe_mark_coupon(reply)
    st.session_state.messages.append({"role": "assistant", "content": reply})
    st.session_state.chat_ui.append({"role": "assistant", "content": reply})


def restart_current_game() -> None:
    """Same game, fresh round (re-init state; Hangman = new word from Python)."""
    game = st.session_state.current_game
    if not game:
        return
    st.session_state.game_state = games_mod.init_game(game, {})
    if game == "hangman":
        run_hangman_opening()
    else:
        st.session_state.messages.append(
            {"role": "user", "content": "🔄 Let's restart this game round!"}
        )
        st.session_state.chat_ui.append(
            {"role": "user", "content": "🔄 Let's restart this game round!"}
        )
        run_llm_turn()


def choose_another_game() -> None:
    """Leave current game and return to game picker."""
    st.session_state.current_game = None
    st.session_state.game_state = {}
    _append_assistant(
        "Sure—pick a game below or tell me what you'd like to play! 🎮"
    )


def render_game_controls() -> None:
    if st.session_state.current_game is None:
        return
    if st.session_state.order_status == "Delivered!":
        return
    st.markdown('<div class="zepto-game-grid zepto-game-controls-row">', unsafe_allow_html=True)
    c1, c2 = st.columns(2)
    with c1:
        if st.button("🔄 Restart game", key="btn_restart_game", use_container_width=True):
            restart_current_game()
            st.rerun()
    with c2:
        if st.button("🎮 Choose another game", key="btn_choose_game", use_container_width=True):
            choose_another_game()
            st.rerun()
    st.markdown("</div>", unsafe_allow_html=True)


def run_hangman_opening() -> None:
    """First message after Hangman starts — board is 100% Python (no LLM)."""
    new_status = sync_order_status_for_llm()
    inject_status_notification(new_status)
    apply_delivered_rules(new_status)
    if st.session_state.current_game is None:
        run_llm_turn()
        return
    reply = hangman_engine.format_opening(st.session_state.game_state)
    _append_assistant(reply)


def run_hangman_turn(user_text: str) -> None:
    """Process a guess with deterministic Python logic (no LLM)."""
    new_status = sync_order_status_for_llm()
    inject_status_notification(new_status)
    apply_delivered_rules(new_status)
    if st.session_state.current_game is None:
        run_llm_turn()
        return

    new_state, outcome = hangman_engine.apply_guess(st.session_state.game_state, user_text)
    st.session_state.game_state = new_state

    coupon_line: str | None = None
    if outcome in ("win_full", "win_letters") and not st.session_state.coupon_given:
        coupon_line = (
            "🎉 Amazing! Here's a coupon for your next order: **ZPLAY20** — enjoy 20% off!"
        )
        st.session_state.coupon_given = True

    reply = hangman_engine.format_turn_reply(new_state, outcome, coupon_line)

    if outcome in ("win_full", "win_letters", "lose"):
        st.session_state.current_game = None
        st.session_state.game_state = {}

    _append_assistant(reply)


def run_llm_turn() -> None:
    """Run order sync, optional notification, then assistant reply."""
    new_status = sync_order_status_for_llm()
    inject_status_notification(new_status)
    apply_delivered_rules(new_status)

    gs = dict(st.session_state.game_state)
    if st.session_state.current_game == "hangman":
        gs.pop("word", None)
    gs_json = json.dumps(gs, ensure_ascii=False)
    extra = ""
    if new_status == "Delivered!":
        extra = (
            "\nThe order has been DELIVERED. Congratulate the customer warmly, thank them "
            "for waiting, and end any mini-game gracefully. Do not start new games."
        )
    system_text = (
        prompts_mod.build_system_prompt(
            new_status,
            st.session_state.current_game,
            gs_json,
            st.session_state.coupon_given,
        )
        + extra
    )

    reply = call_azure_openai(system_text)
    reply, parsed_gs = parse_game_state_footer(reply)
    if parsed_gs is not None:
        st.session_state.game_state = parsed_gs
    _append_assistant(reply)


def render_notification(html_body: str) -> None:
    st.markdown(
        f'<div class="zepto-notify-wrap"><div class="zepto-notify-pill">{html_body}</div></div>',
        unsafe_allow_html=True,
    )


def render_chat() -> None:
    for item in st.session_state.chat_ui:
        if item["role"] == "notify":
            render_notification(item["content"])
        elif item["role"] == "user":
            with st.chat_message("user"):
                st.markdown(item["content"])
        else:
            with st.chat_message("assistant"):
                txt = item["content"]
                if 'class="zepto-hangman-pre"' in txt:
                    st.markdown(txt, unsafe_allow_html=True)
                else:
                    st.markdown(txt)


def render_game_prompt_and_buttons() -> None:
    if st.session_state.current_game is not None:
        return
    if st.session_state.order_status == "Delivered!":
        return
    if st.session_state.chat_ui:
        st.markdown(
            '<div class="zepto-prompt-card">🎮 <b>Play a game while you wait?</b><br/>'
            '<span style="color:#666666;font-size:0.88rem;">Tap a game below or type e.g. "start hangman".</span></div>',
            unsafe_allow_html=True,
        )
    st.markdown('<div class="zepto-game-grid">', unsafe_allow_html=True)
    c1, c2 = st.columns(2)
    with c1:
        if st.button("🎬\nHangman", key="g_hangman", use_container_width=True):
            u = start_game("hangman")
            st.session_state.messages.append({"role": "user", "content": u})
            st.session_state.chat_ui.append({"role": "user", "content": u})
            run_hangman_opening()
            st.rerun()
        if st.button("🍿\nEmoji Decode", key="g_emoji", use_container_width=True):
            u = start_game("emoji_decode")
            st.session_state.messages.append({"role": "user", "content": u})
            st.session_state.chat_ui.append({"role": "user", "content": u})
            run_llm_turn()
            st.rerun()
    with c2:
        if st.button("🛒\nTwo Truths & a Lie", key="g_tt", use_container_width=True):
            u = start_game("two_truths")
            st.session_state.messages.append({"role": "user", "content": u})
            st.session_state.chat_ui.append({"role": "user", "content": u})
            run_llm_turn()
            st.rerun()
        if st.button("🐝\nSpelling Bee", key="g_spell", use_container_width=True):
            u = start_game("spelling_bee")
            st.session_state.messages.append({"role": "user", "content": u})
            st.session_state.chat_ui.append({"role": "user", "content": u})
            run_llm_turn()
            st.rerun()
    st.markdown("</div>", unsafe_allow_html=True)


def main() -> None:
    init_session_state()
    st.markdown(CSS, unsafe_allow_html=True)

    with st.sidebar:
        st.markdown("### Zepto demo")
        st.caption(
            "Azure OpenAI: set `AZURE_OPENAI_API_KEY`, `AZURE_OPENAI_ENDPOINT`, "
            "`AZURE_OPENAI_DEPLOYMENT_NAME` in `.streamlit/secrets.toml` or env; optional "
            f"`AZURE_OPENAI_API_VERSION` (default `{DEFAULT_AZURE_API_VERSION}`)."
        )
        st.text_input(
            "Azure OpenAI API key",
            type="password",
            key="sidebar_azure_api_key",
            placeholder="Azure key",
        )
        st.text_input(
            "Azure endpoint",
            key="sidebar_azure_endpoint",
            placeholder="https://your-resource.openai.azure.com",
        )
        st.text_input(
            "Deployment name",
            key="sidebar_azure_deployment",
            placeholder="e.g. gpt-4.1-mini",
        )
        st.text_input(
            "API version (optional)",
            key="sidebar_azure_api_version",
            placeholder=DEFAULT_AZURE_API_VERSION,
        )
        if st.button("Reset session", type="primary"):
            reset_session()
            st.rerun()

    # Live status for header pill
    live_status = order_status_mod.get_order_status(st.session_state.session_start)
    st.session_state.order_status = live_status

    st.markdown(
        f"""
        <div class="zepto-header">
            <div class="zepto-header-top">
                <span class="zepto-logo">⚡ zepto</span>
                <span class="zepto-title">⚡ Zepto Support</span>
                <span style="width:52px"></span>
            </div>
            <div class="zepto-pill">{pill_line(live_status)}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    with st.container():
        if not st.session_state.chat_ui:
            st.markdown(
                '<div class="zepto-prompt-card">👋 Hi! I\'m <b>Zap</b> from Zepto Support. '
                "Your order's on the way — 🎮 <b>play a game while you wait?</b><br/>"
                '<span style="color:#666666;font-size:0.88rem;">Tap a game below or type e.g. "start hangman".</span></div>',
                unsafe_allow_html=True,
            )
        render_chat()
        render_game_prompt_and_buttons()

    render_game_controls()

    prompt = st.chat_input("Message Zap…")

    if not prompt:
        return

    maybe_stop_game(prompt)
    started_hangman = False
    g = detect_game_from_text(prompt)
    if g:
        if st.session_state.current_game is not None and st.session_state.current_game != g:
            st.session_state.game_state = {}
        st.session_state.current_game = g
        st.session_state.game_state = games_mod.init_game(g, st.session_state.game_state)
        if g == "hangman":
            started_hangman = True

    st.session_state.messages.append({"role": "user", "content": prompt})
    st.session_state.chat_ui.append({"role": "user", "content": prompt})

    if started_hangman:
        run_hangman_opening()
    elif st.session_state.current_game == "hangman":
        run_hangman_turn(prompt)
    else:
        run_llm_turn()
    st.rerun()


if __name__ == "__main__":
    main()
