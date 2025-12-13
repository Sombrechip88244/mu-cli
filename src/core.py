import argparse
import sys
from rich.console import Console
from rich.panel import Panel
from rich.text import Text

# --- ACTUAL IMPORTS ---
from .metadata import search_song 
from .link_finder import get_youtube_url 
from .downloader import download_song 
# ----------------------

console = Console()

def main():
    """The main entry point for the mu-cli application."""
    
    console.print(
        Panel(
            Text("µ-CLI - Music Command Line Interface", justify="center", style="bold magenta"), 
            border_style="blue"
        )
    )
    
    parser = argparse.ArgumentParser(
        description="Search for music and download audio files using yt-dlp.",
        prog="mu-cli"
    )
    parser.add_argument(
        "query",
        type=str,
        nargs='+',
        help="The song and artist to search for (e.g., 'Queen Bohemian Rhapsody')"
    )
    
    args = parser.parse_args()
    user_query = " ".join(args.query)

    console.print(f"\n[bold]Searching for:[/bold] [yellow]'{user_query}'[/yellow]")
    console.print("-" * 40)


    # 2. STEP 1: Get Clean Metadata (via MusicBrainz)
    
    console.print("Processing 1/3: Finding clean metadata...", style="cyan")
    
    # Returns (artist, title, cover_art_url)
    metadata = search_song(user_query) 
    
    if not metadata:
        console.print("[bold red]❌ Metadata Search Failed:[/bold red] Could not find a matching track on MusicBrainz.", style="red")
        sys.exit(1)
        
    # Unpack the three elements
    artist, title, cover_art_url = metadata
    
    console.print(f"[bold green]✅ Metadata Found:[/bold green] [dim]{artist}[/dim] - [dim]{title}[/dim]")
    if cover_art_url:
        console.print(f"[dim green]   Art URL found.[/dim green]")
    else:
        console.print(f"[dim yellow]   Warning: No cover art found.[/dim yellow]")


    # 3. STEP 2: Find YouTube Link (via yt-dlp search)
    
    console.print("\nProcessing 2/3: Searching YouTube for link...", style="cyan")
    youtube_url = get_youtube_url(artist, title)
    
    if not youtube_url:
        console.print("[bold red]❌ Link Search Failed:[/bold red] Could not find a suitable YouTube URL.", style="red")
        sys.exit(1)
        
    console.print(f"[bold green]✅ Link Found:[/bold green] [dim]{youtube_url}[/dim]")
    
    
    # 4. STEP 3: Download and Process (via yt-dlp)
    
    console.print("\nProcessing 3/3: Downloading and converting audio...", style="cyan")
    
    # Pass the new cover_art_url to the downloader
    if download_song(youtube_url, artist, title, cover_art_url): 
        console.print("-" * 40)
        console.print("\n[bold blue]🚀 Operation complete! Your music is ready.[/bold blue]")
    else:
        sys.exit(1)
        

if __name__ == "__main__":
    main()