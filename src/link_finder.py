from yt_dlp import YoutubeDL
import sys

# Define default options to be used by YoutubeDL
YDL_OPTS = {
    'quiet': True,
    'skip_download': True,
    'force_generic_extractor': True,
}

def get_youtube_url(artist: str, title: str) -> str | None:
    """
    Searches YouTube using yt-dlp's internal search mechanism, which is more robust 
    than many standalone scrapers.
    
    Args:
        artist: The clean artist name.
        title: The clean song title.

    Returns:
        The full YouTube URL string, or None if no results are found.
    """
    
    # Use ytsearch for the most resilient search
    search_query = f"ytsearch1:{artist} - {title}"
    
    try:
        with YoutubeDL(YDL_OPTS) as ydl:
            # yt-dlp uses the 'extract_info' function to perform searches when given 'ytsearch' prefix
            # This returns the video information directly, rather than a raw list of results.
            info = ydl.extract_info(search_query, download=False)
            
            # The result for ytsearch1: is a dictionary containing a 'entries' list
            if info and 'entries' in info and len(info['entries']) > 0:
                # The first entry contains the URL
                url = info['entries'][0].get('webpage_url')
                return url
        
        # If no video is found
        return None

    except Exception as e:
        # Check specifically if ffmpeg is causing a problem, though less likely here
        if "ffmpeg" in str(e).lower():
             print("An error occurred: ffmpeg missing or configuration issue.", file=sys.stderr)
        else:
            print(f"An error occurred during YouTube link search: {e}", file=sys.stderr)
        return None

if __name__ == '__main__':
    # Test cases
    link = get_youtube_url("Led Zeppelin", "Stairway to Heaven")
    print(f"Link: {link}")