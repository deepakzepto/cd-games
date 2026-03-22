"""All CSS for the Zepto phone mockup, injected via st.markdown."""

CSS = """
<style>
/* Page & Streamlit chrome */
html, body, [data-testid="stAppViewContainer"] {
  background-color: #F0F0F0 !important;
}
/* Remove gap reserved for hidden header toolbar */
section.main {
  padding-top: 0 !important;
  margin-top: 0 !important;
}
/* Phone mockup: outer chassis + inner “screen” (main block = device) */
section.main > div.block-container {
  max-width: 390px !important;
  width: min(100%, 390px) !important;
  min-height: 844px;
  margin-left: auto !important;
  margin-right: auto !important;
  margin-top: 0.5rem !important;
  margin-bottom: 0.75rem !important;
  padding-top: 0.75rem !important;
  padding-bottom: 1rem !important;
  padding-left: 0.75rem !important;
  padding-right: 0.75rem !important;
  background: #F3EFFE !important;
  border-radius: 40px;
  box-sizing: border-box;
  overflow: hidden;
  /* Bezel / phone frame */
  border: 3px solid #1a1a1a;
  box-shadow:
    0 0 0 2px #3d3d3d,
    0 0 0 6px #0f0f0f,
    0 0 0 8px #6E3FF3,
    0 28px 64px rgba(0, 0, 0, 0.28),
    inset 0 2px 8px rgba(255, 255, 255, 0.12);
}

[data-testid="stHeader"] { visibility: hidden !important; height: 0 !important; min-height: 0 !important; }
footer { visibility: hidden !important; height: 0 !important; }
[data-testid="stToolbar"] { visibility: hidden !important; }
[data-testid="stDecoration"] { visibility: hidden !important; }
#MainMenu { visibility: hidden !important; }
.stDeployButton { display: none !important; }

.zepto-header {
  background: linear-gradient(135deg, #6E3FF3 0%, #4B0082 100%);
  padding: 14px 16px 16px;
  color: #FFFFFF;
  flex-shrink: 0;
  border-radius: 30px 30px 0 0;
  margin: 0;
}

.zepto-header-top {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 10px;
}

.zepto-logo {
  font-size: 1.05rem;
  font-weight: 700;
  letter-spacing: -0.02em;
  color: #FFFFFF;
}

.zepto-title {
  font-size: 1.15rem;
  font-weight: 700;
  margin: 0;
  text-align: center;
  flex: 1;
}

.zepto-pill {
  display: inline-block;
  background: rgba(255,255,255,0.2);
  border: 1px solid rgba(255,255,255,0.35);
  border-radius: 999px;
  padding: 6px 12px;
  font-size: 0.78rem;
  margin-top: 4px;
  width: 100%;
  text-align: center;
  box-sizing: border-box;
}

/* Chat bubbles: Streamlit user messages use flex-direction row-reverse */
section.main > div.block-container [data-testid="stChatMessage"] {
  padding-top: 0.35rem;
  padding-bottom: 0.35rem;
}

section.main > div.block-container [data-testid="stChatMessage"][style*="row-reverse"] div[data-testid="stMarkdownContainer"],
section.main > div.block-container [data-testid="stChatMessage"][aria-label*="user"] div[data-testid="stMarkdownContainer"] {
  background: #6E3FF3 !important;
  color: #FFFFFF !important;
  border-radius: 16px 16px 4px 16px !important;
  padding: 10px 14px !important;
  border: none !important;
}

section.main > div.block-container [data-testid="stChatMessage"][style*="row-reverse"] div[data-testid="stMarkdownContainer"] p,
section.main > div.block-container [data-testid="stChatMessage"][style*="row-reverse"] div[data-testid="stMarkdownContainer"] li,
section.main > div.block-container [data-testid="stChatMessage"][aria-label*="user"] div[data-testid="stMarkdownContainer"] p,
section.main > div.block-container [data-testid="stChatMessage"][aria-label*="user"] div[data-testid="stMarkdownContainer"] li {
  color: #FFFFFF !important;
}

section.main > div.block-container [data-testid="stChatMessage"]:not([style*="row-reverse"]):not([aria-label*="user"]) div[data-testid="stMarkdownContainer"] {
  background: #FFFFFF !important;
  color: #1A1A1A !important;
  border-radius: 16px 16px 16px 4px !important;
  padding: 10px 14px !important;
  border: 1px solid #E5E0EB !important;
}

section.main > div.block-container [data-testid="stChatMessage"]:not([style*="row-reverse"]):not([aria-label*="user"]) div[data-testid="stMarkdownContainer"] p,
section.main > div.block-container [data-testid="stChatMessage"]:not([style*="row-reverse"]):not([aria-label*="user"]) div[data-testid="stMarkdownContainer"] li {
  color: #1A1A1A !important;
}

.zepto-notify-wrap {
  display: flex;
  justify-content: center;
  margin: 8px 0 12px;
}

.zepto-notify-pill {
  background: #E8DDFC;
  color: #4B0082;
  border: 1px solid #C9B6F5;
  border-radius: 999px;
  padding: 8px 14px;
  font-size: 0.85rem;
  text-align: center;
  max-width: 92%;
}

.zepto-prompt-card {
  background: #FFFFFF;
  border: 1px solid #E5E0EB;
  border-radius: 16px;
  padding: 14px 16px;
  margin-bottom: 12px;
  color: #1A1A1A;
  font-size: 0.95rem;
  box-shadow: 0 2px 8px rgba(110,63,243,0.08);
}

.zepto-game-grid {
  margin-top: 8px;
}

section.main > div.block-container div[data-testid="column"] {
  padding: 4px !important;
}

/* Game card buttons — target buttons in game grid */
.zepto-game-grid button {
  width: 100% !important;
  background: linear-gradient(180deg, #FFFFFF 0%, #F3EFFE 100%) !important;
  color: #1A1A1A !important;
  border: 1px solid #D9C8F5 !important;
  border-radius: 14px !important;
  padding: 14px 10px !important;
  font-weight: 600 !important;
  font-size: 0.82rem !important;
  min-height: 72px !important;
  line-height: 1.3 !important;
}

.zepto-game-grid button:hover {
  border-color: #6E3FF3 !important;
  box-shadow: 0 2px 12px rgba(110,63,243,0.2) !important;
}

.zepto-game-controls-row {
  margin-top: 10px;
}

.zepto-game-controls-row button {
  min-height: 48px !important;
  padding: 10px 8px !important;
  font-size: 0.8rem !important;
}

/* Hangman ASCII + emoji: pre preserves spaces so |       | doesn’t collapse to | | */
.zepto-hangman-pre {
  font-family: ui-monospace, "SF Mono", Menlo, Consolas, monospace !important;
  font-size: 0.78rem !important;
  line-height: 1.22 !important;
  margin: 0.4rem 0 0.6rem !important;
  padding: 12px 14px !important;
  background: #FFFFFF !important;
  border-radius: 12px !important;
  border: 1px solid #E5E0EB !important;
  overflow-x: auto !important;
  color: #1A1A1A !important;
  text-align: left !important;
  display: block !important;
  white-space: pre !important;
}

/* Chat input — global test id (may sit in sticky/footer region) */
[data-testid="stChatInput"] {
  background: #FFFFFF !important;
  border-radius: 22px !important;
  border: 1px solid #E5E0EB !important;
}

/* Sidebar tweaks */
[data-testid="stSidebar"] {
  background: #F3EFFE;
}
</style>
"""
