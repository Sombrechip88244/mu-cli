# src/link_finder.py (Final, Stable Version for all songs)
from typing import Optional

def find_youtube_url(artist: str, title: str) -> Optional[str]:
    """
    Returns a special search query string that instructs the downloader (yt-dlp) 
    to perform the YouTube search internally and download the first result.
    This bypasses unreliable external search libraries.
    """
    
    # Construct a simple, effective search query string for yt-dlp.
    # 'ytsearch1:' tells yt-dlp to search YouTube and take the first result.
    # We include "official video" for the highest quality match.
    search_query_for_downloader = f"ytsearch1:{artist} {title} official video"
    
    print(f"   ✅ Bypassing external search. Sending direct query to downloader.")
    
    # Return the special search query string instead of a full URL
    return search_query_for_downloader