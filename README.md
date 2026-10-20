# MP3 utilities ![icon](./mp3cli/assets/icon.png)

A command-line tool to read and edit MP3 tags. It can also merge MP3 files into a single one.

Requirements : `ffmpeg`.

## Usage

Read tags : `mp3cli read-tags <file.mp3>`

Edit tags : `mp3cli edit-tags <file.mp3> <options>`

Options :
- `--title <text>`
- `--artist <text>`
- `--year <text>`
- `--genre <text>`
- `--artwork <image path>`
- `--track <text>`
- `--album <text>`

Merge MP3 files : `mp3cli merge <file1.mp3> <file2.mp3> <...> <output.mp3>`


## Local development

First, clone the repository then :

```bash
# From mp3cli/
uv sync
uv run python src/mp3cli/cli.py <ARGS>
```

Build process :

```bash
uv run pyinstaller --onefile --name mp3cli --paths src src/mp3cli/cli.py --icon assets/icon.ico
```