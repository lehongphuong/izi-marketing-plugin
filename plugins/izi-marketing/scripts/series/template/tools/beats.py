"""beats.py — the one source of time for film.js, mix.py, cues.py, meta.py: writes beats.json from the shot list SC and the lines L below.
Edit here, then run: python3 tools/beats.py

SC: scenes in order (id, seconds). Required ids: 'recap' first (except the season opener, episode.json e == 1), 'black' (0.4 s) and
'stamp' last. The scene right before 'black' is the cliffhanger frame.
L: (id, kind, scene, text, char, voice offset or None, lettering offset, lettering end offset or None[, {options}])
   kind: balloon | box | shout. text: '|' breaks a lettering line. char: the speaker's character id (characters/<id>.md) or None.
   voice offset (s from the scene start) places voice/<id>.wav; lettering stays up to the scene end unless an end offset is given.
   options: {'room': True} small reverb on the voice (flashback); {'merge_prev': True} subtitle joined to the previous cue.
The standard lines are added from episode.json: 'lab' (corner label, frame 0), 'stamp', 'next', 'sign'.
"""
import json, os, re

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EP = json.load(open(os.path.join(HERE, 'episode.json'), encoding='utf-8'))
SER = EP.get('series', {})

# ── the episode (template sample: 3 scenes + recap / black / stamp) ──
BPM = 92
SC = [('recap', 1.80), ('a', 2.80), ('b', 2.90), ('c', 2.70), ('black', 0.40), ('stamp', 2.10)]
L = [
    ('a1', 'balloon', 'a', 'Hôm nay|trời đẹp quá.', 'aa', .25, .15, None),
    ('b1', 'balloon', 'b', 'Khoan đã…|cái gì kia?', 'bb', .30, .20, None),
    ('c1', 'box', 'c', 'Và rồi|cửa mở ra.', None, None, .15, None),
]
SILENCE = ['c']             # scenes with the music cut (tension); mix.py keeps foley and voice
POSTER = 'b'                # scene whose middle frame is the poster (an evidence frame, never the punchline)


# ── nothing to edit below ──
def lab(kind, **v):
    t = (SER.get('labels') or {}).get(kind, '')
    t = t.replace('{TITLE}', SER.get('title_upper') or (SER.get('title') or '').upper()).replace('{title}', str(v.get('title', '')))
    return t.replace('{n}', str(v.get('n', ''))).replace('{k}', str(v.get('k', '')))


def names():
    lib = os.path.normpath(os.path.join(HERE, EP.get('library') or '../../series/library'))
    res = {}
    cdir = os.path.join(os.path.dirname(lib), 'characters')
    if os.path.isdir(cdir):
        for f in os.listdir(cdir):
            if not f.endswith('.md'): continue
            first = open(os.path.join(cdir, f), encoding='utf-8').readline()
            if first.startswith('# '): res[f[:-3]] = re.split(r'\s+[—–-]\s+', first[2:].strip(), maxsplit=1)[0].strip()
    return res


ids = [s for s, _ in SC]
assert len(set(ids)) == len(ids), 'scene ids must be unique'
assert ids[-1] == 'stamp' and 'black' in ids and ids.index('black') == len(ids) - 2, "SC must end with ('black', 0.4), ('stamp', …)"
cuts, scenes, t = {}, [], 0.0
for k, d in SC:
    cuts[k] = round(t, 3); scenes.append({'id': k, 't0': round(t, 3), 't1': round(t + d, 3)}); t += d
DUR = round(t, 3)
end = {s['id']: s['t1'] for s in scenes}
N, NAMES = EP.get('n', 1), names()
second = scenes[1]['id'] if len(scenes) > 1 and scenes[0]['id'] == 'recap' else scenes[0]['id']
lines = [{'id': 'lab', 'kind': 'label', 'text': lab('corner', n=N), 't0': 0.0, 't1': end[second]}]
voice = []
for row in L:
    i, kind, sc, txt, ch, v, b, e = row[:8]
    opt = row[8] if len(row) > 8 else {}
    d = {'id': i, 'kind': kind, 'text': txt, 't0': round(cuts[sc] + b, 3), 't1': round(cuts[sc] + e, 3) if e is not None else end[sc]}
    if ch: d['char'] = ch; d['who'] = NAMES.get(ch, ch)
    if opt.get('merge_prev'): d['merge_prev'] = True
    lines.append(d)
    if v is not None: voice.append({'id': i, 't': round(cuts[sc] + v, 3), **({'char': ch} if ch else {}), **({'room': True} if opt.get('room') else {})})
ts = cuts['stamp']
nxt = EP.get('next') or {}
lines += [{'id': 'stamp', 'kind': 'stamp', 'text': lab('stamp', n=N), 't0': ts, 't1': DUR},
          {'id': 'next', 'kind': 'next', 'text': lab('next', n=nxt.get('n', N + 1), title=nxt.get('title', '')), 't0': round(ts + .3, 3), 't1': DUR},
          {'id': 'sign', 'kind': 'sign', 'text': SER.get('sign', ''), 't0': round(ts + .3, 3), 't1': DUR}]
cliff = scenes[ids.index('black') - 1]
BJ = {'_note': f"{EP.get('id', '')} \"{EP.get('title', '')}\". Times in seconds, written by tools/beats.py.",
      'bpm': BPM, 'dur': DUR, 'cuts': cuts, 'scenes': scenes,
      'recap': [cuts['recap'], end['recap']] if 'recap' in cuts else None, 'cliff_t': cliff['t0'],
      'black': [cuts['black'], end['black']], 'stamp_t': ts, 'poster': round((cuts[POSTER] + end[POSTER]) / 2, 3) if POSTER in cuts else None,
      'silence': [[cuts[s], end[s]] for s in SILENCE if s in cuts], 'fade_out': [round(DUR - .5, 3), DUR], 'lines': lines, 'voice': voice}
json.dump(BJ, open(os.path.join(HERE, 'beats.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('dur', DUR, {k: v for k, v in cuts.items()})
