import musicbrainzngs
import time
import sys

# --- Identity Settings ---
APP_NAME = "Mu-CLI"
APP_VERSION = "0.1"
# Use a generic, non-personal project email
CONTACT_EMAIL = "mu-cli-project-support@example.com"

# Set the MusicBrainz client identity and enable internal rate limiting
musicbrainzngs.set_useragent(APP_NAME, APP_VERSION, CONTACT_EMAIL)
musicbrainzngs.set_rate_limit(True) # Helps prevent Connection Reset errors

def search_song(query: str) -> tuple[str, str] | None:
    """
    Searches MusicBrainz for a recording and returns the clean artist and title.
    """
    # Introduce a short, polite pause before calling the API
    time.sleep(0.5) 
    
    try:
        # Search the 'recording' endpoint for the best match
        result = musicbrainzngs.search_recordings(query=query, limit=5)
        
        # Check if any recordings were found
        if not result['recording-list']:
            return None
        
        # Get the best match (the first result)
        best_match = result['recording-list'][0]

        # Extract the clean title
        title = best_match['title']
        
        # Extract the clean artist name and join multiple credits
        artist_credits = [artist_info['artist']['name'] 
                          for artist_info in best_match['artist-credit']]
        artist = " & ".join(artist_credits)
        
        return (artist, title)

    except musicbrainzngs.WebServiceError as e:
        # We exit here because the connection is critical for metadata
        print(f"MusicBrainz API Error: {e}")
        # Use sys.exit(1) in a production app if an API is down, but here we just return None
        return None
    except Exception as e:
        print(f"An unexpected error occurred during metadata search: {e}")
        return None

if __name__ == '__main__':
    # Test cases
    test_queries = ["beatles hey jude"]
    for q in test_queries:
        metadata = search_song(q)
        print(f"Result for '{q}': {metadata}")