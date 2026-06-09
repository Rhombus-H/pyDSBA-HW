import random
import re
from collections import defaultdict, Counter

START = '<s>'
END = '</s>'


class NGramModel:
    def __init__(self, n=3):
        if n < 2:
            raise ValueError('n должно быть >= 2 (n=2 — биграммы, n=3 — триграммы)')
        self.n = n
        self.model = defaultdict(Counter)
        self.starts = []

    @staticmethod
    def tokenize(text):
        text = text.lower()
        tokens = re.findall(r"[a-zа-яё']+|[.,!?;:()\-]|\n", text)
        return tokens

    def train(self, documents):
        for doc in documents:
            tokens = self.tokenize(doc)
            if len(tokens) < 1:
                continue
            padded = [START] * (self.n - 1) + tokens + [END]
            self.starts.append(tuple(padded[: self.n - 1]))
            for i in range(len(padded) - self.n + 1):
                context = tuple(padded[i: i + self.n - 1])
                next_token = padded[i + self.n - 1]
                self.model[context][next_token] += 1

    def sample(self, counter, temperature):
        tokens = list(counter.keys())
        counts = list(counter.values())
        if temperature == 1.0:
            weights = counts
        else:
            weights = [c ** (1.0 / temperature) for c in counts]
        return random.choices(tokens, weights=weights, k=1)[0]

    def generate(self, max_tokens=200, temperature=1.0,
                 seed=None):
        if not self.model:
            raise RuntimeError('Модель не обучена — сначала вызовите train().')

        if seed:
            seed_tokens = self.tokenize(seed)
            context = tuple(([START] * (self.n - 1) + seed_tokens)[-(self.n - 1):])
            result = seed_tokens[:]
        else:
            context = random.choice(self.starts) if self.starts else \
                random.choice(list(self.model.keys()))
            result = [t for t in context if t != START]

        for _ in range(max_tokens):
            if context not in self.model:
                context = random.choice(self.starts)
                continue
            next_token = self.sample(self.model[context], temperature)
            if next_token == END:
                break
            result.append(next_token)
            context = tuple((list(context) + [next_token])[-(self.n - 1):])

        return self.detokenize(result)

    @staticmethod
    def detokenize(tokens):
        out = ''
        for tok in tokens:
            if tok == '\n':
                out = out.rstrip(' ') + '\n'
            elif tok in '.,!?;:)':
                out = out.rstrip(' ') + tok + ' '
            elif tok in '(-':
                out += tok
            else:
                out += tok + ' '
        return out.strip()
