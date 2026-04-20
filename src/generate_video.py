import math
import os
import re

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
import moviepy.editor as mpy

W, H = 1080, 1920
FPS = 24
DURATION = 30
BG_COLOR = (7, 7, 24)

FONT_PATHS = [
    "/usr/share/fonts/opentype/noto/NotoSerifCJKjp-Regular.otf",
    "/usr/share/fonts/opentype/noto/NotoSerifCJK-Regular.ttc",
    "/usr/share/fonts/noto-cjk/NotoSerifCJKjp-Regular.otf",
    "/System/Library/Fonts/ヒラギノ明朝 ProN.ttc",
    "/Library/Fonts/NotoSerifCJKjp-Regular.otf",
]

PARTICLE_COLORS = [
    (255, 200, 50),   # ゴールド
    (220, 220, 255),  # ソフトホワイト
    (255, 150, 200),  # ソフトピンク
    (100, 180, 255),  # ライトブルー
]


def _get_font(size: int) -> ImageFont.FreeTypeFont:
    for path in FONT_PATHS:
        if os.path.exists(path):
            return ImageFont.truetype(path, size)
    print("警告: 日本語フォントが見つかりません。デフォルトフォントを使用します。")
    return ImageFont.load_default()


def _make_stamp(radius: int, color: tuple, alpha: int) -> Image.Image:
    """ボケた光の粒（スタンプ）を事前生成"""
    size = radius * 6
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    for r in range(radius, 0, -1):
        a = int(alpha * (r / radius) ** 0.6)
        draw.ellipse(
            [size // 2 - r, size // 2 - r, size // 2 + r, size // 2 + r],
            fill=(*color, a),
        )
    return img.filter(ImageFilter.GaussianBlur(radius=radius // 3 + 1))


def _init_particles(n: int = 20, seed: int = 42) -> list:
    rng = np.random.default_rng(seed)
    particles = []
    for i in range(n):
        color = PARTICLE_COLORS[i % len(PARTICLE_COLORS)]
        radius = int(rng.integers(25, 80))
        alpha = int(rng.integers(35, 90))
        particles.append({
            "x": float(rng.integers(0, W)),
            "y": float(rng.integers(0, H)),
            "freq":   rng.uniform(0.08, 0.25),
            "freq2":  rng.uniform(0.08, 0.25),
            "phase":  rng.uniform(0, math.pi * 2),
            "phase2": rng.uniform(0, math.pi * 2),
            "amp":    rng.uniform(40, 120),
            "amp2":   rng.uniform(40, 120),
            "stamp":  _make_stamp(radius, color, alpha),
        })
    return particles


def _split_phrases(text: str, max_len: int = 13) -> list:
    """名言を表示フレーズに分割"""
    parts = re.split(r"([。、！？\n])", text)
    phrases, current = [], ""
    for part in parts:
        current += part
        if re.search(r"[。！？\n]", part) or len(current) >= max_len:
            if current.strip():
                phrases.append(current.strip())
            current = ""
    if current.strip():
        phrases.append(current.strip())
    return [p for p in phrases if p]


def _alpha_at(t: float, start: float, fade: float = 0.5) -> float:
    if t < start:
        return 0.0
    elif t < start + fade:
        return (t - start) / fade
    return 1.0


def _fade_out(t: float, end: float, fade: float = 0.8) -> float:
    if t > end:
        return 0.0
    elif t > end - fade:
        return (end - t) / fade
    return 1.0


def make_video(quote_text: str, author: str, output_path: str) -> str:
    os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)

    particles = _init_particles(n=20)
    phrases = _split_phrases(quote_text)

    # タイミング設計
    intro = 1.0
    brand_start = DURATION - 4.5
    author_duration = 2.5
    author_start = brand_start - author_duration - 0.5
    phrase_total = author_start - intro
    phrase_dur = phrase_total / max(len(phrases), 1)

    font_quote = _get_font(68)
    font_author = _get_font(34)
    font_brand = _get_font(40)

    def _text_width(draw, text, font):
        bbox = draw.textbbox((0, 0), text, font=font)
        return bbox[2] - bbox[0], bbox[3] - bbox[1]

    def make_frame(t):
        # 背景
        bg = Image.new("RGBA", (W, H), (*BG_COLOR, 255))

        # パーティクル描画
        for p in particles:
            px = int(p["x"] + math.sin(t * p["freq"] + p["phase"]) * p["amp"]) % W
            py = int(p["y"] + math.cos(t * p["freq2"] + p["phase2"]) * p["amp2"]) % H
            stamp = p["stamp"]
            sw = stamp.size[0]
            try:
                bg.paste(stamp, (px - sw // 2, py - sw // 2), stamp)
            except Exception:
                pass

        # テキストオーバーレイ
        overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        draw = ImageDraw.Draw(overlay)

        # フレーズ（フェードイン）
        total_h = len(phrases) * 90
        base_y = H // 2 - total_h // 2

        for i, phrase in enumerate(phrases):
            start_t = intro + i * phrase_dur
            a = _alpha_at(t, start_t) * _fade_out(t, brand_start + 0.5)
            if a <= 0:
                continue
            ia = int(a * 255)
            tw, th = _text_width(draw, phrase, font_quote)
            x = (W - tw) // 2
            y = base_y + i * 90
            # 影
            draw.text((x + 2, y + 2), phrase, font=font_quote, fill=(0, 0, 0, ia // 2))
            draw.text((x, y), phrase, font=font_quote, fill=(255, 255, 255, ia))

        # 著者名
        a_author = _alpha_at(t, author_start) * _fade_out(t, brand_start + 0.3)
        if a_author > 0:
            ia = int(a_author * 255)
            author_text = f"— {author}"
            tw, _ = _text_width(draw, author_text, font_author)
            draw.text(
                ((W - tw) // 2, base_y + len(phrases) * 90 + 40),
                author_text, font=font_author, fill=(180, 180, 200, ia),
            )

        # ブランド名（最後4.5秒）
        a_brand = _alpha_at(t, brand_start) * _fade_out(t, DURATION - 0.3)
        if a_brand > 0:
            ia = int(a_brand * 255)
            brand = "〜 心を輝かせる名言集 〜"
            tw, _ = _text_width(draw, brand, font_brand)
            draw.text(
                ((W - tw) // 2, H - 220),
                brand, font=font_brand, fill=(255, 210, 80, ia),
            )

        result = Image.alpha_composite(bg, overlay)
        return np.array(result.convert("RGB"))

    clip = mpy.VideoClip(make_frame, duration=DURATION)
    clip.write_videofile(
        output_path,
        fps=FPS,
        codec="libx264",
        audio=False,
        ffmpeg_params=["-crf", "23", "-preset", "fast"],
        logger=None,
    )

    print(f"✅ 動画を生成しました: {output_path}")
    return output_path


if __name__ == "__main__":
    make_video(
        "自分がやりたい事をやらんかったら、それは一体、誰の人生なんじゃ？",
        "坂本龍馬（幕末の志士）",
        "output/test_video.mp4",
    )
