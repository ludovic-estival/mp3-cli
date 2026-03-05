"""MP3 file manipulations."""

from pathlib import Path
from typing import List, Annotated, Optional
from pydub import AudioSegment
from rich.console import Console
from rich.table import Table
import music_tag
import typer

app = typer.Typer()
console = Console()


@app.command()
def merge(
    files: Annotated[List[Path], typer.Argument(help="MP3 files to merge")],
    output: Annotated[str, typer.Argument(help="Output file")],
):
    """Merge MP3 files into a single one. Non-MP3 files are ignored."""

    combined = AudioSegment.empty()

    with console.status("Merging files..."):
        for file in files:
            if file.match("*.mp3"):
                sound = AudioSegment.from_file(file, format="mp3")
                combined += sound

    with console.status("Exporting output..."):
        if not output.endswith(".mp3"):
            output = "output.mp3"
        combined.export(output, format="mp3")

    print(f"Exporting finished: {output} created")


@app.command()
def read_tags(file: Annotated[str, typer.Argument(help="MP3 file to scan")]):
    """Print MP3 tags of a file. Enable or disable tags in the config.ini readTags section."""

    tags_to_print = ["tracktitle", "album", "artist", "year", "genre", "artwork"]

    table = Table(title=str(file))
    table.add_column("Tag")
    table.add_column("Value")

    song = music_tag.load_file(file)

    for tag in tags_to_print:
        if not song[tag]:
            table.add_row(tag.capitalize(), "[red]Missing[/red]")
        else:
            table.add_row(tag.capitalize(), str(song[tag]))

    console.print(table)


@app.command()
def edit_tags(
    file: Annotated[str, typer.Argument(help="MP3 file to edit")],
    title: Annotated[Optional[str], typer.Option(help="Name of the song or album",)] = None,
    artist: Annotated[Optional[str], typer.Option(help="Artist")] = None,
    year: Annotated[Optional[str], typer.Option(help="Year of release")] = None,
    genre: Annotated[Optional[str], typer.Option(help="Genre")] = None,
    artwork: Annotated[Optional[str], typer.Option(help="Artwork path")] = None,
):
    """
    Edit tags of a MP3 file.
    """
    song = music_tag.load_file(file)

    if title:
        song["tracktitle"] = title
        song["album"] = title

    if artist:
        song["artist"] = artist

    if year:
        song["year"] = year

    if genre:
        song["genre"] = genre

    if artwork:
        with open(artwork, mode="rb") as img:
            song["artwork"] = img.read()

    song.save()
    print("Done")


if __name__ == "__main__":
    app()
