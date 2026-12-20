import os
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from moviepy.editor import (
    AudioFileClip, ImageClip, VideoClip, concatenate_videoclips
)

# Put a Noto font file in a fonts/ folder next to app.py for best results.
# NotoSans-Regular.ttf covers English. NotoSansDevanagari-Regular.ttf covers Hindi and Marathi.
FONT_CANDIDATES = [
    "fonts/NotoSansDevanagari-Regular.ttf",
    "fonts/NotoSans-Regular.ttf",
    "/usr/share/fonts/truetype/noto/NotoSansDevanagari-Regular.ttf",
    "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
]


def load_font(size):
    for path in FONT_CANDIDATES:
        if os.path.exists(path):
            try:
                return ImageFont.truetype(path, size)
            except OSError:
                continue
    return ImageFont.load_default()


def wrap_text(draw, text, font, max_width):
    words = text.split()
    lines, line = [], ""
    for word in words:
        trial = (line + " " + word).strip()
        if draw.textlength(trial, font=font) <= max_width:
            line = trial
        else:
            if line:
                lines.append(line)
            line = word
    if line:
        lines.append(line)
    return lines


def burn_text(frame_img, subtitle, label):
    """Draws subtitle near the bottom and a small label at the top."""
    width, height = frame_img.size
    draw = ImageDraw.Draw(frame_img, "RGBA")

    sub_font = load_font(max(24, width // 28))
    lines = wrap_text(draw, subtitle, sub_font, int(width * 0.86))
    line_h = sub_font.size + 8
    box_h = line_h * len(lines) + 24
    top = height - box_h - int(height * 0.05)
    draw.rectangle([int(width * 0.04), top, int(width * 0.96), top + box_h], fill=(0, 0, 0, 150))
    y = top + 12
    for line in lines:
        w = draw.textlength(line, font=sub_font)
        draw.text(((width - w) / 2, y), line, font=sub_font, fill=(255, 255, 255, 255))
        y += line_h

    if label:
        lab_font = load_font(max(16, width // 55))
        w = draw.textlength(label, font=lab_font)
        draw.rectangle([16, 16, 16 + w + 20, 16 + lab_font.size + 14], fill=(0, 0, 0, 140))
        draw.text((26, 22), label, font=lab_font, fill=(255, 220, 120, 255))
    return frame_img


def scene_clip(asset, size, label, zoom=0.08):
    audio = AudioFileClip(asset["audio"])
    duration = audio.duration + 0.6  # short pause after each line

    base = Image.open(asset["image"]).convert("RGB").resize(size)
    width, height = size

    def make_frame(t):
        scale = 1 + zoom * (t / duration)
        new_w, new_h = int(width * scale), int(height * scale)
        big = base.resize((new_w, new_h))
        left, top = (new_w - width) // 2, (new_h - height) // 2
        frame = big.crop((left, top, left + width, top + height))
        frame = burn_text(frame, asset["narration"], label)
        return np.array(frame)

    clip = VideoClip(make_frame, duration=duration).set_audio(audio)
    return clip.fadein(0.3).fadeout(0.3)


def build_video(assets, size, out_path, label="Dramatized based on a true event", fps=24):
    clips = [scene_clip(a, size, label) for a in assets]
    final = concatenate_videoclips(clips, method="compose")
    final.write_videofile(
        out_path, fps=fps, codec="libx264", audio_codec="aac",
        threads=2, preset="veryfast", logger=None,
    )
    final.close()
    for c in clips:
        c.close()
    return out_path
