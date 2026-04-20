import hashlib
import re
import json
from datetime import date, datetime

import requests
from bs4 import BeautifulSoup

WP_API = "https://soul-brighten.com/wp-json/wp/v2"


def get_trending_keywords():
    try:
        from pytrends.request import TrendReq
        pytrends = TrendReq(hl='ja-JP', tz=540)
        df = pytrends.trending_searches(pn='japan')
        return df[0].tolist()[:20]
    except Exception as e:
        print(f"トレンド取得スキップ（フォールバック: 新着順）: {e}")
        return []


def fetch_posts(count=100):
    try:
        resp = requests.get(
            f"{WP_API}/posts",
            params={"per_page": count, "orderby": "date", "order": "desc", "_embed": True},
            timeout=30,
        )
        resp.raise_for_status()
        return resp.json()
    except Exception as e:
        raise RuntimeError(f"WordPress APIからの投稿取得に失敗しました。soul-brighten.comに接続できるか確認してください。詳細: {e}")


def parse_quotes(post):
    soup = BeautifulSoup(post["content"]["rendered"], "lxml")
    quotes = []

    for bq in soup.find_all("blockquote"):
        strong = bq.find("strong")
        text = (strong or bq).get_text(strip=True)
        if len(text) < 10:
            continue

        # 著者名: blockquoteの直後のテキストノードまたは要素
        author = post["title"]["rendered"]
        sibling = bq.find_next_sibling()
        if sibling:
            candidate = sibling.get_text(strip=True)
            if candidate and len(candidate) < 60:
                author = candidate

        img_url = None
        try:
            img_url = post["_embedded"]["wp:featuredmedia"][0]["source_url"]
        except (KeyError, IndexError):
            pass

        quotes.append({
            "text": text,
            "author": author,
            "post_title": post["title"]["rendered"],
            "post_url": post["link"],
            "post_date": post["date"],
            "featured_image": img_url,
        })

    return quotes


def select_quote(index: int = 0):
    """
    今日投稿する名言を選択する。
    index: 0-4 (X用 5投稿/日), 10 (動画用)
    同じ日・同じindexは常に同じ名言を返す（冪等性）。
    """
    posts = fetch_posts(count=100)
    trending = get_trending_keywords()

    # トレンドスコアで並び替え（マッチなければ新着順）
    scored = []
    for post in posts:
        title = post["title"]["rendered"]
        score = sum(10 for kw in trending if kw in title)
        pub_ts = datetime.fromisoformat(post["date"].replace("Z", "+00:00")).timestamp()
        scored.append((score, pub_ts, post))

    scored.sort(key=lambda x: (-x[0], -x[1]))

    all_quotes = []
    for _, _, post in scored:
        all_quotes.extend(parse_quotes(post))

    if not all_quotes:
        raise RuntimeError(
            "名言が1件も取得できませんでした。"
            "soul-brighten.comの記事構造（blockquoteタグ）を確認してください。"
        )

    today_str = date.today().strftime("%Y%m%d")
    seed = int(hashlib.md5(f"{today_str}-{index}".encode()).hexdigest(), 16)
    return all_quotes[seed % len(all_quotes)]


if __name__ == "__main__":
    quote = select_quote(index=0)
    print(json.dumps(quote, ensure_ascii=False, indent=2))
