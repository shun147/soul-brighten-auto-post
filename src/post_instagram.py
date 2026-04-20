import os
import time

import requests

GRAPH_API = "https://graph.instagram.com/v19.0"


def post_reel(video_path: str, caption: str) -> str:
    access_token = os.getenv("INSTAGRAM_ACCESS_TOKEN")
    ig_user_id = os.getenv("INSTAGRAM_BUSINESS_ACCOUNT_ID")

    if not access_token or not ig_user_id:
        raise EnvironmentError(
            "INSTAGRAM_ACCESS_TOKEN または INSTAGRAM_BUSINESS_ACCOUNT_ID が設定されていません。"
            "README.md の Instagram 設定手順を確認してください。"
        )

    # Step 1: アップロードセッション開始
    init = requests.post(
        f"{GRAPH_API}/{ig_user_id}/media",
        data={
            "media_type": "REELS",
            "upload_type": "resumable",
            "caption": caption,
            "share_to_feed": "true",
            "access_token": access_token,
        },
    )
    init.raise_for_status()
    result = init.json()

    creation_id = result.get("id")
    upload_url = result.get("uri")
    if not upload_url:
        raise RuntimeError(f"アップロードURLの取得に失敗しました: {result}")

    # Step 2: 動画ファイルをアップロード
    file_size = os.path.getsize(video_path)
    with open(video_path, "rb") as f:
        upload = requests.post(
            upload_url,
            headers={
                "Authorization": f"OAuth {access_token}",
                "offset": "0",
                "file_size": str(file_size),
            },
            data=f,
        )
    upload.raise_for_status()

    # Step 3: 処理完了待ち（最大5分）
    print("⏳ Instagramで動画を処理中...")
    for _ in range(30):
        time.sleep(10)
        status_resp = requests.get(
            f"{GRAPH_API}/{creation_id}",
            params={"fields": "status_code", "access_token": access_token},
        )
        status = status_resp.json().get("status_code", "")
        print(f"  ステータス: {status}")
        if status == "FINISHED":
            break
        elif status == "ERROR":
            raise RuntimeError("Instagramでの動画処理に失敗しました。動画フォーマット（MP4, 9:16, 30秒）を確認してください。")

    # Step 4: 公開
    pub = requests.post(
        f"{GRAPH_API}/{ig_user_id}/media_publish",
        data={"creation_id": creation_id, "access_token": access_token},
    )
    pub.raise_for_status()
    media_id = pub.json().get("id")
    print(f"✅ Instagramに投稿しました: media_id={media_id}")
    return media_id
