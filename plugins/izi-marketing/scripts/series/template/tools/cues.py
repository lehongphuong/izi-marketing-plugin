"""beats.json → out/cues.json for core/render/srt.py: every spoken / printed line (box, balloon, shout) as a subtitle, "Speaker: text".
Cues may not overlap: a cue is cut at the start of the next one; if that leaves it shorter than 1.2 s it is folded into the next cue.
A line with "merge_prev": true (beats.py option) is joined to the previous cue instead of starting its own."""
import json, os
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BJ = json.load(open(os.path.join(HERE, 'beats.json'), encoding='utf-8'))
cues = []
for l in sorted(BJ['lines'], key=lambda l: l['t0']):
    if l['kind'] not in ('box', 'balloon', 'shout'): continue
    txt = l['text'].replace('|', ' ')
    if l.get('merge_prev') and cues:
        cues[-1]['text'] += ' ' + txt; cues[-1]['t1'] = max(cues[-1]['t1'], l['t1']); continue
    who = l.get('who')
    cues.append({'t0': l['t0'], 't1': l['t1'], 'text': (f"{who}: " if who else '') + txt})
out = []
for i, c in enumerate(cues):
    nxt = cues[i + 1] if i + 1 < len(cues) else None
    if nxt and c['t1'] > nxt['t0']:
        if nxt['t0'] - c['t0'] < 1.2:
            nxt['text'] = c['text'] + ' — ' + nxt['text']; nxt['t0'] = c['t0']; continue
        c['t1'] = nxt['t0']
    out.append(c)
os.makedirs(os.path.join(HERE, 'out'), exist_ok=True)
json.dump(out, open(os.path.join(HERE, 'out', 'cues.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(len(out), 'cues')
