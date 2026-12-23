"""Recompute fixed-image scores, or score a private batch without emitting its text."""
import argparse
import json
from pathlib import Path
import unicodedata

HERE = Path(__file__).resolve().parent


def normalize(text):
    return ''.join(c.lower() for c in text if unicodedata.category(c)[0] in 'LN')


def distance(a, b):
    row = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        new = [i]
        for j, y in enumerate(b, 1):
            new.append(min(new[-1]+1, row[j]+1, row[j-1]+(x != y)))
        row = new
    return row[-1]


def proxy(text):
    return sum(0.25 if c.isascii() else 1 for c in text)


def image_tokens(width, height):
    patches = ((width+31)//32) * ((height+31)//32)
    if min(width, height) <= 0 or max(width, height) > 2048 or patches > 2500:
        raise ValueError("Supply dimensions within the benchmark high-detail limits.")
    return (patches * 6 + 4) // 5


def measure(samples):
    """Use exact submitted formatting for historical batches, plain concatenation for new ones."""
    rows = []
    for s in samples:
        ref = normalize(s['reference'])
        if not ref:
            raise ValueError('Empty reference')
        rows.append(dict(size=s['size'], chars=len(ref),
                         edits={k: distance(ref, normalize(s[k])) for k in ('raw','vision','ocr')}))
    return dict(rows=rows, text={k: sum(proxy(s[k]) for s in samples)
                                 for k in ('raw','vision','ocr')})


def report(data):
    rows = data['rows']
    n = sum(r['chars'] for r in rows)
    images = sum(image_tokens(*r['size']) for r in rows)
    text = data['text']
    result = {}
    for key in ('raw','vision','ocr'):
        edits = sum(r['edits'][key] for r in rows)
        entry = result[key] = dict(chars=n, edits=edits, match_pct=round(100*(1-edits/n), 3))
        if key == 'raw':
            continue
        skill = (HERE.parent / 'skills' / ('screen2md-'+key) / 'SKILL.md').read_text('utf8')
        skill_tokens = data['skills'][key] if 'skills' in data else proxy(skill)
        draft = text['raw'] if key == 'ocr' else 0
        total = images + skill_tokens + draft + 6*text[key]
        entry.update(images=images, skill=skill_tokens, draft=draft, output_x6=6*text[key],
                     equivalent=total, per100=round(100*total/n, 2))
        if 'seconds' in data:
            entry['seconds'] = data['seconds'][key]
    return result


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--samples', type=Path, help='Private JSON array, see README')
    args = cli.parse_args()
    if args.samples:
        batches = {'custom': measure(json.loads(args.samples.read_text('utf8')))}
    else:
        batches = json.loads((HERE/'results.json').read_text('utf8'))
    print(json.dumps({name: report(batch) for name, batch in batches.items()}, indent=2))
