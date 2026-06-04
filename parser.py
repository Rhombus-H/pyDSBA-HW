import ast
import re
import time
import requests
import pandas as pd
from bs4 import BeautifulSoup

GENIUS_SEARCH_URL = 'https://api.genius.com/search'
HEADERS_HTML = {'User-Agent': 'Mozilla/5.0 (compatible; lyrics-bot/1.0)'}


def parse_artists(raw):
    raw = str(raw).strip()
    if raw.startswith('[') and raw.endswith(']'):
        try:
            parsed = ast.literal_eval(raw)
            if isinstance(parsed, (list, tuple)):
                artists = [str(a).strip() for a in parsed if str(a).strip()]
                if artists:
                    return artists
        except (ValueError, SyntaxError):
            pass

    parts = re.split(r'\s*(?:;|,|&|/|\bfeat\.?|\bft\.?)\s*', raw, flags=re.IGNORECASE)
    return [p.strip() for p in parts if p.strip()]


def load_songs(csv_path, n,
               title_col='track_name',
               artist_col='artists'):
    df = pd.read_csv(csv_path)
    df = df.dropna(subset=[title_col, artist_col]).head(n)
    songs = []
    for _, row in df.iterrows():
        artists = parse_artists(row[artist_col])
        if not artists:
            continue
        songs.append({
            'title': str(row[title_col]),
            'artists': artists,
            'primary_artist': artists[0],
        })
    return songs


def search_song_url(title, artists, token):
    primary = artists[0]
    resp = requests.get(
        GENIUS_SEARCH_URL,
        params={'q': f'{title} {primary}'},
        headers={'Authorization': f'Bearer {token}'},
        timeout=15,
    )
    resp.raise_for_status()
    hits = resp.json().get('response', {}).get('hits', [])
    if not hits:
        return None

    artists_lower = [a.lower() for a in artists]
    for hit in hits:
        result = hit['result']
        genius_artist = result['primary_artist']['name'].lower()
        if any(a in genius_artist or genius_artist in a for a in artists_lower):
            return result['url']
    return hits[0]['result']['url']


def get_lyrics(url):
    page = requests.get(url, headers=HEADERS_HTML, timeout=15)
    page.raise_for_status()
    soup = BeautifulSoup(page.text, 'html.parser')

    containers = soup.select('div[data-lyrics-container="true"]')
    if not containers:
        return ''

    parts = []
    for c in containers:
        for br in c.find_all('br'):
            br.replace_with('\n')
        parts.append(c.get_text())
    return '\n'.join(parts).strip()


def build_corpus(csv_path, n, token,
                 title_col='track_name',
                 artist_col='artists',
                 pause: float = 0.5):
    songs = load_songs(csv_path, n, title_col, artist_col)
    corpus = []
    for i, song in enumerate(songs, 1):
        label = f'{song['primary_artist']} — {song['title']}'
        try:
            url = search_song_url(song['title'], song['artists'], token)
            if not url:
                print(f'[{i}/{len(songs)}] не найдено: {label}')
                continue
            lyrics = get_lyrics(url)
            if lyrics:
                corpus.append(lyrics)
                print(f'[{i}/{len(songs)}] ок: {label}')
            else:
                print(f'[{i}/{len(songs)}] пустой текст: {label}')
        except Exception as e:
            print(f'[{i}/{len(songs)}] ошибка ({label}): {e}')
        time.sleep(pause)
    return corpus
