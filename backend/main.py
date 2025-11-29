# # # ===============================================================
# # # 🎬 YouTube Automation - Enhanced Production Backend
# # # Author: Swami Lande (Enhanced)
# # # Description: Production-level YouTube generator with progress tracking
# # # ===============================================================

# # import os
# # import base64
# # import sqlite3
# # import logging
# # import asyncio
# # from datetime import datetime
# # from typing import List, Optional, Dict
# # from fastapi import FastAPI, HTTPException, BackgroundTasks
# # from fastapi.middleware.cors import CORSMiddleware
# # from fastapi.responses import FileResponse, StreamingResponse
# # from pydantic import BaseModel
# # from openai import OpenAI
# # from moviepy.editor import ImageClip, AudioFileClip, concatenate_videoclips
# # from googleapiclient.discovery import build
# # from googleapiclient.http import MediaFileUpload
# # from google_auth_oauthlib.flow import InstalledAppFlow
# # from google.auth.transport.requests import Request
# # from google.oauth2.credentials import Credentials
# # from dotenv import load_dotenv
# # import json
# # from fastapi.middleware.cors import CORSMiddleware

# # app = FastAPI(title="AI YouTube Automation API", version="2.0")

# # app.add_middleware(
# #     CORSMiddleware,
# #     allow_origins=["*"],  # Update with your frontend URL in production
# #     allow_credentials=True,
# #     allow_methods=["*"],
# #     allow_headers=["*"],
# # )


# # # ===============================================================
# # # 🔧 CONFIG + SETUP
# # # ===============================================================
# # load_dotenv()

# # OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
# # YOUTUBE_API_KEY = os.getenv("YOUTUBE_API_KEY")

# # BASE_DIR = "storage"
# # AUDIO_DIR = os.path.join(BASE_DIR, "audio")
# # IMAGE_DIR = os.path.join(BASE_DIR, "images")
# # VIDEO_DIR = os.path.join(BASE_DIR, "videos")
# # LOG_DIR = os.path.join(BASE_DIR, "logs")
# # DB_PATH = os.path.join(BASE_DIR, "data.db")

# # for d in [AUDIO_DIR, IMAGE_DIR, VIDEO_DIR, LOG_DIR]:
# #     os.makedirs(d, exist_ok=True)

# # # ===============================================================
# # # 🧱 DATABASE SETUP (SQLite)
# # # ===============================================================
# # conn = sqlite3.connect(DB_PATH, check_same_thread=False)
# # cursor = conn.cursor()
# # cursor.execute("""
# # CREATE TABLE IF NOT EXISTS videos (
# #     id INTEGER PRIMARY KEY AUTOINCREMENT,
# #     prompt TEXT,
# #     style TEXT,
# #     duration INTEGER,
# #     voice TEXT,
# #     video_path TEXT,
# #     youtube_url TEXT,
# #     status TEXT DEFAULT 'processing',
# #     progress INTEGER DEFAULT 0,
# #     error TEXT,
# #     created_at TEXT
# # )
# # """)
# # conn.commit()

# # # ===============================================================
# # # 🧰 LOGGER
# # # ===============================================================
# # log_file = os.path.join(LOG_DIR, f"app_{datetime.now().strftime('%Y%m%d')}.log")
# # logging.basicConfig(
# #     filename=log_file, 
# #     level=logging.INFO, 
# #     format="%(asctime)s [%(levelname)s] %(message)s"
# # )
# # logger = logging.getLogger(__name__)

# # # ===============================================================
# # # 📊 PROGRESS TRACKING
# # # ===============================================================
# # progress_store: Dict[int, Dict] = {}

# # def update_progress(video_id: int, progress: int, status: str, message: str = ""):
# #     """Update progress in memory and database"""
# #     progress_store[video_id] = {
# #         "progress": progress,
# #         "status": status,
# #         "message": message,
# #         "timestamp": datetime.now().isoformat()
# #     }
# #     cursor.execute(
# #         "UPDATE videos SET progress = ?, status = ? WHERE id = ?",
# #         (progress, status, video_id)
# #     )
# #     conn.commit()
# #     logger.info(f"Video {video_id}: {progress}% - {status} - {message}")

# # # ===============================================================
# # # 🧠 CORE - SCRIPT GENERATION
# # # ===============================================================
# # client = OpenAI(api_key=OPENAI_API_KEY)

# # def generate_script(prompt: str, style: str, duration: int, video_id: int) -> str:
# #     logger.info(f"Generating script for video {video_id}: {prompt}")
# #     update_progress(video_id, 10, "generating_script", "Creating script from your prompt...")
    
# #     full_prompt = f"""Create a YouTube script about '{prompt}'. 
# # Duration: approximately {duration} seconds. 
# # Style: {style}. 
# # Format: Split into 3-5 short scenes, each scene separated by double newlines.
# # Each scene should be 1-2 sentences that work well for text-to-speech and image generation."""
    
# #     try:
# #         res = client.chat.completions.create(
# #             model="gpt-4o-mini",
# #             messages=[{"role": "user", "content": full_prompt}],
# #             temperature=0.7
# #         )
# #         script = res.choices[0].message.content.strip()
# #         update_progress(video_id, 20, "script_complete", "Script generated successfully!")
# #         logger.info("✅ Script generated successfully.")
# #         return script
# #     except Exception as e:
# #         logger.error(f"Script generation failed: {str(e)}")
# #         raise

# # # ===============================================================
# # # 🔊 AUDIO + IMAGE GENERATION
# # # ===============================================================
# # def generate_audio_and_images(script: str, voice: str, video_id: int):
# #     logger.info(f"🎙 Generating audio + images for video {video_id}...")
# #     update_progress(video_id, 25, "generating_media", "Creating audio and visuals...")
    
# #     scenes = [s.strip() for s in script.split("\n\n") if s.strip()]
# #     audio_files, image_files = [], []
# #     total_scenes = len(scenes)

# #     for i, scene in enumerate(scenes):
# #         scene_progress = 25 + int((i / total_scenes) * 40)  # 25% to 65%
        
# #         # Audio Generation
# #         try:
# #             audio_path = os.path.join(AUDIO_DIR, f"video_{video_id}_scene_{i}.mp3")
# #             update_progress(
# #                 video_id, 
# #                 scene_progress, 
# #                 "generating_media", 
# #                 f"Generating audio for scene {i+1}/{total_scenes}..."
# #             )
            
# #             with client.audio.speech.with_streaming_response.create(
# #                 model="tts-1",
# #                 voice=voice,
# #                 input=scene
# #             ) as resp:
# #                 resp.stream_to_file(audio_path)
# #             audio_files.append(audio_path)
# #             logger.info(f"✅ Audio for scene {i+1} generated")
# #         except Exception as e:
# #             logger.error(f"Audio generation failed for scene {i}: {str(e)}")
# #             raise

# #         # Image Generation
# #         try:
# #             image_path = os.path.join(IMAGE_DIR, f"video_{video_id}_scene_{i}.png")
# #             update_progress(
# #                 video_id, 
# #                 scene_progress + 2, 
# #                 "generating_media", 
# #                 f"Generating image for scene {i+1}/{total_scenes}..."
# #             )
            
# #             image_prompt = f"High quality, cinematic image representing: {scene}"
# #             image = client.images.generate(
# #                 model="dall-e-3",
# #                 prompt=image_prompt,
# #                 size="1792x1024",
# #                 quality="standard",
# #                 n=1
# #             )
            
# #             img_url = image.data[0].url
# #             import requests
# #             img_data = requests.get(img_url).content
            
# #             with open(image_path, "wb") as f:
# #                 f.write(img_data)
# #             image_files.append(image_path)
# #             logger.info(f"✅ Image for scene {i+1} generated")
# #         except Exception as e:
# #             logger.error(f"Image generation failed for scene {i}: {str(e)}")
# #             raise

# #     update_progress(video_id, 65, "media_complete", "All audio and images ready!")
# #     return audio_files, image_files

# # # ===============================================================
# # # 🎬 VIDEO CREATION
# # # ===============================================================
# # def create_video(audio_files: List[str], image_files: List[str], video_id: int) -> str:
# #     logger.info(f"🎞 Creating final video for video {video_id}...")
# #     update_progress(video_id, 70, "assembling_video", "Assembling video from scenes...")
    
# #     try:
# #         clips = []
# #         for i, (audio, image) in enumerate(zip(audio_files, image_files)):
# #             audio_clip = AudioFileClip(audio)
# #             img_clip = ImageClip(image).set_duration(audio_clip.duration).set_audio(audio_clip)
# #             clips.append(img_clip.crossfadein(0.3))
            
# #             clip_progress = 70 + int((i / len(audio_files)) * 20)
# #             update_progress(
# #                 video_id, 
# #                 clip_progress, 
# #                 "assembling_video", 
# #                 f"Processing clip {i+1}/{len(audio_files)}..."
# #             )

# #         final_video = concatenate_videoclips(clips, method="compose")
# #         output_path = os.path.join(VIDEO_DIR, f"video_{video_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.mp4")
        
# #         update_progress(video_id, 85, "rendering_video", "Rendering final video...")
# #         final_video.write_videofile(output_path, fps=24, threads=4, codec='libx264', audio_codec='aac')
        
# #         # Cleanup clips
# #         for clip in clips:
# #             clip.close()
# #         final_video.close()
        
# #         update_progress(video_id, 95, "video_complete", "Video created successfully!")
# #         logger.info(f"✅ Video saved: {output_path}")
# #         return output_path
# #     except Exception as e:
# #         logger.error(f"Video creation failed: {str(e)}")
# #         raise

# # # ===============================================================
# # # 📤 UPLOAD TO YOUTUBE (OAuth2)
# # # ===============================================================
# # def upload_to_youtube(video_path: str, title: str, description: str, video_id: int) -> str:
# #     logger.info(f"📤 Uploading video {video_id} to YouTube via OAuth2...")
# #     update_progress(video_id, 96, "uploading", "Uploading to YouTube...")

# #     try:
# #         SCOPES = ["https://www.googleapis.com/auth/youtube.upload"]
# #         creds = None

# #         # Token file stores the user's access and refresh tokens
# #         if os.path.exists("token.json"):
# #             creds = Credentials.from_authorized_user_file("token.json", SCOPES)

# #         # If no valid credentials, do OAuth flow
# #         if not creds or not creds.valid:
# #             if creds and creds.expired and creds.refresh_token:
# #                 creds.refresh(Request())
# #             else:
# #                 flow = InstalledAppFlow.from_client_secrets_file(
# #                     os.getenv("GOOGLE_CREDENTIALS", "client_secrets.json"), SCOPES
# #                 )
# #                 creds = flow.run_local_server(port=8080, prompt="consent")
# #             # Save credentials for next runs
# #             with open("token.json", "w") as token:
# #                 token.write(creds.to_json())

# #         youtube = build("youtube", "v3", credentials=creds)

# #         request = youtube.videos().insert(
# #             part="snippet,status",
# #             body={
# #                 "snippet": {
# #                     "title": title,
# #                     "description": description,
# #                     "categoryId": "22"  # People & Blogs
# #                 },
# #                 "status": {"privacyStatus": "public"},
# #             },
# #             media_body=MediaFileUpload(video_path, chunksize=-1, resumable=True)
# #         )

# #         response = request.execute()
# #         video_url = f"https://www.youtube.com/watch?v={response['id']}"
# #         update_progress(video_id, 100, "complete", "Upload complete!")
# #         logger.info(f"✅ Uploaded successfully: {video_url}")
# #         return video_url

# #     except Exception as e:
# #         logger.error(f"YouTube upload failed: {str(e)}")
# #         update_progress(video_id, 95, "upload_failed", f"Upload failed: {str(e)}")
# #         raise

# # # ===============================================================
# # # 🗃 DATABASE FUNCTIONS
# # # ===============================================================
# # def save_video_data(prompt, style, duration, voice, video_path=None, youtube_url=None):
# #     cursor.execute("""
# #     INSERT INTO videos (prompt, style, duration, voice, video_path, youtube_url, created_at, status)
# #     VALUES (?, ?, ?, ?, ?, ?, ?, ?)
# #     """, (prompt, style, duration, voice, video_path, youtube_url, datetime.now().isoformat(), "pending"))
# #     conn.commit()
# #     return cursor.lastrowid

# # def update_video_record(video_id: int, video_path: str = None, youtube_url: str = None, 
# #                        status: str = None, error: str = None):
# #     fields = []
# #     values = []
# #     if video_path:
# #         fields.append("video_path = ?")
# #         values.append(video_path)
# #     if youtube_url:
# #         fields.append("youtube_url = ?")
# #         values.append(youtube_url)
# #     if status:
# #         fields.append("status = ?")
# #         values.append(status)
# #     if error:
# #         fields.append("error = ?")
# #         values.append(error)
    
# #     if fields:
# #         values.append(video_id)
# #         cursor.execute(f"UPDATE videos SET {', '.join(fields)} WHERE id = ?", values)
# #         conn.commit()

# # # ===============================================================
# # # 🎯 BACKGROUND VIDEO GENERATION
# # # ===============================================================
# # async def generate_video_task(video_id: int, req: dict):
# #     """Background task for video generation"""
# #     try:
# #         script = generate_script(req["prompt"], req["style"], req["duration"], video_id)
# #         audio_files, image_files = generate_audio_and_images(script, req["voice"], video_id)
# #         video_path = create_video(audio_files, image_files, video_id)
        
# #         youtube_url = None
# #         if req.get("upload"):
# #             youtube_url = upload_to_youtube(
# #                 video_path, 
# #                 req["prompt"], 
# #                 f"Video about {req['prompt']}", 
# #                 video_id
# #             )
        
# #         update_video_record(video_id, video_path=video_path, youtube_url=youtube_url, status="complete")
# #         update_progress(video_id, 100, "complete", "Video generation complete!")
        
# #     except Exception as e:
# #         error_msg = str(e)
# #         logger.error(f"Video generation failed for {video_id}: {error_msg}")
# #         update_video_record(video_id, status="failed", error=error_msg)
# #         update_progress(video_id, 0, "failed", f"Error: {error_msg}")

# # # ===============================================================
# # # 🚀 FASTAPI SETUP
# # # ===============================================================
# # app = FastAPI(title="AI YouTube Automation API", version="2.0")

# # # Enable CORS for frontend
# # app.add_middleware(
# #     CORSMiddleware,
# #     allow_origins=["*"],  # Update with your frontend URL in production
# #     allow_credentials=True,
# #     allow_methods=["*"],
# #     allow_headers=["*"],
# # )

# # class VideoRequest(BaseModel):
# #     prompt: str
# #     style: str = "informative"
# #     duration: int = 60
# #     voice: str = "alloy"
# #     upload: bool = False

# # @app.post("/generate/")
# # async def generate_video(req: VideoRequest, background_tasks: BackgroundTasks):
# #     """Start video generation in background"""
# #     try:
# #         video_id = save_video_data(req.prompt, req.style, req.duration, req.voice)
# #         background_tasks.add_task(
# #             generate_video_task, 
# #             video_id, 
# #             req.dict()
# #         )
# #         return {
# #             "video_id": video_id,
# #             "status": "processing",
# #             "message": "Video generation started"
# #         }
# #     except Exception as e:
# #         logger.error(f"Failed to start video generation: {str(e)}")
# #         raise HTTPException(status_code=500, detail=str(e))

# # @app.get("/progress/{video_id}")
# # def get_progress(video_id: int):
# #     """Get current progress of video generation"""
# #     if video_id in progress_store:
# #         return progress_store[video_id]
    
# #     # Check database
# #     cursor.execute("SELECT status, progress FROM videos WHERE id = ?", (video_id,))
# #     row = cursor.fetchone()
# #     if row:
# #         return {"status": row[0], "progress": row[1]}
    
# #     raise HTTPException(status_code=404, detail="Video not found")

# # @app.get("/videos/")
# # def list_videos():
# #     """List all generated videos"""
# #     cursor.execute("SELECT * FROM videos ORDER BY id DESC")
# #     rows = cursor.fetchall()
# #     return [{
# #         "id": r[0], 
# #         "prompt": r[1], 
# #         "style": r[2], 
# #         "duration": r[3], 
# #         "voice": r[4],
# #         "video_path": r[5], 
# #         "youtube_url": r[6],
# #         "status": r[7],
# #         "progress": r[8],
# #         "error": r[9],
# #         "created_at": r[10]
# #     } for r in rows]

# # @app.get("/video/{video_id}")
# # def get_video_details(video_id: int):
# #     """Get details of a specific video"""
# #     cursor.execute("SELECT * FROM videos WHERE id = ?", (video_id,))
# #     row = cursor.fetchone()
# #     if not row:
# #         raise HTTPException(status_code=404, detail="Video not found")
    
# #     return {
# #         "id": row[0], 
# #         "prompt": row[1], 
# #         "style": row[2], 
# #         "duration": row[3], 
# #         "voice": row[4],
# #         "video_path": row[5], 
# #         "youtube_url": row[6],
# #         "status": row[7],
# #         "progress": row[8],
# #         "error": row[9],
# #         "created_at": row[10]
# #     }

# # @app.get("/download/{video_id}")
# # def download_video(video_id: int):
# #     """Download generated video file"""
# #     cursor.execute("SELECT video_path FROM videos WHERE id = ?", (video_id,))
# #     row = cursor.fetchone()
# #     if not row or not row[0]:
# #         raise HTTPException(status_code=404, detail="Video not found or not yet generated")
    
# #     video_path = row[0]
# #     if not os.path.exists(video_path):
# #         raise HTTPException(status_code=404, detail="Video file not found")
    
# #     return FileResponse(
# #         video_path, 
# #         media_type="video/mp4",
# #         filename=f"video_{video_id}.mp4"
# #     )

# # @app.delete("/video/{video_id}")
# # def delete_video(video_id: int):
# #     """Delete video and associated files"""
# #     cursor.execute("SELECT video_path FROM videos WHERE id = ?", (video_id,))
# #     row = cursor.fetchone()
# #     if not row:
# #         raise HTTPException(status_code=404, detail="Video not found")
    
# #     # Delete files
# #     if row[0] and os.path.exists(row[0]):
# #         os.remove(row[0])
    
# #     # Delete from database
# #     cursor.execute("DELETE FROM videos WHERE id = ?", (video_id,))
# #     conn.commit()
    
# #     # Remove from progress store
# #     if video_id in progress_store:
# #         del progress_store[video_id]
    
# #     return {"message": "Video deleted successfully"}

# # @app.get("/")
# # def home():
# #     return {
# #         "status": "✅ YouTube Automation API v2.0",
# #         "endpoints": {
# #             "POST /generate/": "Start video generation",
# #             "GET /progress/{video_id}": "Check generation progress",
# #             "GET /videos/": "List all videos",
# #             "GET /video/{video_id}": "Get video details",
# #             "GET /download/{video_id}": "Download video file",
# #             "DELETE /video/{video_id}": "Delete video"
# #         }
# #     }

# # # ===============================================================
# # # 🏁 STARTUP
# # # ===============================================================
# # if __name__ == "__main__":
# #     import uvicorn
# #     uvicorn.run(app, host="0.0.0.0", port=8000)

# # ===============================================================
# # 🎬 YouTube Automation - Enhanced Production Backend
# # Author: Swami Lande (Enhanced)
# # Description: Production-level YouTube generator with progress tracking
# # ===============================================================

# import os
# import base64
# import sqlite3
# import logging
# import asyncio
# from datetime import datetime
# from typing import List, Optional, Dict
# from fastapi import FastAPI, HTTPException, BackgroundTasks
# from fastapi.middleware.cors import CORSMiddleware
# from fastapi.responses import FileResponse, StreamingResponse
# from pydantic import BaseModel
# from openai import OpenAI
# from moviepy.editor import ImageClip, AudioFileClip, concatenate_videoclips

# from googleapiclient.discovery import build
# from googleapiclient.http import MediaFileUpload
# from google_auth_oauthlib.flow import InstalledAppFlow
# from google.auth.transport.requests import Request
# from google.oauth2.credentials import Credentials
# from dotenv import load_dotenv
# import json
# from PIL import Image
# if not hasattr(Image, "ANTIALIAS"):
#     Image.ANTIALIAS = Image.Resampling.LANCZOS


# # ===============================================================
# # 🔧 CONFIG + SETUP
# # ===============================================================
# load_dotenv()

# OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
# YOUTUBE_API_KEY = os.getenv("YOUTUBE_API_KEY")

# BASE_DIR = "storage"
# AUDIO_DIR = os.path.join(BASE_DIR, "audio")
# IMAGE_DIR = os.path.join(BASE_DIR, "images")
# VIDEO_DIR = os.path.join(BASE_DIR, "videos")
# LOG_DIR = os.path.join(BASE_DIR, "logs")
# DB_PATH = os.path.join(BASE_DIR, "data.db")

# for d in [AUDIO_DIR, IMAGE_DIR, VIDEO_DIR, LOG_DIR]:
#     os.makedirs(d, exist_ok=True)

# # ===============================================================
# # 🧱 DATABASE SETUP (SQLite)
# # ===============================================================
# conn = sqlite3.connect(DB_PATH, check_same_thread=False)
# cursor = conn.cursor()
# cursor.execute("""
# CREATE TABLE IF NOT EXISTS videos (
#     id INTEGER PRIMARY KEY AUTOINCREMENT,
#     prompt TEXT,
#     style TEXT,
#     duration INTEGER,
#     voice TEXT,
#     video_path TEXT,
#     youtube_url TEXT,
#     status TEXT DEFAULT 'processing',
#     progress INTEGER DEFAULT 0,
#     error TEXT,
#     created_at TEXT
# )
# """)
# conn.commit()

# # ===============================================================
# # 🧰 LOGGER
# # ===============================================================
# log_file = os.path.join(LOG_DIR, f"app_{datetime.now().strftime('%Y%m%d')}.log")
# logging.basicConfig(
#     filename=log_file, 
#     level=logging.INFO, 
#     format="%(asctime)s [%(levelname)s] %(message)s"
# )
# logger = logging.getLogger(__name__)

# # ===============================================================
# # 📊 PROGRESS TRACKING
# # ===============================================================
# progress_store: Dict[int, Dict] = {}

# def update_progress(video_id: int, progress: int, status: str, message: str = ""):
#     """Update progress in memory and database"""
#     progress_store[video_id] = {
#         "progress": progress,
#         "status": status,
#         "message": message,
#         "timestamp": datetime.now().isoformat()
#     }
#     cursor.execute(
#         "UPDATE videos SET progress = ?, status = ? WHERE id = ?",
#         (progress, status, video_id)
#     )
#     conn.commit()
#     logger.info(f"Video {video_id}: {progress}% - {status} - {message}")

# # ===============================================================
# # 🧠 CORE - SCRIPT GENERATION
# # ===============================================================
# client = OpenAI(api_key=OPENAI_API_KEY)

# def generate_script(prompt: str, style: str, duration: int, video_id: int) -> str:
#     logger.info(f"Generating script for video {video_id}: {prompt}")
#     update_progress(video_id, 10, "generating_script", "Creating script from your prompt...")
    
#     full_prompt = f"""Create a YouTube script about '{prompt}'. 
# Duration: approximately {duration} seconds. 
# Style: {style}. 
# Format: Split into 3-5 short scenes, each scene separated by double newlines.
# Each scene should be 1-2 sentences that work well for text-to-speech and image generation."""
    
#     try:
#         res = client.chat.completions.create(
#             model="gpt-4o-mini",
#             messages=[{"role": "user", "content": full_prompt}],
#             temperature=0.7
#         )
#         script = res.choices[0].message.content.strip()
#         update_progress(video_id, 20, "script_complete", "Script generated successfully!")
#         logger.info("✅ Script generated successfully.")
#         return script
#     except Exception as e:
#         logger.error(f"Script generation failed: {str(e)}")
#         raise

# # ===============================================================
# # 🔊 AUDIO + IMAGE GENERATION
# # ===============================================================
# def generate_audio_and_images(script: str, voice: str, video_id: int):
#     logger.info(f"🎙 Generating audio + images for video {video_id}...")
#     update_progress(video_id, 25, "generating_media", "Creating audio and visuals...")

#     scenes = [s.strip() for s in script.split("\n\n") if s.strip()]
#     audio_files, image_files = [], []
#     total_scenes = len(scenes)

#     import requests

#     for i, scene in enumerate(scenes):

#         # --- AUDIO ---
#         try:
#             audio_path = os.path.join(AUDIO_DIR, f"video_{video_id}_scene_{i}.mp3")
#             update_progress(video_id, 25 + i*5, "generating_media", f"Generating audio {i+1}/{total_scenes}...")

#             with client.audio.speech.with_streaming_response.create(
#                 model="tts-1-hd",
#                 voice=voice,
#                 input=scene
#             ) as resp:
#                 resp.stream_to_file(audio_path)

#             audio_files.append(audio_path)
#             logger.info(f"Audio {i+1} completed")

#         except Exception as e:
#             logger.error(f"❌ Audio generation failed: {str(e)}")
#             raise

#         # --- IMAGE ---
#         try:
#             image_path = os.path.join(IMAGE_DIR, f"video_{video_id}_scene_{i}.png")
#             update_progress(video_id, 40 + i*5, "generating_media", f"Generating image {i+1}/{total_scenes}...")

#             img = client.images.generate(
#                 model="dall-e-3",
#                 prompt=f"Cinematic scene: {scene}",
#                 size="1024x1024",
#                 quality="standard",
#                 n=1
#             )

#             img_url = img.data[0].url
#             img_data = requests.get(img_url).content

#             with open(image_path, "wb") as f:
#                 f.write(img_data)

#             image_files.append(image_path)
#             logger.info(f"Image {i+1} completed")

#         except Exception as e:
#             logger.error(f"❌ Image generation failed: {str(e)}")
#             raise

#     update_progress(video_id, 65, "media_complete", "All audio and images ready!")
#     return audio_files, image_files


# # ===============================================================
# # 🎬 VIDEO CREATION
# # ===============================================================
# def create_video(audio_files: List[str], image_files: List[str], video_id: int, duration: int) -> str:
#     """
#     Combine generated audio and image scenes into one final video.
#     Ensures audio is properly attached and total duration matches user input.
#     """
#     logger.info(f"🎞 Creating final video for video {video_id}...")
#     update_progress(video_id, 70, "assembling_video", "Assembling video from scenes...")

#     try:
#         clips = []
#         total_audio_duration = 0.0

#         for i, (audio, image) in enumerate(zip(audio_files, image_files)):
#             # Load audio and image
#             audio_clip = AudioFileClip(audio)
#             img_clip = (
#                 ImageClip(image)
#                 .set_duration(audio_clip.duration)
#                 .set_audio(audio_clip)
#                 .fadein(0.3)
#                 .fadeout(0.3)
#             )

#             total_audio_duration += audio_clip.duration
#             clips.append(img_clip)

#             update_progress(
#                 video_id,
#                 70 + int((i / len(audio_files)) * 15),
#                 "assembling_video",
#                 f"Scene {i+1}/{len(audio_files)} ready..."
#             )

#         # ✂️ Scale durations if video exceeds desired duration
#         if duration:
#           actual_duration = sum(c.duration for c in clips)
#           scale = duration / actual_duration
#           for i, clip in enumerate(clips):
#               clips[i] = clip.set_duration(clip.duration * scale)
#           logger.info(f"🎯 Adjusted total length to ~{duration}s")

#         # Combine clips into one video
#         final_video = concatenate_videoclips(clips, method="compose")

#         # Resize for faster encoding
#         final_video = final_video.resize(width=720)

#         output_path = os.path.join(
#             VIDEO_DIR,
#             f"video_{video_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.mp4"
#         )

#         update_progress(video_id, 90, "rendering_video", "Rendering final video...")

#         final_video.write_videofile(
#             output_path,
#             fps=24,
#             codec="libx264",
#             audio_codec="aac",
#             threads=4,
#             temp_audiofile=os.path.join(VIDEO_DIR, f"temp_audio_{video_id}.m4a"),
#             remove_temp=True
#         )

#         # Cleanup
#         for clip in clips:
#             clip.close()
#         final_video.close()

#         update_progress(video_id, 98, "video_complete", "Video created successfully!")
#         logger.info(f"✅ Video saved: {output_path}")
#         return output_path

#     except Exception as e:
#         logger.error(f"❌ Video creation failed: {str(e)}")
#         update_progress(video_id, 0, "failed", f"Video assembly failed: {str(e)}")
#         raise


# # ===============================================================
# # 📤 UPLOAD TO YOUTUBE (OAuth2)
# # ===============================================================
# def upload_to_youtube(video_path: str, title: str, description: str, video_id: int) -> str:
#     logger.info(f"📤 Uploading video {video_id} to YouTube...")
#     update_progress(video_id, 96, "uploading", "Uploading to YouTube...")

#     SCOPES = ["https://www.googleapis.com/auth/youtube.upload"]
#     creds = None
#     token_path = os.path.join(os.path.dirname(__file__), "token.json")

#     try:
#         # Load existing token if present
#         if os.path.exists(token_path):
#             creds = Credentials.from_authorized_user_file(token_path, SCOPES)

#         # If no valid creds, start new OAuth flow
#         if not creds or not creds.valid:
#             if creds and creds.expired and creds.refresh_token:
#                 creds.refresh(Request())
#             else:
#                 flow = InstalledAppFlow.from_client_secrets_file(
#                     os.path.join(os.path.dirname(__file__), "client_secrets.json"),
#                     SCOPES
#                 )
#                 creds = flow.run_local_server(port=8081)
#             with open(token_path, "w") as token:
#                 token.write(creds.to_json())

#         youtube = build("youtube", "v3", credentials=creds)

#         # Upload the file
#         request = youtube.videos().insert(
#             part="snippet,status",
#             body={
#                 "snippet": {
#                     "title": title,
#                     "description": description,
#                     "categoryId": "22"
#                 },
#                 "status": {"privacyStatus": "public"}
#             },
#             media_body=MediaFileUpload(video_path, chunksize=-1, resumable=True)
#         )

#         response = request.execute()
#         video_url = f"https://www.youtube.com/watch?v={response['id']}"

#         update_progress(video_id, 100, "complete", "Upload complete!")
#         logger.info(f"✅ Uploaded successfully: {video_url}")
#         return video_url

#     except Exception as e:
#         logger.error(f"❌ YouTube upload failed: {str(e)}")
#         update_progress(video_id, 95, "upload_failed", f"Upload failed: {str(e)}")
#         return None


# # ===============================================================
# # 🗃 DATABASE FUNCTIONS
# # ===============================================================
# def save_video_data(prompt, style, duration, voice, video_path=None, youtube_url=None):
#     cursor.execute("""
#     INSERT INTO videos (prompt, style, duration, voice, video_path, youtube_url, created_at, status)
#     VALUES (?, ?, ?, ?, ?, ?, ?, ?)
#     """, (prompt, style, duration, voice, video_path, youtube_url, datetime.now().isoformat(), "pending"))
#     conn.commit()
#     return cursor.lastrowid

# def update_video_record(video_id: int, video_path: str = None, youtube_url: str = None, 
#                        status: str = None, error: str = None):
#     fields = []
#     values = []
#     if video_path:
#         fields.append("video_path = ?")
#         values.append(video_path)
#     if youtube_url:
#         fields.append("youtube_url = ?")
#         values.append(youtube_url)
#     if status:
#         fields.append("status = ?")
#         values.append(status)
#     if error:
#         fields.append("error = ?")
#         values.append(error)
    
#     if fields:
#         values.append(video_id)
#         cursor.execute(f"UPDATE videos SET {', '.join(fields)} WHERE id = ?", values)
#         conn.commit()

# # ===============================================================
# # 🎯 BACKGROUND VIDEO GENERATION
# # ===============================================================
# async def generate_video_task(video_id: int, req: dict):
#     """Background task for video generation"""
#     try:
#         script = generate_script(req["prompt"], req["style"], req["duration"], video_id)
#         audio_files, image_files = generate_audio_and_images(script, req["voice"], video_id)
#         video_path = create_video(audio_files, image_files, video_id, req["duration"])

#         youtube_url = None
#         if req.get("upload"):
#             youtube_url = upload_to_youtube(
#                 video_path, 
#                 req["prompt"], 
#                 f"Video about {req['prompt']}",
#                 video_id
#             )

#         # 🔥 Store YouTube link + video path for frontend access
#         progress_store[video_id]["youtube_url"] = youtube_url
#         progress_store[video_id]["video_path"] = video_path

#         # 🔥 Save in database
#         update_video_record(
#             video_id, 
#             video_path=video_path, 
#             youtube_url=youtube_url, 
#             status="complete"
#         )

#         update_progress(video_id, 100, "complete", "Video generation complete!")

#     except Exception as e:
#         error_msg = str(e)
#         logger.error(f"Video generation failed for {video_id}: {error_msg}")
#         update_video_record(video_id, status="failed", error=error_msg)
#         update_progress(video_id, 0, "failed", f"Error: {error_msg}")
# # ===============================================================
# # 🚀 FASTAPI SETUP
# # ===============================================================
# app = FastAPI(title="AI YouTube Automation API", version="2.0")

# # Enable CORS for frontend
# app.add_middleware(
#     CORSMiddleware,
#     allow_origins=["*"],  # Update with your frontend URL in production
#     allow_credentials=True,
#     allow_methods=["*"],
#     allow_headers=["*"],
# )

# class VideoRequest(BaseModel):
#     prompt: str
#     style: str = "informative"
#     duration: int = 60
#     voice: str = "alloy"
#     upload: bool = False

# @app.post("/generate/")
# async def generate_video(req: VideoRequest):
#     """Start video generation asynchronously"""
#     try:
#         video_id = save_video_data(req.prompt, req.style, req.duration, req.voice)

#         # 🚀 IMPORTANT: Launch async task properly
#         asyncio.create_task(generate_video_task(video_id, req.dict()))

#         return {
#             "video_id": video_id,
#             "status": "processing",
#             "message": "Video generation started"
#         }

#     except Exception as e:
#         logger.error(f"Failed to start video generation: {str(e)}")
#         raise HTTPException(status_code=500, detail=str(e))

# @app.get("/progress/{video_id}")
# def get_progress(video_id: int):
#     """Get current progress of video generation"""
#     if video_id in progress_store:
#         return progress_store[video_id]
    
#     # Check database
#     cursor.execute("SELECT status, progress FROM videos WHERE id = ?", (video_id,))
#     row = cursor.fetchone()
#     if row:
#         return {"status": row[0], "progress": row[1]}
    
#     raise HTTPException(status_code=404, detail="Video not found")

# @app.get("/videos/")
# def list_videos():
#     """List all generated videos"""
#     cursor.execute("SELECT * FROM videos ORDER BY id DESC")
#     rows = cursor.fetchall()
#     return [{
#         "id": r[0], 
#         "prompt": r[1], 
#         "style": r[2], 
#         "duration": r[3], 
#         "voice": r[4],
#         "video_path": r[5], 
#         "youtube_url": r[6],
#         "status": r[7],
#         "progress": r[8],
#         "error": r[9],
#         "created_at": r[10]
#     } for r in rows]

# @app.get("/video/{video_id}")
# def get_video_details(video_id: int):
#     """Get details of a specific video"""
#     cursor.execute("SELECT * FROM videos WHERE id = ?", (video_id,))
#     row = cursor.fetchone()
#     if not row:
#         raise HTTPException(status_code=404, detail="Video not found")
    
#     return {
#         "id": row[0], 
#         "prompt": row[1], 
#         "style": row[2], 
#         "duration": row[3], 
#         "voice": row[4],
#         "video_path": row[5], 
#         "youtube_url": row[6],
#         "status": row[7],
#         "progress": row[8],
#         "error": row[9],
#         "created_at": row[10]
#     }

# @app.get("/download/{video_id}")
# def download_video(video_id: int):
#     """Download generated video file"""
#     cursor.execute("SELECT video_path FROM videos WHERE id = ?", (video_id,))
#     row = cursor.fetchone()
#     if not row or not row[0]:
#         raise HTTPException(status_code=404, detail="Video not found or not yet generated")
    
#     video_path = row[0]
#     if not os.path.exists(video_path):
#         raise HTTPException(status_code=404, detail="Video file not found")
    
#     return FileResponse(
#         video_path, 
#         media_type="video/mp4",
#         filename=f"video_{video_id}.mp4"
#     )

# @app.delete("/video/{video_id}")
# def delete_video(video_id: int):
#     """Delete video and associated files"""
#     cursor.execute("SELECT video_path FROM videos WHERE id = ?", (video_id,))
#     row = cursor.fetchone()
#     if not row:
#         raise HTTPException(status_code=404, detail="Video not found")
    
#     # Delete files
#     if row[0] and os.path.exists(row[0]):
#         os.remove(row[0])
    
#     # Delete from database
#     cursor.execute("DELETE FROM videos WHERE id = ?", (video_id,))
#     conn.commit()
    
#     # Remove from progress store
#     if video_id in progress_store:
#         del progress_store[video_id]
    
#     return {"message": "Video deleted successfully"}

# @app.get("/")
# def home():
#     return {
#         "status": "✅ YouTube Automation API v2.0",
#         "endpoints": {
#             "POST /generate/": "Start video generation",
#             "GET /progress/{video_id}": "Check generation progress",
#             "GET /videos/": "List all videos",
#             "GET /video/{video_id}": "Get video details",
#             "GET /download/{video_id}": "Download video file",
#             "DELETE /video/{video_id}": "Delete video"
#         }
#     }
# @app.post("/upload/{video_id}")
# def upload_existing_video(video_id: int):
#     """Upload an already generated video to YouTube manually (from frontend)."""
#     try:
#         cursor.execute("SELECT prompt, video_path FROM videos WHERE id = ?", (video_id,))
#         row = cursor.fetchone()

#         if not row:
#             raise HTTPException(status_code=404, detail="Video not found in database")

#         prompt, video_path = row

#         if not video_path or not os.path.exists(video_path):
#             raise HTTPException(status_code=404, detail="Video file missing or not generated yet")

#         logger.info(f"🎬 Uploading video {video_id} to YouTube...")

#         youtube_url = upload_to_youtube(
#             video_path=video_path,
#             title=prompt,
#             description=f"AI-generated video about {prompt}",
#             video_id=video_id
#         )

#         if not youtube_url:
#             raise HTTPException(status_code=500, detail="Upload failed — no URL returned")

#         # save to DB
#         update_video_record(video_id, youtube_url=youtube_url, status="uploaded")

#         # send back to frontend
#         return {
#             "video_id": video_id,
#             "youtube_url": youtube_url,
#             "message": "Uploaded successfully 🎉"
#         }

#     except Exception as e:
#         logger.error(f"Upload failed for video {video_id}: {str(e)}")
#         raise HTTPException(status_code=500, detail=f"Upload failed: {str(e)}")

# # ===============================================================
# # 🏁 STARTUP
# # ===============================================================
# if __name__ == "__main__":
#     import uvicorn
#     uvicorn.run(app, host="0.0.0.0", port=8000)




# main.py
import os
import sqlite3
import logging
import threading
import requests
from datetime import datetime
from typing import List, Dict

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from pydantic import BaseModel

from dotenv import load_dotenv
from openai import OpenAI
from moviepy.editor import ImageClip, AudioFileClip, concatenate_videoclips

from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials

from PIL import Image
if not hasattr(Image, "ANTIALIAS"):
    Image.ANTIALIAS = Image.Resampling.LANCZOS

# ===============================================================
# CONFIG + SETUP
# ===============================================================
load_dotenv()

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
# (You may not need YOUTUBE_API_KEY for OAuth flow, leaving for backwards compat)
YOUTUBE_API_KEY = os.getenv("YOUTUBE_API_KEY")

BASE_DIR = os.getenv("BASE_DIR", "storage")
AUDIO_DIR = os.path.join(BASE_DIR, "audio")
IMAGE_DIR = os.path.join(BASE_DIR, "images")
VIDEO_DIR = os.path.join(BASE_DIR, "videos")
LOG_DIR = os.path.join(BASE_DIR, "logs")
DB_PATH = os.path.join(BASE_DIR, "data.db")

for d in [AUDIO_DIR, IMAGE_DIR, VIDEO_DIR, LOG_DIR]:
    os.makedirs(d, exist_ok=True)

# ===============================================================
# DATABASE (SQLite)
# ===============================================================
conn = sqlite3.connect(DB_PATH, check_same_thread=False)
cursor = conn.cursor()
cursor.execute("""
CREATE TABLE IF NOT EXISTS videos (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    prompt TEXT,
    style TEXT,
    duration INTEGER,
    voice TEXT,
    video_path TEXT,
    youtube_url TEXT,
    status TEXT DEFAULT 'processing',
    progress INTEGER DEFAULT 0,
    error TEXT,
    created_at TEXT
)
""")
conn.commit()

# ===============================================================
# LOGGER
# ===============================================================
log_file = os.path.join(LOG_DIR, f"app_{datetime.now().strftime('%Y%m%d')}.log")
logging.basicConfig(
    filename=log_file,
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s"
)
logger = logging.getLogger(__name__)
# also log to console for development
console_handler = logging.StreamHandler()
console_handler.setLevel(logging.INFO)
logger.addHandler(console_handler)

# ===============================================================
# PROGRESS STORE (memory)
# ===============================================================
progress_store: Dict[int, Dict] = {}

def update_progress(video_id: int, progress: int, status: str, message: str = ""):
    if video_id not in progress_store:
       progress_store[video_id] = {}

    """Update progress in memory and database"""
    progress_store[video_id] = {
        "progress": progress,
        "status": status,
        "message": message,
        "timestamp": datetime.now().isoformat()
    }
    try:
        cursor.execute(
            "UPDATE videos SET progress = ?, status = ? WHERE id = ?",
            (progress, status, video_id)
        )
        conn.commit()
    except Exception as e:
        logger.error(f"Failed to update DB progress for {video_id}: {e}")
    logger.info(f"Video {video_id}: {progress}% - {status} - {message}")

# ===============================================================
# OPENAI CLIENT
# ===============================================================
client = OpenAI(api_key=OPENAI_API_KEY)

# ===============================================================
# CORE: SCRIPT GENERATION
# ===============================================================
def generate_script(prompt: str, style: str, duration: int, video_id: int) -> str:
    logger.info(f"Generating script for video {video_id}: {prompt}")
    update_progress(video_id, 10, "generating_script", "Creating script from your prompt...")
    full_prompt = f"""Create a YouTube script about '{prompt}'. 
Duration: approximately {duration} seconds. 
Style: {style}. 
Format: Split into 3-5 short scenes, each scene separated by double newlines.
Each scene should be 1-2 sentences that work well for text-to-speech and image generation."""
    try:
        res = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[{"role": "user", "content": full_prompt}],
            temperature=0.7
        )
        script = res.choices[0].message.content.strip()
        update_progress(video_id, 20, "script_complete", "Script generated successfully!")
        logger.info(f"Script generated for {video_id}")
        return script
    except Exception as e:
        logger.error(f"Script generation failed for {video_id}: {e}")
        raise

# ===============================================================
# AUDIO + IMAGE GENERATION (SEQUENTIAL SAFE)
# ===============================================================
def generate_audio_and_images(script: str, voice: str, video_id: int):
    logger.info(f"Generating audio + images for video {video_id}...")
    update_progress(video_id, 25, "generating_media", "Creating audio and visuals...")

        # Validate voice
    valid_voices = [
        "nova", "shimmer", "echo", "onyx", 
        "fable", "alloy", "ash", "sage", "coral"
    ]

    if voice not in valid_voices:
        logger.warning(f"Invalid voice '{voice}', defaulting to 'alloy'")
        voice = "alloy"


    scenes = [s.strip() for s in script.split("\n\n") if s.strip()]
    audio_files, image_files = [], []
    total_scenes = len(scenes)

    if total_scenes == 0:
        raise RuntimeError("No scenes generated from script.")

    for i, scene in enumerate(scenes):
        # AUDIO
        try:
            audio_path = os.path.join(AUDIO_DIR, f"video_{video_id}_scene_{i}.mp3")
            update_progress(video_id, 25 + int((i/total_scenes)*20), "generating_media", f"Generating audio {i+1}/{total_scenes}...")
            logger.info(f"[{video_id}] Generating audio for scene {i+1}/{total_scenes}")

            # Using streaming response to file (OpenAI SDK style used earlier)
            with client.audio.speech.with_streaming_response.create(
                model="tts-1-hd",
                voice=voice,
                input=scene
            ) as resp:
                resp.stream_to_file(audio_path)

            audio_files.append(audio_path)
            logger.info(f"[{video_id}] Audio saved: {audio_path}")
        except Exception as e:
            logger.error(f"Audio generation failed for video {video_id}, scene {i}: {e}")
            raise

        # IMAGE
        try:
            image_path = os.path.join(IMAGE_DIR, f"video_{video_id}_scene_{i}.png")
            update_progress(video_id, 40 + int((i/total_scenes)*20), "generating_media", f"Generating image {i+1}/{total_scenes}...")
            logger.info(f"[{video_id}] Generating image for scene {i+1}/{total_scenes}")

            image_prompt = f"Cinematic: {scene[:300]}"
            img = client.images.generate(
                model="dall-e-3",
                prompt=image_prompt,
                size="1024x1024",
                quality="standard",
                n=1
            )

            img_url = img.data[0].url
            resp = requests.get(img_url, timeout=60)
            resp.raise_for_status()
            with open(image_path, "wb") as f:
                f.write(resp.content)

            image_files.append(image_path)
            logger.info(f"[{video_id}] Image saved: {image_path}")
        except Exception as e:
            logger.error(f"Image generation failed for video {video_id}, scene {i}: {e}")
            raise

    update_progress(video_id, 65, "media_complete", "All audio and images ready!")
    return audio_files, image_files

# ===============================================================
# VIDEO CREATION
# ===============================================================
def create_video(audio_files: List[str], image_files: List[str], video_id: int, duration: int) -> str:
    logger.info(f"Creating final video for video {video_id}...")
    update_progress(video_id, 70, "assembling_video", "Assembling video from scenes...")

    try:
        clips = []
        for i, (audio, image) in enumerate(zip(audio_files, image_files)):
            audio_clip = AudioFileClip(audio)
            img_clip = (
                ImageClip(image)
                .set_duration(audio_clip.duration)
                .set_audio(audio_clip)
                .fadein(0.3)
                .fadeout(0.3)
            )
            clips.append(img_clip)

            update_progress(video_id, 70 + int(((i+1)/len(audio_files)) * 15), "assembling_video", f"Scene {i+1}/{len(audio_files)} ready")

        # Adjust durations proportionally to requested duration if provided
        if duration and len(clips) > 0:
            actual_duration = sum(c.duration for c in clips)
            if actual_duration > 0 and abs(actual_duration - duration) > 1:
                scale = duration / actual_duration
                for idx, clip in enumerate(clips):
                    clips[idx] = clip.set_duration(clip.duration * scale)
                logger.info(f"Adjusted total length from {actual_duration:.1f}s to ~{duration}s")

        final_video = concatenate_videoclips(clips, method="compose")
        final_video = final_video.resize(width=720)

        output_path = os.path.join(VIDEO_DIR, f"video_{video_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.mp4")
        update_progress(video_id, 90, "rendering_video", "Rendering final video...")

        final_video.write_videofile(
            output_path,
            fps=24,
            codec="libx264",
            audio_codec="aac",
            threads=4,
            temp_audiofile=os.path.join(VIDEO_DIR, f"temp_audio_{video_id}.m4a"),
            remove_temp=True,
            verbose=False,
            logger=None
        )

        # cleanup
        for c in clips:
            try:
                c.close()
            except Exception:
                pass
        try:
            final_video.close()
        except Exception:
            pass

        update_progress(video_id, 98, "video_complete", "Video created successfully!")
        logger.info(f"Video saved: {output_path}")
        return output_path

    except Exception as e:
        logger.error(f"Video creation failed for {video_id}: {e}")
        update_progress(video_id, 0, "failed", f"Video assembly failed: {e}")
        raise

# ===============================================================
# UPLOAD TO YOUTUBE (OAuth2)
# ===============================================================
def upload_to_youtube(video_path: str, title: str, description: str, video_id: int) -> str:
    logger.info(f"Uploading video {video_id} to YouTube...")
    update_progress(video_id, 96, "uploading", "Uploading to YouTube...")

    SCOPES = ["https://www.googleapis.com/auth/youtube.upload"]
    creds = None
    token_path = os.path.join(os.path.dirname(__file__), "token.json")
    client_secrets_path = os.path.join(os.path.dirname(__file__), "client_secrets.json")

    try:
        if os.path.exists(token_path):
            creds = Credentials.from_authorized_user_file(token_path, SCOPES)

        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                creds.refresh(Request())
            else:
                if not os.path.exists(client_secrets_path):
                    raise FileNotFoundError("client_secrets.json not found for YouTube OAuth flow.")
                flow = InstalledAppFlow.from_client_secrets_file(client_secrets_path, SCOPES)
                creds = flow.run_local_server(port=8081)
            with open(token_path, "w") as token:
                token.write(creds.to_json())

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
        logger.info(f"Uploaded successfully: {video_url}")
        return video_url

    except Exception as e:
        logger.error(f"YouTube upload failed for {video_id}: {e}")
        update_progress(video_id, 95, "upload_failed", f"Upload failed: {e}")
        return None

# ===============================================================
# DB helpers
# ===============================================================
def save_video_data(prompt, style, duration, voice, video_path=None, youtube_url=None):
    cursor.execute("""
    INSERT INTO videos (prompt, style, duration, voice, video_path, youtube_url, created_at, status)
    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, (prompt, style, duration, voice, video_path, youtube_url, datetime.now().isoformat(), "pending"))
    conn.commit()
    return cursor.lastrowid

def update_video_record(video_id: int, video_path: str = None, youtube_url: str = None, 
                       status: str = None, error: str = None):
    fields = []
    values = []
    if video_path:
        fields.append("video_path = ?")
        values.append(video_path)
    if youtube_url:
        fields.append("youtube_url = ?")
        values.append(youtube_url)
    if status:
        fields.append("status = ?")
        values.append(status)
    if error:
        fields.append("error = ?")
        values.append(error)

    if fields:
        values.append(video_id)
        cursor.execute(f"UPDATE videos SET {', '.join(fields)} WHERE id = ?", values)
        conn.commit()

# ===============================================================
# BACKGROUND TASK (blocking code run inside thread)
# ===============================================================
def generate_video_task(video_id: int, req: dict):
    """Background task for video generation (runs in thread)"""
    try:
        logger.info(f"🔥 generate_video_task STARTED for video {video_id}")
        update_progress(video_id, 1, "started", "Task launched")

        # 1) Script
        script = generate_script(req["prompt"], req["style"], req["duration"], video_id)

        # 2) Audio + Images
        audio_files, image_files = generate_audio_and_images(script, req.get("voice", "alloy"), video_id)

        # 3) Create video
        video_path = create_video(audio_files, image_files, video_id, req.get("duration", 60))

        # 4) Upload if requested
        youtube_url = None
        if req.get("upload"):
            try:
                youtube_url = upload_to_youtube(video_path, req["prompt"], f"Video about {req['prompt']}", video_id)
            except Exception as e:
                logger.error(f"Upload failed for {video_id}: {e}")
                youtube_url = None

        # store info in memory + db
        progress_store.setdefault(video_id, {})
        progress_store[video_id]["youtube_url"] = youtube_url
        progress_store[video_id]["video_path"] = video_path

        update_video_record(video_id, video_path=video_path, youtube_url=youtube_url, status="complete")
        update_progress(video_id, 100, "complete", "Video generation complete!")

    except Exception as e:
        error_msg = str(e)

        # 🔥 NEW: SHOW FULL ERROR IN CONSOLE
        print("\n" + "="*80)
        print(f"🔥 FULL CRASH ERROR FOR VIDEO {video_id}:")
        import traceback
        traceback.print_exc()
        print("="*80 + "\n")

        logger.error(f"Video generation failed for {video_id}: {error_msg}")
        update_video_record(video_id, status="failed", error=error_msg)
        update_progress(video_id, 0, "failed", f"Error: {error_msg}")



# ===============================================================
# FASTAPI APP + ENDPOINTS
# ===============================================================
app = FastAPI(title="AI YouTube Automation API", version="2.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # restrict in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class VideoRequest(BaseModel):
    prompt: str
    style: str = "informative"
    duration: int = 60
    voice: str = "alloy"
    upload: bool = False

@app.post("/generate/")
async def generate_video(req: VideoRequest):
    try:
        # correct number of arguments
        video_id = save_video_data(
            req.prompt,
            req.style,
            req.duration,
            req.voice
        )

        # Initialize progress entry so frontend doesn't show "failed"
        progress_store[video_id] = {
            "progress": 1,
            "status": "starting",
            "message": "Launching generation...",
            "youtube_url": None,
            "video_path": None
        }

        # Start background thread
        threading.Thread(
            target=generate_video_task,
            args=(video_id, req.dict()),
            daemon=True
        ).start()

        return {
            "video_id": video_id,
            "status": "processing",
            "message": "Video generation started"
        }

    except Exception as e:
        logger.error(f"Failed to start video generation: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/progress/{video_id}")
def get_progress(video_id: int):
    """Get current progress of video generation"""
    if video_id in progress_store:
        # merge DB values if available
        resp = dict(progress_store[video_id])
        # ensure progress and status exist
        resp.setdefault("progress", 0)
        resp.setdefault("status", "processing")
        return resp

    cursor.execute("SELECT status, progress, youtube_url, video_path FROM videos WHERE id = ?", (video_id,))
    row = cursor.fetchone()
    if row:
        return {"status": row[0], "progress": row[1], "youtube_url": row[2], "video_path": row[3]}
    raise HTTPException(status_code=404, detail="Video not found")

@app.get("/videos/")
def list_videos():
    cursor.execute("SELECT * FROM videos ORDER BY id DESC")
    rows = cursor.fetchall()
    return [{
        "id": r[0],
        "prompt": r[1],
        "style": r[2],
        "duration": r[3],
        "voice": r[4],
        "video_path": r[5],
        "youtube_url": r[6],
        "status": r[7],
        "progress": r[8],
        "error": r[9],
        "created_at": r[10]
    } for r in rows]

@app.get("/video/{video_id}")
def get_video_details(video_id: int):
    cursor.execute("SELECT * FROM videos WHERE id = ?", (video_id,))
    row = cursor.fetchone()
    if not row:
        raise HTTPException(status_code=404, detail="Video not found")
    return {
        "id": row[0],
        "prompt": row[1],
        "style": row[2],
        "duration": row[3],
        "voice": row[4],
        "video_path": row[5],
        "youtube_url": row[6],
        "status": row[7],
        "progress": row[8],
        "error": row[9],
        "created_at": row[10]
    }

@app.get("/download/{video_id}")
def download_video(video_id: int):
    cursor.execute("SELECT video_path FROM videos WHERE id = ?", (video_id,))
    row = cursor.fetchone()
    if not row or not row[0]:
        raise HTTPException(status_code=404, detail="Video not found or not yet generated")
    video_path = row[0]
    if not os.path.exists(video_path):
        raise HTTPException(status_code=404, detail="Video file not found")
    return FileResponse(video_path, media_type="video/mp4", filename=f"video_{video_id}.mp4")

@app.delete("/video/{video_id}")
def delete_video(video_id: int):
    cursor.execute("SELECT video_path FROM videos WHERE id = ?", (video_id,))
    row = cursor.fetchone()
    if not row:
        raise HTTPException(status_code=404, detail="Video not found")
    if row[0] and os.path.exists(row[0]):
        try:
            os.remove(row[0])
        except Exception as e:
            logger.warning(f"Failed to delete file {row[0]}: {e}")
    cursor.execute("DELETE FROM videos WHERE id = ?", (video_id,))
    conn.commit()
    if video_id in progress_store:
        del progress_store[video_id]
    return {"message": "Video deleted successfully"}

@app.post("/upload/{video_id}")
def upload_existing_video(video_id: int):
    try:
        cursor.execute("SELECT prompt, video_path FROM videos WHERE id = ?", (video_id,))
        row = cursor.fetchone()
        if not row:
            raise HTTPException(status_code=404, detail="Video not found in database")
        prompt, video_path = row
        if not video_path or not os.path.exists(video_path):
            raise HTTPException(status_code=404, detail="Video file missing or not generated yet")
        logger.info(f"Uploading existing video {video_id} to YouTube...")
        youtube_url = upload_to_youtube(video_path=video_path, title=prompt, description=f"AI-generated video about {prompt}", video_id=video_id)
        if not youtube_url:
            raise HTTPException(status_code=500, detail="Upload failed — no URL returned")
        update_video_record(video_id, youtube_url=youtube_url, status="uploaded")
        return {"video_id": video_id, "youtube_url": youtube_url, "message": "Uploaded successfully 🎉"}
    except Exception as e:
        logger.error(f"Upload failed for video {video_id}: {e}")
        raise HTTPException(status_code=500, detail=f"Upload failed: {e}")

@app.get("/")
def home():
    return {
        "status": "✅ YouTube Automation API v2.0",
        "endpoints": {
            "POST /generate/": "Start video generation",
            "GET /progress/{video_id}": "Check generation progress",
            "GET /videos/": "List all videos",
            "GET /video/{video_id}": "Get video details",
            "GET /download/{video_id}": "Download video file",
            "DELETE /video/{video_id}": "Delete video"
        }
    }

# ===============================================================
# STARTUP
# ===============================================================
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)



# uvicorn backend.main:app --reload
# python -m http.server 5500