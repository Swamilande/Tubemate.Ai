from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload
from google.auth.transport.requests import Request
import os, pickle

def upload_to_youtube(video_path: str, title: str, description: str, video_id: int) -> str:
    logger.info(f"📤 Uploading video {video_id} to YouTube...")
    update_progress(video_id, 96, "uploading", "Uploading to YouTube...")

    SCOPES = ["https://www.googleapis.com/auth/youtube.upload"]
    creds = None

    # Token cache
    token_path = os.path.join(os.path.dirname(__file__), "token.pickle")

    if os.path.exists(token_path):
        with open(token_path, "rb") as token:
            creds = pickle.load(token)

    # Authenticate if no token or invalid
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file(
                os.path.join(os.path.dirname(__file__), "client_secrets.json"), SCOPES
            )
            creds = flow.run_local_server(port=8081)
        with open(token_path, "wb") as token:
            pickle.dump(creds, token)

    youtube = build("youtube", "v3", credentials=creds)

    request = youtube.videos().insert(
        part="snippet,status",
        body={
            "snippet": {
                "title": title,
                "description": description,
                "categoryId": "22"
            },
            "status": {"privacyStatus": "public"}
        },
        media_body=MediaFileUpload(video_path, chunksize=-1, resumable=True)
    )

    response = request.execute()
    video_url = f"https://www.youtube.com/watch?v={response['id']}"

    update_progress(video_id, 100, "complete", "Upload complete!")
    logger.info(f"✅ Uploaded successfully: {video_url}")
    return video_url
