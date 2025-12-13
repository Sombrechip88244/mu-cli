import sys
import os
import argparse
from typing import Optional
from rich.console import Console
from rich.panel import Panel
from rich import print as rprint

# Local imports
from .metadata import get_metadata
from .link_finder import find_youtube_url
from .downloader import download_song

# --- Initialize Rich Console ---
console = Console()

def print_header(title: str, subtitle: Optional[str] = None, style: str = "bold blue"):
    """Prints a section header using a Rich Panel for an outline and color."""
    
    # Construct the body of the panel
    panel_content = f"[{style}]{title}[/{style}]"
    if subtitle:
        panel_content = f"[bold white]{subtitle}[/bold white]" # Only subtitle or processing status in the body
        
    panel = Panel(
        panel_content,
        title_align="left",
        border_style=style,
        # Use the title parameter to display the main text *on* the outline
        title=f" {title} ", 
        subtitle_align="right",
        padding=(0, 2) # Reduce padding since the title is only in the subtitle/content
    )
    console.print(panel)


def main_loop(query: Optional[str] = None):
    
    # Define a default download directory
    download_dir = os.path.join(os.getcwd(), "Downloaded_Music")
    
    # Changed project name to mu-cli
    print_header(
        "mu-cli - Music Command Line Downloader", 
        subtitle=f"Output Directory: {download_dir}", 
        style="bold bright_cyan"
    )

    while True:
        if query is None:
            user_input = console.input("[bold green]Enter Artist and Title (or 'quit' to exit):[/bold green] ")
            if user_input.lower() in ('quit', 'exit'):
                rprint("\n[bold cyan]--- Exiting Downloader. Goodbye! ---[/bold cyan]")
                break
            # Use maxsplit=1 to handle titles with multiple spaces
            try:
                artist_query, title_query = user_input.split(maxsplit=1)
            except ValueError:
                rprint("[bold red]❌ Invalid format. Please enter 'Artist Title'.[/bold red]")
                continue
        else:
            artist_query, title_query = query.split(maxsplit=1)
            query = None 
            
        rprint(f"\n[bold]Searching for:[/bold] [yellow]{artist_query} - {title_query}[/yellow]")

        # --- 1/3: Finding clean metadata ---
        print_header("Processing 1/3: Finding clean metadata...", style="bold yellow")
        try:
            metadata = get_metadata(artist_query, title_query)
            artist, title, cover_art_url = metadata['artist'], metadata['title'], metadata['cover_art_url']
            rprint(f"   [green]✅ Found metadata:[/green] {artist} - {title} from [cyan]{metadata['release']}[/cyan]")
        except Exception as e:
            rprint(f"   [bold red]❌ Error: Could not find suitable metadata. {e}[/bold red]")
            continue

        # --- 2/3: Finding YouTube Link (using search bypass) ---
        print_header("Processing 2/3: Finding YouTube Link...", style="bold yellow")
        youtube_url = find_youtube_url(artist, title)
        
        if not youtube_url:
            rprint(f"   [bold red]❌ Process halted: Could not find a suitable YouTube link.[/bold red]")
            continue

        # --- 3/3: Batch Download and Quality Selection ---
        print_header("Processing 3/3: Download and Tagging...", style="bold yellow")
        
        # Quality Selection Input
        quality_prompt = "   [bold]Select quality (best, high, medium, low) - Default 'best':[/bold] "
        quality_input = console.input(quality_prompt).lower()
        if quality_input not in ['best', 'high', 'medium', 'low']:
            quality_input = 'best'
        
        try:
            download_song(youtube_url, artist, title, cover_art_url, download_dir, quality=quality_input)
            rprint(f"\n[bold bright_green]--- Processing complete for {artist} - {title} ---[/bold bright_green]")
        except Exception as e:
            rprint(f"   [bold red]❌ Download failed unexpectedly: {e}[/bold red]")
            
        if query is None:
            continue # Continue loop for batch input

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Download and tag music from YouTube.")
    parser.add_argument('query', nargs='*', help="Artist and Title (e.g., 'adele rolling in the deep')")
    args = parser.parse_args()
    
    # Join all arguments into a single query string if present
    initial_query = " ".join(args.query) if args.query else None

    # Start the main loop
    try:
        main_loop(initial_query)
    except KeyboardInterrupt:
        rprint(f"\n[bold cyan]--- Exiting Downloader. Goodbye! ---[/bold cyan]")
        sys.exit(0)