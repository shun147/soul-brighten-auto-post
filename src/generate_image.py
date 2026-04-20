import os
from pathlib import Path

from playwright.sync_api import sync_playwright

TEMPLATE_PATH = Path(__file__).parent.parent / "templates" / "x_image.html"


def _font_size(text_len: int) -> int:
    if text_len < 20:
        return 62
    elif text_len < 35:
        return 52
    elif text_len < 55:
        return 42
    else:
        return 34


def generate_x_image(quote_text: str, author: str, output_path: str) -> str:
    if not TEMPLATE_PATH.exists():
        raise FileNotFoundError(
            f"HTMLテンプレートが見つかりません: {TEMPLATE_PATH}\n"
            "templates/x_image.html が存在するか確認してください。"
        )

    template = TEMPLATE_PATH.read_text(encoding="utf-8")
    html = (
        template
        .replace("{{quote_text}}", quote_text)
        .replace("{{author_text}}", f"（{author}）")
        .replace("{{font_size}}", str(_font_size(len(quote_text))))
    )

    os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)

    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": 1080, "height": 1080})
        page.set_content(html, wait_until="networkidle")
        page.wait_for_timeout(800)
        page.screenshot(
            path=output_path,
            clip={"x": 0, "y": 0, "width": 1080, "height": 1080},
        )
        browser.close()

    print(f"✅ X用画像を生成しました: {output_path}")
    return output_path


if __name__ == "__main__":
    generate_x_image(
        "自分がやりたい事をやらんかったら、それは一体、誰の人生なんじゃ？",
        "坂本龍馬（幕末の志士）",
        "output/test_x.png",
    )
