"""Searchable Telugu and romanized Ramayana episode titles and YouTube metadata."""
import json
import re
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parent
EPISODES = json.loads((ROOT/'ramayana_topics.json').read_text(encoding='utf8'))
BY_NUMBER = {item['number']: item for item in EPISODES}

CHARACTERS = {
    'Rama', 'Sita', 'Lakshmana', 'Dasharatha', 'Kaikeyi', 'Bharata',
    'Vishwamitra', 'Janaka', 'Parashurama', 'Ahalya', 'Ravana', 'Hanuman',
    'Sugreeva', 'Vali', 'Jatayu', 'Vibhishana', 'Indrajit', 'Kumbhakarna',
    'Shabari', 'Lava', 'Kusha',
}


def name(number):
    return BY_NUMBER[number]['title'] if number in BY_NUMBER else f'Episode {number}'


def spoken_name(number):
    return BY_NUMBER[number]['title_te'] if number in BY_NUMBER else f'భాగం {number}'


@lru_cache(maxsize=1)
def scripts():
    return json.loads((ROOT/'ramayana_te.json').read_text(encoding='utf8'))


def discover(numbers, kind):
    items = [BY_NUMBER[n] for n in numbers]
    topics = [item['topic'] for item in items]
    people = list(dict.fromkeys(
        word for topic in topics
        for word in re.findall(r'[A-Z][a-z]+', topic)
        if word in CHARACTERS
    ))
    medium = {'short': 'TeluguShorts', 'reel': 'TeluguReels',
              'compilation': 'TeluguStories'}[kind]
    hashtags = ['రామాయణం', 'Ramayanam', medium, *(people[:2] or ['TeluguMythology'])]
    tags = ['RamayanamTeluguKathalu', 'Ramayana in Telugu', 'రామాయణం',
            'Telugu mythology', *people[:4], *topics[:3],
            *(name(n) for n in numbers), *(spoken_name(n) for n in numbers)]
    tags = list(dict.fromkeys(tags))
    while sum(len(tag) + 3 for tag in tags) > 450:
        tags.pop()
    return items[0]['hook'], ' '.join('#' + tag for tag in hashtags), tags


def short_metadata(number, paired):
    numbers = [number, number + 1] if paired else [number]
    labels = ' · '.join(spoken_name(n) for n in numbers)
    span = '–'.join(f'{n:02d}' for n in numbers)
    title = f'{labels} | Ramayanam Telugu {span} #Shorts'
    if len(title) > 100:
        title = f'{spoken_name(number)} | Ramayanam {span} #Shorts'
    hook, hashtags, tags = discover(numbers, 'short')
    episodes = '\n'.join(f'{n}. {name(n)} · {spoken_name(n)}' for n in numbers)
    description = (
        f'{hook}\n\nRamayanam · Telugu audio · English captions\n'
        f'{episodes}\n\n{hashtags}'
    )
    return title, description, tags


def chapters_metadata(chapters):
    numbers = [number for _, number, _ in chapters]
    if len(numbers) == 1:
        label = f'Episode {numbers[0]}'
    elif numbers == list(range(numbers[0], numbers[-1] + 1)):
        label = f'Episodes {numbers[0]}–{numbers[-1]}'
    else:
        label = 'Selected episodes'
    hook, hashtags, tags = discover(numbers, 'compilation')
    title = f'{spoken_name(numbers[0])} | Ramayanam Telugu | {label}'
    if len(title) > 100:
        title = f'Ramayanam Telugu | {label}'
    times = '\n'.join(
        f'{stamp} {number}. {name(number)} · {spoken_name(number)}'
        for stamp, number, _ in chapters
    )
    description = (
        f'{hook}\n\nRamayanam · Telugu audio · {label}\n\n'
        f'{times}\n\n{hashtags}'
    )
    return title, description, tags
