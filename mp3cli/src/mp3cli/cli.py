"""MP3 file manipulations."""

import io
from pathlib import Path
from typing import List, Annotated, Optional
from pydub import AudioSegment
from rich.console import Console
from rich.table import Table
from PIL import Image
import music_tag
import typer

app = typer.Typer()
console = Console()

SUPPORTED_TAGS = [
    "tracktitle",
    "album",
    "artist",
    "year",
    "genre",
]


@app.command()
def merge(
    files: Annotated[List[Path], typer.Argument(help="MP3 files to merge")],
    output: Annotated[Path, typer.Argument(help="Output file")],
):
    """Merges MP3 files into a single one. Non-MP3 files are ignored."""

    valid_files = [f for f in files if f.exists() and f.suffix.lower() == ".mp3"]

    if not valid_files:
        console.print("Error: no valid MP3 file found.", style="red")
        raise typer.Exit()

    combined = AudioSegment.empty()

    with console.status(f"[bold green]Merging {len(valid_files)} files..."):
        for file in valid_files:
            sound = AudioSegment.from_file(file, format="mp3")
            combined += sound

    with console.status("[bold blue]Exporting..."):
        if output.suffix.lower() != ".mp3":
            output = output.with_suffix(".mp3")
        combined.export(output, format="mp3")

    console.print(f"[bold green]Exporting done: {output}[/bold green]")


@app.command()
def read_tags(file: Annotated[Path, typer.Argument(help="MP3 file to scan")]):
    """Print MP3 tags of a file. Enable or disable tags in the config.ini readTags section."""

    if not file.exists():
        console.print(f"[red]Unable to find: {file}[/red]")
        return

    song = music_tag.load_file(file)
    table = Table(title=f"Tags of: [bold]{file.name}[/bold]")
    table.add_column("Tag", style="cyan")
    table.add_column("Value", style="magenta")

    for tag in SUPPORTED_TAGS:
        val = song[tag].value
        table.add_row(tag.capitalize(), str(val) if val else "[red]Missing[/red]")

    artwork = song["artwork"]
    table.add_row("Artwork", "[green]Ok[/green]" if artwork else "[red]Missing[/red]")

    console.print(table)


@app.command()
def edit_tags(
    file: Annotated[Path, typer.Argument(help="MP3 file to edit")],
    title: Annotated[
        Optional[str],
        typer.Option(
            help="Name of the song or album",
        ),
    ] = None,
    artist: Annotated[Optional[str], typer.Option(help="Artist")] = None,
    year: Annotated[Optional[str], typer.Option(help="Year of release")] = None,
    genre: Annotated[Optional[str], typer.Option(help="Genre")] = None,
    artwork: Annotated[Optional[Path], typer.Option(help="Artwork path")] = None,
    album: Annotated[Optional[str], typer.Option(help="Album")] = None,
):
    """
    Edits tags of a MP3 file.
    """

    if not file.exists():
        console.print(f"Unable to find: {file}", style="red")
        return

    song = music_tag.load_file(file)

    updates = {
        "tracktitle": title,
        "artist": artist,
        "album": album,
        "year": year,
        "genre": genre
    }

    for key, value in updates.items():
        if value is not None:
            song[key] = value

    if artwork and artwork.exists():
        # Converts all images to JPEG
        with Image.open(artwork) as im:
            im = im.convert("RGB")
            buf = io.BytesIO()
            im.save(buf, format="JPEG", quality=95)
            song["artwork"] = buf.getvalue()

    song.save()
    console.print("[bold green]Done[/bold green]")


if __name__ == "__main__":
    app()
