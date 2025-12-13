# src/downloader.py (DEBUG VERSION - DELETE ALL PREVIOUS CONTENT)
print("--- DEBUG START: Downloader file loaded ---") # <--- NEW DEBUG LINE 1

from yt_dlp import YoutubeDL
import sys
import os
import shutil
from pathlib import Path

print("--- DEBUG: Imports completed ---") # <--- NEW DEBUG LINE 2

# Set the path to the ffmpeg executable based on your confirmation.
FFMPEG_EXECUTABLE_PATH = '/opt/homebrew/bin/ffmpeg'


def download_song(url: str, artist: str, title: str, cover_art_url: str | None):
    
    print("--- DEBUG: Starting download_song function ---") # <--- NEW DEBUG LINE 3

    # --- PRE-FLIGHT CHECK: FFmpeg ---
    if not os.path.exists(FFMPEG_EXECUTABLE_PATH):
        print(f"\n❌ CRITICAL ERROR: FFmpeg not found at the expected path: {FFMPEG_EXECUTABLE_PATH}")
        return

    # 1. Define metadata for the MP3 tags
    postprocessor_args = []
    if title:
        postprocessor_args.extend(['-metadata', f'title={title}'])
    if artist:
        postprocessor_args.extend(['-metadata', f'artist={artist}'])
    
    DOWNLOAD_PATH = str(Path.home() / "downloaded-music" / "%(title)s.%(ext)s")
    
    # 2. Configure yt-dlp
    YDL_OPTS = {
        'quiet': False,
        'format': 'bestaudio/best',
        'outtmpl': DOWNLOAD_PATH,
        'ffmpeg_location': FFMPEG_EXECUTABLE_PATH, 
        'remux_before_asserting_error': True,
        'allow_files_override': True, 

        'postprocessors': [{
            'key': 'FFmpegExtractAudio',
            'preferredcodec': 'mp3',
            'preferredquality': '192',
        }],
        'postprocessor_args': postprocessor_args,
    }
    
    if cover_art_url:
        YDL_OPTS['postprocessors'].append({'key': 'EmbedThumbnail'})

    # 3. Execute Download
    print(f"\n⬇️  Downloading '{title}' by '{artist}'...")
    try:
        os.makedirs(Path.home() / "downloaded-music", exist_ok=True)
        
        with YoutubeDL(YDL_OPTS) as ydl:
            error_code = ydl.download([url])
            
            if error_code == 0:
                final_path = Path.home() / "downloaded-music" / f"{title}.mp3"
                print(f"✅ Success! Saved to '{final_path}'")
            else:
                print(f"❌ Download failed with code {error_code}.")
                
    except Exception as e:
        print(f"❌ Download Error: {e}")

print("--- DEBUG: Before __main__ block ---") # <--- NEW DEBUG LINE 4
if __name__ == '__main__':
    print("--- DEBUG: Inside __main__ block (Running Test) ---") # <--- NEW DEBUG LINE 5
    # Test case 
    download_song("https://www.youtube.com/watch?v=XXL_o5z3t4g", "Test Artist", "Test Title", None)