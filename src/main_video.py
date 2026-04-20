import os
import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from fetch_quote import select_quote
from generate_video import make_video
from post_instagram import post_reel
from post_youtube import upload_to_youtube


def main():
    print("🔄 名言を取得中...")
    quote = select_quote(index=10)  # X投稿(0-4)とは別の名言
    print(f"📝 名言: {quote['text'][:40]}...")
    print(f"👤 著者: {quote['author']}")

    today = date.today().strftime("%Y%m%d")
    output_path = f"output/video_{today}.mp4"

    make_video(quote["text"], quote["author"], output_path)

    author_clean = quote["author"].replace("（", " ").replace("）", "")
    caption = (
        f"{quote['text']}\n\n"
        f"— {author_clean}\n\n"
        "#名言 #格言 #心に響く言葉 #名言集 #魂の言葉 #インスピレーション #モチベーション"
    )

    post_reel(output_path, caption)

    title = f"{quote['author'].split('（')[0]}の名言 | 心に響く言葉"
    description = (
        f"{quote['text']}\n\n"
        f"— {author_clean}\n\n"
        f"{caption}\n\n"
        "▶ 名言集サイト: https://soul-brighten.com"
    )
    tags = [quote["author"].split("（")[0], "名言", "格言", "心に響く言葉", "名言集"]
    upload_to_youtube(output_path, title, description, tags)

    if os.path.exists(output_path):
        os.remove(output_path)

    print("✅ Instagram・YouTube投稿完了")


if __name__ == "__main__":
    main()
