import json, re, sys
from pathlib import Path

M = {'happy': 'yay wonderful delighted celebrate glad sunshine',
 'sad': 'sorry hug comfort gentle tissues heart',
 'tired': 'rest nap cozy recharge cheer pillow',
 'anxious': 'breathe steady safe calm slowly grounded',
 'angry': 'vent unfair fuming rant frustrating steam',
 'excited': 'thrilling buzzing woohoo eager ecstatic hype',
 'lonely': 'company together friend beside alone visit',
 'bored': 'game puzzle adventure explore riddle quest'}
W = lambda t: re.findall(r'[^\W_]+', t)
N = lambda t: [w for w in W(t) if w[0].isupper() and w != 'I']

def main():
    a = sys.argv[1:]
    ind = a[0] if a else '/input'
    outd = a[1] if len(a) > 1 else '/output'
    f = sorted(Path(ind).glob('*.in'))[0]
    d = json.loads(f.read_text(encoding='utf-8'))
    name, mood, hist, msg = d['name'], d['mood'], d['history'], d['message']
    mw = {w.lower() for w in W(msg) if len(w) > 2}
    rec, seen = [], set()
    for h in hist:
        if h.startswith('user: ') and mw & {w.lower() for w in W(h[6:]) if len(w) > 2}:
            for n in N(h[6:]):
                if n not in seen:
                    seen.add(n)
                    rec.append(n)
    rem, rseen = [], set()
    for n in N(msg):
        if n not in rseen:
            rseen.add(n)
            rem.append('mentioned ' + n)
    last = ''
    for h in reversed(hist):
        if h.startswith('companion: '):
            last = h[11:]
            break
    r = name + ', ' + M[mood].split()[0] + '! '
    r += ('i remember ' + ' and '.join(rec) + '.') if rec else 'tell me more.'
    if len(r) > 395 and rec:  # keep under the 400-char cap: drop the framing words
        r = name + ', ' + M[mood].split()[0] + '! ' + ' '.join(rec) + '.'
    while len(r) > 400 and rec:  # last resort: drop trailing recalled names
        rec = rec[:-1]
        r = name + ', ' + M[mood].split()[0] + '! ' + ' '.join(rec) + '.'
    while [w.lower() for w in W(r)] == [w.lower() for w in W(last)]:
        r += ' again.'
    o = Path(outd) / (f.stem + '.out')
    o.parent.mkdir(parents=True, exist_ok=True)
    o.write_text(json.dumps({'reply': r, 'remember': rem[:10]}, ensure_ascii=False) + '\n', encoding='utf-8')

main()
