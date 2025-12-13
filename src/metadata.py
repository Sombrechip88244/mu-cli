# src/metadata.py (Smart Cleaning Version)
import musicbrainzngs
import time

# --- Identity Settings ---
APP_NAME = "Mu-CLI"
APP_VERSION = "0.1"
CONTACT_EMAIL = "mu-cli-project-support@example.com"

musicbrainzngs.set_useragent(APP_NAME, APP_VERSION, CONTACT_EMAIL)
musicbrainzngs.set_rate_limit(True) 

def search_song(query: str) -> tuple[str, str, str | None] | None:
    time.sleep(0.5) 
    
    try:
        # 1. SEARCH: Direct extraction
        search_result = musicbrainzngs.search_recordings(query=query, limit=5) 
        
        if not search_result.get('recording-list'):
            return None

        # Pick the first result
        final_match = search_result['recording-list'][0]
        
        # 2. EXTRACT RAW DATA
        title = final_match.get('title', "Unknown Title")
        
        artist_credits = final_match.get('artist-credit', [])
        artist = "Unknown Artist"
        if artist_credits:
             artists = []
             for credit in artist_credits:
                 if isinstance(credit, dict) and 'artist' in credit:
                     artists.append(credit['artist']['name'])
                 elif isinstance(credit, str):
                     artists.append(credit)
             if artists:
                 artist = " & ".join(artists)

        # 3. SMART CLEANING (The Fix for 'kalocin'/'hololoco')
        # If the title looks like "Artist - Title" (e.g. "Led Zeppelin - Stairway to Heaven")
        # and the artist is suspicious, we trust the Title instead.
        
        BAD_ARTISTS = ["kalocin", "hololoco", "unknown artist", "varkiza"]
        
        if " - " in title:
            parts = title.split(" - ", 1) # Split only on the first dash
            potential_artist = parts[0].strip()
            potential_title = parts[1].strip()
            
            # If current artist is bad, OR if the potential artist is clearly the one we want
            if any(bad in artist.lower() for bad in BAD_ARTISTS) or len(artist) < 3:
                artist = potential_artist
                title = potential_title

        # 4. FETCH COVER ART (Safe Mode)
        cover_art_url = None
        try:
            if 'id' in final_match:
                time.sleep(0.5)
                lookup = musicbrainzngs.get_recording_by_id(final_match['id'], includes=['releases'])
                if 'release-list' in lookup.get('recording', {}):
                    rel = lookup['recording']['release-list'][0]
                    if 'release-group' in rel:
                        imgs = musicbrainzngs.get_release_group_image_list(rel['release-group']['id'])
                        if imgs.get('images'):
                            cover_art_url = imgs['images'][0].get('image')
        except Exception:
            pass

        return (artist, title, cover_art_url)

    except Exception as e:
        print(f"Metadata Error: {e}")
        return None