import os

import tweepy


def post_to_x(image_path: str, hashtags: list = None) -> str:
    for var in ("X_API_KEY", "X_API_SECRET", "X_ACCESS_TOKEN", "X_ACCESS_TOKEN_SECRET"):
        if not os.getenv(var):
            raise EnvironmentError(
                f"環境変数 {var} が設定されていません。"
                "GitHub Secrets の設定を README.md で確認してください。"
            )

    auth = tweepy.OAuth1UserHandler(
        os.environ["X_API_KEY"],
        os.environ["X_API_SECRET"],
        os.environ["X_ACCESS_TOKEN"],
        os.environ["X_ACCESS_TOKEN_SECRET"],
    )
    api_v1 = tweepy.API(auth)
    client = tweepy.Client(
        consumer_key=os.environ["X_API_KEY"],
        consumer_secret=os.environ["X_API_SECRET"],
        access_token=os.environ["X_ACCESS_TOKEN"],
        access_token_secret=os.environ["X_ACCESS_TOKEN_SECRET"],
    )

    media = api_v1.media_upload(filename=image_path)

    tags = hashtags or ["#名言", "#格言", "#心に響く言葉", "#名言集"]
    text = " ".join(tags[:4])

    # v1.1 APIで投稿（v2の402エラー回避）
    status = api_v1.update_status(status=text, media_ids=[media.media_id])
    tweet_id = status.id_str
    print(f"✅ Xに投稿しました: https://twitter.com/i/web/status/{tweet_id}")
    return tweet_id
