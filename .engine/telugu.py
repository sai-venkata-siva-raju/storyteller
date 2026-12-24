"""Telugu dialogue in shot order. The English source still drives captions and staging."""
import hashlib
import json
import os
import re
import sys
from functools import lru_cache
from get_telugu import ROOT, MODEL

CAST = {
    'narrator': ('Pranay', 41), 'shantanu': ('Srinivas', 72),
    'vyasa': ('Srinivas', 19), 'ganga': ('Sravani', 93),
    'satyavati': ('Lakshmi', 88), 'devavrata': ('Karthik', 31),
    'bhishma': ('Karthik', 31), 'fisherman': ('Pranay', 52),
    'gandharva': ('Srinivas', 37), 'amba': ('Bhavana', 51),
    'kunti': ('Lakshmi', 29), 'madri': ('Sravani', 36),
    'gandhari': ('Lakshmi', 88), 'draupadi': ('Bhavana', 68),
    'krishna': ('Srinivas', 83), 'arjuna': ('Karthik', 46),
    'elder': ('Srinivas', 64), 'drona': ('Srinivas', 20),
    'dhritarashtra': ('Srinivas', 29), 'bhima': ('Srinivas', 51),
    'rama': ('Srinivas', 72), 'sita': ('Sravani', 93),
    'lakshmana': ('Karthik', 31), 'dasharatha': ('Srinivas', 72),
    'kausalya': ('Lakshmi', 29), 'kaikeyi': ('Lakshmi', 88),
    'bharata': ('Srinivas', 64), 'shatrughna': ('Karthik', 46),
    'vishwamitra': ('Srinivas', 20), 'janaka': ('Srinivas', 52),
    'parashurama': ('Pranay', 52), 'ahalya': ('Bhavana', 51),
    'surpanakha': ('Bhavana', 51), 'maricha': ('Srinivas', 37),
    'ravana': ('Srinivas', 19), 'jatayu': ('Srinivas', 64),
    'kabandha': ('Srinivas', 51), 'sabari': ('Sravani', 36),
    'sugreeva': ('Karthik', 46), 'vali': ('Srinivas', 51),
    'hanuman': ('Pranay', 41), 'jambavan': ('Srinivas', 64),
    'angada': ('Karthik', 46), 'tara': ('Lakshmi', 88),
    'sampati': ('Srinivas', 64), 'vibhishana': ('Pranay', 52),
    'indrajit': ('Karthik', 31), 'kumbhakarna': ('Srinivas', 51),
    'mandodari': ('Sravani', 36), 'agastya': ('Srinivas', 20),
    'lava': ('Karthik', 31), 'kusha': ('Srinivas', 64),
    'rishi': ('Srinivas', 64), 'brahma': ('Pranay', 52),
    'valmiki': ('Srinivas', 64), 'narada': ('Srinivas', 64),
    'agni': ('Pranay', 52), 'guha': ('Srinivas', 52),
    'manthara': ('Bhavana', 51), 'tataka': ('Sravani', 36),
    'khara': ('Srinivas', 51), 'nala': ('Karthik', 46),
}


@lru_cache(maxsize=1)
def script():
    return json.loads((ROOT/'ramayana_te.json').read_text(encoding='utf8'))


def lines(number, beats):
    entry = script()[str(number)]
    source = '\n'.join(b[3] for b in beats)
    if hashlib.sha256(source.encode()).hexdigest() != entry['source'] or len(entry['lines']) != len(beats):
        raise ValueError(f'Update Telugu dialogue for chapter {number} before rendering')
    for text in entry['lines']:
        if not re.search('[అ-హ]', text) or re.search('[a-zA-Z]', text):
            raise ValueError(f'Invalid Telugu dialogue in chapter {number}: {text}')
    return entry['lines']


@lru_cache(maxsize=1)
def engine():
    import onnxruntime
    onnxruntime.disable_telemetry_events()
    sys.path.insert(0, str(MODEL))
    from hima_onnx import OnnxTTS
    return OnnxTTS(str(MODEL), threads=min(os.cpu_count() or 2, 2 if os.getenv('GITHUB_ACTIONS') else 4))


def speak(line, speaker, path):
    import numpy as np
    voice, seed = CAST.get(speaker, ('Karthik', 47))
    model = engine()
    letters = sum('ఀ' <= c <= '౿' for c in line)
    for attempt in range(4):
        audio = model.say(line, voice=voice, seed=seed+attempt, pause=.22)
        if len(audio) and np.isfinite(audio).all() and np.max(np.abs(audio)) > .02:
            active = np.flatnonzero(np.abs(audio) > .008)
            duration = (active[-1]-active[0])/24000
            if .032*letters < duration < max(2.5,.19*letters) and np.diff(active).max(initial=0) < 24000:
                model.save(audio, str(path))
                return
    raise ValueError(f'No clean Telugu take for {speaker}: {line}')
