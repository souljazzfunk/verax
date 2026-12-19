"""Collect every bilingual line (id -> {speaker, ja, en, tag}) from the writer YAML files."""
import yaml, glob, os
HERE = os.path.dirname(os.path.abspath(__file__))
SCENES = os.path.join(HERE, '..', 'scenes')

def collect():
    out = {}
    def walk(n):
        if isinstance(n, dict):
            if 'id' in n and 'ja' in n and 'en' in n and isinstance(n['ja'], str):
                if n['id'] in out:
                    raise SystemExit(f"duplicate line id {n['id']}")
                out[n['id']] = {'speaker': n.get('speaker', 'narr'), 'ja': n['ja'], 'en': n['en'], 'tag': n.get('tag')}
            for v in n.values(): walk(v)
        elif isinstance(n, list):
            for v in n: walk(v)
    for f in sorted(glob.glob(os.path.join(SCENES, '*.yaml'))):
        walk(yaml.safe_load(open(f)))
    return out

if __name__ == '__main__':
    L = collect(); print(len(L), 'lines')
