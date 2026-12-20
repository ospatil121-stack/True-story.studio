import json
import anthropic
import streamlit as st

MODEL = "claude-sonnet-4-5"

SYSTEM = """You are a story director for a free video platform.
You turn a story into a short video plan. Reply with JSON only.

Rules:
- Split the story into the requested number of scenes.
- narration: written in the requested language, 1 to 3 short sentences, natural spoken style.
- image_prompt: always in English, visual and concrete, no text or letters in the image.
- Never put real private individuals' faces or exact likeness in image prompts. Describe people generically (a farmer, a young woman, a crowd).
- For true events: stay with the facts the user gave. Do not invent quotes, causes, or blame. Do not accuse any named person of a crime.
- Set risk_flags for: named living people accused of wrongdoing, graphic violence, hate, sexual content, self-harm, or medical or legal claims.
- If the story is unsafe to make, set blocked to true and explain in block_reason.

JSON shape:
{
  "title": str,
  "blocked": bool,
  "block_reason": str,
  "risk_flags": [str],
  "scenes": [ {"narration": str, "image_prompt": str} ]
}
"""


def plan_video(story, language, story_type, scene_count):
    client = anthropic.Anthropic(api_key=st.secrets["ANTHROPIC_API_KEY"])
    user = (
        f"Story type: {story_type}\n"
        f"Narration language: {language}\n"
        f"Number of scenes: {scene_count}\n\n"
        f"Story:\n{story}"
    )
    msg = client.messages.create(
        model=MODEL,
        max_tokens=3000,
        system=SYSTEM,
        messages=[{"role": "user", "content": user}],
    )
    text = msg.content[0].text.strip()
    if text.startswith("```"):
        text = text.strip("`")
        text = text[text.find("{"):]
    return json.loads(text)
