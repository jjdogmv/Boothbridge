![Boothbridge](images/hero.svg)

# Boothbridge

I am a DJ, and I built Boothbridge for what I was missing: managing my playlists, keeping them in order and getting a key ready in a hurry. It is not a vibe-coded clone: behind it are hundreds of hours of architecture, analysis and research, with a hand from AI tools on the code.

It moves playlists from one DJ program to another, with the cues, loops and beat grids, and writes CDJ USB keys. It is not a DJ program: it works next to them.

![What comes across: hot cues and loops, beatgrid, keys, waveforms, artwork, playlists](images/features_across.svg)

Reads: Traktor, rekordbox XML, VirtualDJ, iTunes or Music, Denon Engine DJ, Mixxx, M3U, a music folder, a CDJ USB key.

Writes: rekordbox XML, Traktor, VirtualDJ, Mixxx, iTunes XML, M3U8, CSV, JSON, PLS, XSPF, a ZIP backup, a CDJ USB key.

**K-Copy** makes a second CDJ key from the first: it copies only what changed, then reads everything back to check it. With the grids of the old Amiga disk copiers.

There is also a playlist and cue editor, beat grid detection, an ID tag editor, an audio check and a music browser. Playlist names a CDJ cannot take are spotted and fixed. English and French.

Version 1.5.5. Free for personal and other noncommercial use; companies and commercial use, contact the author.

## Download

Installer and portable build for Windows 10 or newer (64-bit, processor with AVX) on the [releases page](https://github.com/bsm3d/Boothbridge/releases/latest). The program is not signed, so Windows may ask you to confirm. On macOS and Linux it runs from source.

## Screenshots

The main window: open a collection, tick the playlists, choose the output (here a CDJ USB key).

<img src="images/screenshot_main.png" alt="The main window with a collection loaded and the list of export formats open" width="560">

A playlist with the preview player, the waveform, the hot cue pads and the keys.

<img src="images/screenshot_playlist.png" alt="A playlist with the preview player, the waveform and the cue pads" width="820">

The cue editor: hot cues, memory cues and loops on the waveform, with the beat grid.

<img src="images/screenshot_cues.png" alt="The cue editor of a track with hot cues and loops on the waveform" width="820">

The ID tag editor, which can write the tags to the audio file and keeps the artwork.

<img src="images/screenshot_tags.png" alt="The ID tag editor with the artwork of a track" width="640">

K-Copy, which makes a second key and reads it back.

<img src="images/screenshot_kcopy.png" alt="The K-Copy window: two grids, the source read on the left, the copy verified on the right" width="560">

The music browser and the settings that are written to a CDJ key for the player.

<img src="images/screenshot_browser.png" alt="The music browser with a search box and the list of tracks of a folder" width="820">

<img src="images/screenshot_player_settings.png" alt="The Player settings window with nine switches" width="300">

## Run it from source

Python 3.11 or newer, and a C++ compiler (g++ or clang++) for the engine, which is built once:

```bash
pip install -r requirements.txt
python compile_core.py --native
python main.py
```

## For developers

The developer guide is [DEVELOPERS.md](DEVELOPERS.md): the architecture, how a reader and a writer are written, the languages, the build.

| Where | What it holds |
| --- | --- |
| `main.py`, `djapp/app.py` | the launcher, the start of the window and the command line |
| `djapp/brand.py` | the name, the version and the names of the files the program writes |
| `djapp/model.py` | the collection model every reader fills and every writer reads |
| `djapp/sources/` | the readers, one module per format, `detect()` and `load()` in `__init__.py` |
| `djapp/export/` | the writers, one module per format, and the checksums of an export (`manifest.py`) |
| `djapp/ui/` | the windows: `main_window.py`, `details.py` (playlist), `player.py`, `timeline.py`, `dialogs.py` |
| `djapp/tags.py`, `tagfile.py`, `tagwrite.py` | reading and writing the tags of audio files, written from the public format specifications |
| `djapp/analysis.py`, `beatdetect.py` | waveforms, tempo and first beat |
| `djapp/settings.py` | the settings, a JSON file in the data folder (`%APPDATA%\BSM\Boothbridge`, beside the program in a portable copy) |

Command line, no window:

```bash
python main.py --export COLLECTION OUTPUT --format "Rekordbox XML" [--music FOLDER]
python main.py --verify OUTPUT
```

Every source file starts with the author line and one line on what the file is for. Lines are 88
characters at most, `ruff check` and `ruff format` set the rules (`ruff.toml`). Changes are welcome
for personal and other noncommercial use, see the licence below.


## Licence and legality

[PolyForm Noncommercial 1.0.0](LICENSE): free for personal, educational and any other noncommercial use. Commercial use needs the author's prior authorisation, contact him. Third party libraries are listed in [THIRD_PARTY.md](THIRD_PARTY.md).

Boothbridge reads and writes files that other programs use, for interoperability, following the rules in the European Union. The source code is available and free to inspect.

The CDJ USB key is written by Boothbridge itself, without rekordbox. Tested on the CDJ-2000NXS2 and the XDJ-700. Players that read only the OneLibrary format (CDJ-3000X, XDJ-AZ, OPUS-QUAD, OMNIS-DUO) are not supported.

Traktor, rekordbox, Pioneer DJ, CDJ, VirtualDJ, Denon DJ, Engine DJ, iTunes, Apple Music and Mixxx belong to their owners. Boothbridge is independent, not affiliated with any of them, and comes without warranty: keep a backup of your collection.

## Credits

The MP3 start handling (cue points and beat grid of MP3 files moved between Traktor, rekordbox, Mixxx and the audio) started from the report and the analysis of [leo-combes](https://github.com/leo-combes) on the Mixxx import: [issue 1](https://github.com/bsm3d/Boothbridge/issues/1) and [pull request 2](https://github.com/bsm3d/Boothbridge/pull/2). Thank you.

## Author

Benoit (BSM) Saint-Moulin: [benoitsaintmoulin.com](https://www.benoitsaintmoulin.com),
[bsm3d.com](https://www.bsm3d.com).
