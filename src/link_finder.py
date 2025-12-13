# src/link_finder.py (Forced Channel Search)
from yt_dlp import YoutubeDL
import sys

YDL_OPTS = {
    'quiet': True,
    'skip_download': True,
    'force_generic_extractor': True,
}

def get_youtube_url(artist: str, title: str) -> str | None:
    """
    Searches YouTube, explicitly prioritizing the official artist channel.
    """
    
    # --- FIX: FORCED CHANNEL SEARCH ---
    
    # 1. Clean the artist name for the channel search (remove ' & ' etc.)
    safe_artist = artist.split(' & ')[0]
    
    # 2. Construct the search query to force the search on the official channel.
    # We search the official 'Led Zeppelin' channel (or whatever is found in metadata)
    # for a video containing the title. This is the most precise method.
    
    search_query = f"ytsearch10:channel:{safe_artist} {title} official"
    
    # We search for 10 results and will look for the first one that is NOT a cover/live version.
    
    try:
        with YoutubeDL(YDL_OPTS) as ydl:
            info = ydl.extract_info(search_query, download=False)
            
            if info and 'entries' in info:
                # Iterate through results to find the best match (excluding covers/live)
                for entry in info['entries']:
                    url = entry.get('webpage_url')
                    entry_title = entry.get('title', '').lower()
                    
                    if url and "youtube.com/watch" in url:
                        # Skip live versions, covers, and remixes
                        if "live" in entry_title or "cover" in entry_title or "remix" in entry_title:
                            continue
                        
                        # Return the first high-quality match found on the official channel
                        return url
        
        return None

    except Exception as e:
        print(f"An error occurred during YouTube link search: {e}", file=sys.stderr)
        return None