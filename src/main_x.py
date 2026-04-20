import json
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from fetch_quote import select_quote
from generate_image import generate_x_image
from post_x import post_to_x


def main():
    quote_index = int(os.getenv("QUOTE_INDEX", "0"))
    print(f"🔄 名言を取得中... (index={quote_index})")

    quote = select_quote(index=quote_index)
    print(f"📝 名言: {quote['text'][:40]}...")
    print(f"👤 著者: {quote['author']}")

    output_path = f"output/x_{quote_index}.png"
    generate_x_image(quote["text"], quote["author"], output_path)

    hashtags = ["#名言", "#格言", "#心に響く言葉", "#名言集", "#魂の言葉"]
    post_to_x(output_path, hashtags)

    if os.path.exists(output_path):
        os.remove(output_path)

    print("✅ X投稿完了")


if __name__ == "__main__":
    main()
