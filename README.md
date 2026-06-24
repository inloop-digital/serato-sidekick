# Serato Sidekick

This project generates a playlist from an online radio playlist and tries to match each track to files already in your local music library. It then writes out a playlist and a Serato-style crate file that can be placed in Serato's expected folder structure.

## What this does

- Scrapes a radio playlist from Online Radio Box
- Scans your local music folder for audio files
- Uses fuzzy matching to find the best local file for each track
- Writes:
  - an M3U playlist
  - a text playlist
  - a Serato-style .crate file under your Serato folder

## Requirements

This project is designed for macOS.

### 1. Install Xcode Command Line Tools

Open Terminal and run:

```bash
xcode-select --install
```

If prompted, accept the Xcode license:

```bash
a sudo xcodebuild -license accept
```

### 2. Install Visual Studio Code

Install VS Code from https://code.visualstudio.com/

### 3. Install Git

Git is usually already installed on macOS, but you can verify it with:

```bash
git --version
```

If needed, install Git from https://git-scm.com/download/mac

### 4. Clone this repository

```bash
cd ~/Documents
git clone https://github.com/inloop-digital/serato-sidekick.git
cd serato-sidekick
```

## Configure Git locally

Set your name and email:

```bash
git config user.name "Your Name"
git config user.email "you@example.com"
```

## Create and activate a Python virtual environment

```bash
python3 -m venv .venv
source .venv/bin/activate
```

## Install Python dependencies

```bash
pip install requests beautifulsoup4 rapidfuzz pyserato
```

## Configure the script

Open [import requests.py](import%20requests.py) and edit the configuration near the top:

```python
PLAYLIST_URL = "https://onlineradiobox.com/uk/bbcdance/playlist/"
MUSIC_FOLDER = "/Users/yourname/Documents/Music"
```

Make sure:

- `PLAYLIST_URL` points to the playlist you want to scrape
- `MUSIC_FOLDER` points to the folder that contains your music library

## Run the script

```bash
python 'import requests.py'
```

This will create:

- `radio1_dance.m3u`
- `radio1_dance.txt`
- `~/Music/_Serato_/SubCrates/radio1_dance.crate`

## Using the output in Serato

The generated crate file is written to:

```bash
~/Music/_Serato_/SubCrates/radio1_dance.crate
```

Open Serato and check whether it detects the crate under its crate/subcrate area. If it does not appear immediately, try refreshing the crates panel or restarting Serato.

## Notes

- This script does not modify your Serato database directly.
- It creates local playlist and crate-style files that Serato can read.
- Matching quality depends on file names and the quality of your music library.

## Troubleshooting

### Python command not found

Try:

```bash
python3 --version
```

### Module install errors

Make sure the virtual environment is active:

```bash
source .venv/bin/activate
```

### No matches found

Try changing the `MATCH_THRESHOLD` value in the script to a lower number if you want more permissive matching.
