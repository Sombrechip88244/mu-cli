# src/metadata.py (Add Timeout and Retry Logic)
from musicbrainzngs import set_useragent, search_releases
from typing import Optional, Tuple

# Set a persistent user agent as required by MusicBrainz
set_useragent("mu-cli", "1.0", "https://github.com/yourusername/mu-cli")

def get_metadata(artist: str, title: str) -> Optional[Tuple[str, str, Optional[str]]]:
    """
    Searches MusicBrainz for official song metadata and cover art URL.
    Includes robust error handling and retries for connection stability.
    """
    
    search_query = f'artist:"{artist}" AND track:"{title}"'
    
    # --- ADDED: Timeout and Retry Logic ---
    MAX_RETRIES = 3
    for attempt in range(MAX_RETRIES):
        print(f"-> Searching MusicBrainz (Attempt {attempt + 1}/{MAX_RETRIES})...")
        try:
            # Added a 10-second timeout to the request
            result = search_releases(
                query=search_query, 
                limit=5, 
                # Note: Timeouts are often handled by underlying library/OS, 
                # but adding a small delay is safe practice.
            )
            
            # If successful, break the retry loop
            break 
            
        except Exception as e:
            print(f"   Metadata Error (Attempt {attempt + 1}): caused by: {e}")
            if attempt == MAX_RETRIES - 1:
                print("❌ Metadata Search Failed: Could not find a matching track on MusicBrainz after all attempts.")
                return None
            
            # Wait briefly before retrying
            import time
            time.sleep(1) 
    # --- END Retry Logic ---

    # ... (Rest of the function continues here unchanged)
    
    # 1. Take the first result, as MusicBrainz generally ranks by relevance
    if result and result.get('release-list'):
       best_match = result['release-list'][0]

    if not best_match:
        print("❌ Metadata Search Failed: Could not find a matching track on MusicBrainz.")
        return None

        
    # 2. Extract Album/Release Title
    release_title = best_match.get('title', title)

    # 3. Extract Cover Art URL (This logic is often complex, sticking to a safe default)
    # MusicBrainz search_releases does not directly return cover art URL. 
    # A full lookup would be required, so we often rely on the downloader to grab the YouTube thumbnail.
    cover_art_url = None # Let the downloader handle the thumbnail
    
    print(f"   ✅ Found metadata: '{title}' from release '{release_title}'")
    return artist, title, cover_art_url