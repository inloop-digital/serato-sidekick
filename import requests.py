import os
import requests
from bs4 import BeautifulSoup
from pathlib import Path
from rapidfuzz import fuzz
from pyserato.builder import Builder, Crate, Track

# ====== CONFIG ======
PLAYLIST_URL = "https://onlineradiobox.com/uk/bbcdance/playlist/"
MUSIC_FOLDER = "/Users/rwest/Documents/Music"
OUTPUT_M3U = "radio1_dance.m3u"
OUTPUT_M3U_IN_LIBRARY = "/Users/rwest/Documents/Music/radio1_dance.m3u"
PLAYLIST_FOLDER = "/Users/rwest/Documents/Music/radio1_dance_playlist"
CRATE_FILE = "/Users/rwest/Music/_Serato_/SubCrates/radio1_dance.crate"
CRATE_ROOT = "/Users/rwest/Documents/Music/radio1_dance_crate"
TEXT_PLAYLIST = "/Users/rwest/Documents/Music/radio1_dance.txt"
MATCH_THRESHOLD = 80
# ====================


def scrape_playlist(url):
    print("Fetching playlist...")
    response = requests.get(url, timeout=15)
    response.raise_for_status()
    soup = BeautifulSoup(response.text, "html.parser")

    tracks = []
    for row in soup.select("table tr"):
        cols = row.find_all("td")
        if len(cols) >= 2:
            text = cols[1].get_text(strip=True)
            if " - " in text:
                artist, title = text.split(" - ", 1)
                tracks.append((artist.strip(), title.strip()))

    unique_tracks = []
    seen = set()
    for track in tracks:
        if track not in seen:
            unique_tracks.append(track)
            seen.add(track)

    print(f"Found {len(unique_tracks)} tracks")
    return unique_tracks


def index_library(folder):
    print("Scanning local music library...")
    files = []

    for root, _, filenames in os.walk(folder):
        for filename in filenames:
            if filename.lower().endswith((".mp3", ".wav", ".flac", ".m4a", ".aiff")):
                files.append(os.path.join(root, filename))

    print(f"Indexed {len(files)} audio files")
    return files


def match_tracks(playlist_tracks, library_files):
    print("Matching tracks to your library...")
    matches = []

    for artist, title in playlist_tracks:
        query = f"{artist} {title}".lower()
        best_match = None
        best_score = 0

        for file_path in library_files:
            filename = os.path.basename(file_path).lower()
            score = fuzz.partial_ratio(query, filename)
            if score > best_score:
                best_score = score
                best_match = file_path

        if best_score >= MATCH_THRESHOLD:
            matches.append(best_match)
            print(f"✔ {artist} - {title}")
        else:
            print(f"✘ {artist} - {title}")

    print(f"\nMatched {len(matches)} / {len(playlist_tracks)} tracks")
    return matches


def write_m3u(file_paths, output_file):
    print("Writing M3U playlist...")
    with open(output_file, "w", encoding="utf-8") as handle:
        handle.write("#EXTM3U\n")
        for path in file_paths:
            if path.startswith(MUSIC_FOLDER):
                relative_path = os.path.relpath(path, MUSIC_FOLDER)
                handle.write(f"{relative_path}\n")
            else:
                handle.write(f"{path}\n")

    print(f"Saved: {output_file}")


def write_crate(file_paths, output_file):
    print("Writing Serato-style crate file...")
    os.makedirs(CRATE_ROOT, exist_ok=True)

    builder = Builder()
    crate = Crate("radio1_dance")

    for path in file_paths:
        if path and os.path.exists(path):
            try:
                track = Track.from_path(Path(path))
                crate.add_track(track)
            except Exception:
                continue

    if crate.tracks:
        with open(output_file, "wb") as handle:
            handle.write(builder._construct(crate))
        print(f"Saved crate file: {output_file}")
    else:
        print("No tracks could be added to the crate")


def write_text_playlist(file_paths, output_file):
    print("Writing plain text playlist...")
    with open(output_file, "w", encoding="utf-8") as handle:
        for path in file_paths:
            if path and os.path.exists(path):
                handle.write(f"{path}\n")

    print(f"Saved text playlist: {output_file}")


def main():
    playlist = scrape_playlist(PLAYLIST_URL)
    library = index_library(MUSIC_FOLDER)
    matched = match_tracks(playlist, library)
    write_m3u(matched, OUTPUT_M3U)
    write_m3u(matched, OUTPUT_M3U_IN_LIBRARY)
    write_crate(matched, CRATE_FILE)
    write_text_playlist(matched, TEXT_PLAYLIST)

    if os.path.isdir(CRATE_ROOT):
        for item in os.listdir(CRATE_ROOT):
            item_path = os.path.join(CRATE_ROOT, item)
            if os.path.isdir(item_path):
                for nested in os.listdir(item_path):
                    nested_path = os.path.join(item_path, nested)
                    if os.path.isfile(nested_path):
                        os.remove(nested_path)
                os.rmdir(item_path)
    else:
        os.makedirs(CRATE_ROOT, exist_ok=True)

    from datetime import datetime
    date_prefix = datetime.now().strftime("%Y-%m-%d")
    group_folder = os.path.join(CRATE_ROOT, date_prefix + "-radio1")
    os.makedirs(group_folder, exist_ok=True)

    for index, path in enumerate(matched, start=1):
        if path and os.path.exists(path):
            destination_path = os.path.join(group_folder, f"{index:03d} - {os.path.basename(path)}")
            with open(destination_path, "w", encoding="utf-8") as handle:
                handle.write(path)

    if os.path.isdir(PLAYLIST_FOLDER):
        for item in os.listdir(PLAYLIST_FOLDER):
            item_path = os.path.join(PLAYLIST_FOLDER, item)
            if os.path.isfile(item_path):
                os.remove(item_path)
    else:
        os.makedirs(PLAYLIST_FOLDER, exist_ok=True)

    for index, path in enumerate(matched, start=1):
        if path and os.path.exists(path):
            shortcut_path = os.path.join(PLAYLIST_FOLDER, f"{index:03d} - {os.path.basename(path)}")
            with open(shortcut_path, "w", encoding="utf-8") as handle:
                handle.write(path)


if __name__ == "__main__":
    main()