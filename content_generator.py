"""
Uses the Anthropic API to generate a fresh Pinterest pin idea:
a title, an SEO-friendly description, hashtags/keywords, and a short
design brief describing what the pin graphic should look like.
"""

import json
import anthropic

from config import ANTHROPIC_API_KEY, BUSINESS_CONTEXT

client = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)

SYSTEM_PROMPT = f"""You are a social media strategist for a Kenyan print shop.
{BUSINESS_CONTEXT}

You generate ONE Pinterest pin idea at a time. Respond with ONLY valid JSON,
no preamble, no markdown fences. Format:

{{
  "title": "short punchy pin title, under 100 characters",
  "description": "2-3 sentence SEO-friendly description with a soft call to action (e.g. WhatsApp us / order today)",
  "keywords": ["list", "of", "8-12", "seo", "keywords/hashtags"],
  "design_brief": "a short visual description of what the pin graphic should show — product, colors, mood, layout — for a designer/image generator to follow",
  "product_focus": "which SwiftInk product this pin is about"
}}
"""


def generate_pin_idea(product_hint: str | None = None, recent_titles: list[str] | None = None) -> dict:
    """
    Returns a dict: title, description, keywords, design_brief, product_focus
    """
    recent_titles = recent_titles or []
    user_prompt = "Generate a new Pinterest pin idea for SwiftInk."
    if product_hint:
        user_prompt += f" Focus this one on: {product_hint}."
    if recent_titles:
        user_prompt += (
            " Avoid repeating these recent pin titles/themes: "
            + "; ".join(recent_titles[-10:])
        )

    response = client.messages.create(
        model="claude-sonnet-4-5",
        max_tokens=600,
        system=SYSTEM_PROMPT,
        messages=[{"role": "user", "content": user_prompt}],
    )

    text = response.content[0].text.strip()
    text = text.replace("```json", "").replace("```", "").strip()
    return json.loads(text)


if __name__ == "__main__":
    idea = generate_pin_idea()
    print(json.dumps(idea, indent=2))