import asyncio
import os
import urllib.parse
import requests
import edge_tts
from PIL import Image, ImageDraw


def make_image(prompt, style_words, size, out_path, seed=42):
    """Free image from Pollinations. Falls back to a plain card if it fails."""
    width, height = size
    full_prompt = f"{prompt}, {style_words}, no text, no letters, no watermark"
    url = (
        "https://image.pollinations.ai/prompt/"
        + urllib.parse.quote(full_prompt)
        + f"?width={width}&height={height}&seed={seed}&nologo=true"
    )
    for attempt in range(3):
        try:
            r = requests.get(url, timeout=90)
            if r.status_code == 200 and len(r.content) > 5000:
                with open(out_path, "wb") as f:
                    f.write(r.content)
                return out_path
        except requests.RequestException:
            pass
    # Fallback so the video still gets built
    img = Image.new("RGB", size, (25, 25, 35))
    ImageDraw.Draw(img).rectangle([40, 40, width - 40, height - 40], outline=(90, 90, 120), width=4)
    img.save(out_path)
    return out_path


async def _speak(text, voice, out_path, rate):
    communicate = edge_tts.Communicate(text, voice, rate=rate)
    await communicate.save(out_path)


def make_voice(text, voice, out_path, rate="+0%"):
    """Free neural voice from edge-tts. rate looks like -10% or +10%."""
    asyncio.run(_speak(text, voice, out_path, rate))
    return out_path


def build_assets(plan, style_words, size, voice, workdir, rate="+0%", progress=None):
    """Returns a list of dicts: narration, image path, audio path."""
    os.makedirs(workdir, exist_ok=True)
    assets = []
    total = len(plan["scenes"])
    # One seed for the whole video keeps the look more consistent
    base_seed = abs(hash(plan["title"])) % 100000
    for i, scene in enumerate(plan["scenes"]):
        img_path = os.path.join(workdir, f"scene_{i}.jpg")
        aud_path = os.path.join(workdir, f"scene_{i}.mp3")
        make_image(scene["image_prompt"], style_words, size, img_path, seed=base_seed + i)
        make_voice(scene["narration"], voice, aud_path, rate)
        assets.append({"narration": scene["narration"], "image": img_path, "audio": aud_path})
        if progress:
            progress((i + 1) / total, f"Scene {i + 1} of {total} ready")
    return assets
