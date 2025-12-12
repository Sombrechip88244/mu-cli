from yt_dlp import YoutubeDL
import os
import sys

def download_audio(url: str, artist: str, title: str, output_dir: str = 'Downloads') -> bool:
    """
    Downloads the audio from a YouTube URL, converts it to MP3, 
    and embeds the provided metadata.
    """
    
    # 1. Ensure the output directory exists
    os.makedirs(output_dir, exist_ok=True)
    
    # Create a clean, safe filename structure: "Artist - Title.mp3"
    filename_template = os.path.join(output_dir, f"{artist} - {title}.%(ext)s")

    # 2. Configure yt-dlp options
    ydl_opts = {
        'format': 'bestaudio/best', 
        'postprocessors': [
            {'key': 'FFmpegExtractAudio', 'preferredcodec': 'mp3', 'preferredquality': '192'},
            {'key': 'FFmpegMetadata'}, # Embed generic metadata (e.g., track number)
            {'key': 'EmbedChapters', 'force_embed': True, 
             'tags': {'title': title, 'artist': artist}} # Override with clean tags
        ],
        'outtmpl': filename_template,
        'noprogress': True,        
        'quiet': True,             
        'no_warnings': True,       
        'noplaylist': True,        
    }
    
    # 3. Execute the download
    try:
        with YoutubeDL(ydl_opts) as ydl:
            # Check for required external programs (like ffmpeg)
            if 'FFmpegExtractAudio' in [pp['key'] for pp in ydl_opts['postprocessors']]:
                if not ydl.get_ffmpeg_path():
                    print("🚨 ERROR: ffmpeg is required for audio conversion but was not found.")
                    print("Please install ffmpeg and make sure it is in your system PATH.")
                    sys.exit(1) # Exit if ffmpeg is missing
                    
            ydl.download([url])
            print(f"✅ Success: Downloaded '{artist} - {title}' to '{output_dir}/'")
            return True
            
    except Exception as e:
        print(f"❌ Download Failed for '{title}': {e}")
        return False

if __name__ == '__main__':
    test_url = "https://www.youtube.com/watch?v=dQw4w9WgXcQ" 
    download_audio(test_url, "Rick Astley", "Never Gonna Give You Up")