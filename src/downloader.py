import os
import shutil
from typing import Optional
from yt_dlp import YoutubeDL
import requests

# Assuming fetch_cover_art is already defined in your code; 
# if not, include it below:

def fetch_cover_art(url: str, output_path: str) -> Optional[str]:
    """
    Downloads the cover art from the provided URL and saves it to a file.
    """
    if not url:
        return None
        
    try:
        response = requests.get(url, stream=True)
        response.raise_for_status()
        
        with open(output_path, 'wb') as file:
            shutil.copyfileobj(response.raw, file)
        return output_path
    except requests.exceptions.RequestException as e:
        print(f"   ⚠️ Could not download cover art: {e}")
        return None


def download_song(youtube_url: str, artist: str, title: str, cover_art_url: Optional[str], download_dir: str, quality: str = 'best'):
    """
    Downloads the audio from the YouTube URL using yt-dlp, tags it, and saves it.
    Now supports user-defined quality selection.
    """
    
    # 1. Map user quality setting to mp3 quality value (lower number is better quality)
    quality_map = {
        'best': '320',
        'high': '256',
        'medium': '192',
        'low': '128',
    }
    preferred_quality = quality_map.get(quality, '320') # Default to 320kbps

    # 2. Ensure the download directory exists
    os.makedirs(download_dir, exist_ok=True)
    
    # Define the temporary path for the cover image (used by fetch_cover_art)
    temp_cover_path = os.path.join(download_dir, f"temp_cover_{artist}_{title}.jpg")
    
    # 3. Download the cover art (yt-dlp will use the embedded version later)
    cover_path = fetch_cover_art(cover_art_url, temp_cover_path)

    # 4. Define the download file template
    # This format ensures a clean filename: "Artist - Title.mp3"
    output_template = os.path.join(download_dir, f"{artist} - {title}.%(ext)s")
    
    # 5. Define yt-dlp options
    ydl_opts = {
        'format': 'bestaudio/best',             
        'outtmpl': output_template,             
        
        # --- Restriction Bypass Options ---
        'no_check_certificate': True,
        'geo_bypass': True,
        
        'postprocessors': [
            {
                'key': 'FFmpegExtractAudio',    # Use FFmpeg to convert to mp3
                'preferredcodec': 'mp3',
                # Use the mapped quality here:
                'preferredquality': preferred_quality,
            },
            {
                'key': 'EmbedThumbnail',        # Embed the thumbnail
            },
            {
                'key': 'FFmpegMetadata',        # Write metadata tags
                'add_metadata': True,
            }
        ],
        'writethumbnail': True,                 
        'embedthumbnail': True,                 
        'force_single_extractors': True,        
        'quiet': False,                         
        'no_warnings': True,                    
        
        # Force metadata tags
        'metadata_from_title': f'{artist} - {title}', 
        'postprocessor_args': {
            'metadata': ['-metadata', f'artist={artist}', '-metadata', f'title={title}']
        }
    }

    print(f"   Destination: {output_template}")
    print(f"   Selected Quality: {quality.upper()} ({preferred_quality}kbps)")
    
    try:
        with YoutubeDL(ydl_opts) as ydl:
            # The download happens here
            ydl.download([youtube_url])
        
        # 6. Clean up temporary cover file 
        if cover_path and os.path.exists(cover_path):
             os.remove(cover_path)
        
        print(f"   ✅ Download and tagging successful for {artist} - {title}.")

    except Exception as e:
        print(f"   ❌ Download failed: {e}")