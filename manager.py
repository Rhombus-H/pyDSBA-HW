import ast
import os

import pandas as pd

CSV_PATH = os.environ.get('DATASET_CSV', 'dataset.csv')


def _parse_artists(raw):
    raw = str(raw)
    try:
        value = ast.literal_eval(raw)
        if isinstance(value, list):
            return [str(a) for a in value]
    except (ValueError, SyntaxError):
        pass
    return [a.strip() for a in raw.split(';') if a.strip()]


def load_dataset():
    if not os.path.exists(CSV_PATH):
        return []
    df = pd.read_csv(CSV_PATH)
    songs = []
    for pos, row in df.iterrows():
        if 'id' in df.columns and not pd.isna(row['id']):
            song_id = int(row['id'])
        else:
            song_id = pos + 1
        songs.append({
            'id': song_id,
            'title': str(row['track_name']),
            'artists': _parse_artists(row['artists']),
        })
    return songs


def save_dataset(songs):
    df = pd.DataFrame([
        {
            'id': s['id'],
            'track_name': s['title'],
            'artists': str(s['artists']),
        }
        for s in songs
    ])
    df.to_csv(CSV_PATH, index=False)


def get_song(song_id):
    for song in load_dataset():
        if song['id'] == song_id:
            return song
    return None


def add_song(title, artists):
    songs = load_dataset()
    new_id = max((s['id'] for s in songs), default=0) + 1
    new_song = {'id': new_id, 'title': title, 'artists': artists}
    songs.append(new_song)
    save_dataset(songs)
    return new_song


def delete_song(song_id):
    songs = load_dataset()
    remaining = [s for s in songs if s['id'] != song_id]
    if len(remaining) == len(songs):
        return False
    save_dataset(remaining)
    return True
