"""
Configuration for the SwiftInk Pinterest bot.
All secrets are pulled from environment variables — never hardcode keys here.

Required environment variables:
  ANTHROPIC_API_KEY  -> for generating pin titles/descriptions/keywords
  TELEGRAM_BOT_TOKEN -> from @BotFather
  TELEGRAM_CHAT_ID   -> your personal Telegram chat id (bot only talks to you)

Note: this bot does NOT post to Pinterest. It only generates ideas/images
and sends them to you on Telegram for manual posting.
"""

import os

ANTHROPIC_API_KEY = os.environ.get("ANTHROPIC_API_KEY", "")
TELEGRAM_BOT_TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN", "")
TELEGRAM_CHAT_ID = os.environ.get("TELEGRAM_CHAT_ID", "")

# Business context injected into every content-generation prompt.
BUSINESS_CONTEXT = """
SwiftInk is a design-led print shop in Nairobi, Kenya. Ordering is
WhatsApp-first, payments are via M-Pesa, and turnaround is 24 hours.
Core products: business cards, flyers, banners, branded packaging
(boxes, paper bags, envelopes), custom stationery, and event materials
(including memorial/funeral programs).
Tone: modern, clean, professional but approachable. Target audience:
Nairobi small business owners, event planners, and individuals needing
quick, quality prints.
"""

# Where generated pin images are temporarily stored
OUTPUT_DIR = os.path.join(os.path.dirname(__file__), "generated_pins")
os.makedirs(OUTPUT_DIR, exist_ok=True)