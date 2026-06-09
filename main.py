import os
import argparse

from dotenv import load_dotenv

from parser import build_corpus
from model1 import NGramModel


load_dotenv()

CORPUS_SEP = '\n\n===SONG===\n\n'


def save_corpus(corpus, path):
    with open(path, 'w', encoding='utf-8') as f:
        f.write(CORPUS_SEP.join(corpus))


def load_corpus(path):
    with open(path, encoding='utf-8') as f:
        return f.read().split(CORPUS_SEP)

def main():
    parser = argparse.ArgumentParser(description='Генерация текста песни n-gram моделью')
    parser.add_argument('--csv', default='spotify_songs.csv', help='путь к таблице Spotify')
    parser.add_argument('--n-songs', type=int, default=100, help='сколько песен взять')
    parser.add_argument('--order', type=int, default=3, help='порядок n-gram (2-4)')
    parser.add_argument('--title-col', default='track_name')
    parser.add_argument('--artist-col', default='artists')
    parser.add_argument('--temperature', type=float, default=0.8)
    parser.add_argument('--max-tokens', type=int, default=200)
    parser.add_argument('--cache', default='corpus.txt', help='файл кэша корпуса')
    args = parser.parse_args()

    if os.path.exists(args.cache):
        print(f'Загружаю корпус из кэша {args.cache}')
        corpus = load_corpus(args.cache)
    else:
        token = os.environ.get('GENIUS_TOKEN')
        if not token:
            raise SystemExit('Установите переменную окружения GENIUS_TOKEN')
        print('Собираю тексты песен через Genius...')
        corpus = build_corpus(
            args.csv, args.n_songs, token,
            title_col=args.title_col, artist_col=args.artist_col,
        )
        if not corpus:
            raise SystemExit('Не удалось собрать ни одного текста')
        save_corpus(corpus, args.cache)
        print(f'Сохранил {len(corpus)} песен в {args.cache}')

    # 2. Обучение
    print(f'Обучаю n-gram модель (order={args.order}) на {len(corpus)} песнях...')
    model = NGramModel(n=args.order)
    model.train(corpus)
    print(f'Контекстов в модели: {len(model.model)}')

    # 3. Генерация
    print('\n--- Сгенерированный текст ---\n')
    print(model.generate(max_tokens=args.max_tokens, temperature=args.temperature))


if __name__ == '__main__':
    main()
