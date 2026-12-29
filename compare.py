"""Reproducible Godot runtime import comparisons. Exit 0 same, 1 changed, 2 error."""
import argparse
import json
import subprocess
import tempfile
from pathlib import Path
from check import audit

ROOT = Path(__file__).resolve().parent


def scan(path, engine='godot'):
    raw = Path(path).read_bytes()
    geometry = audit(raw)
    with tempfile.TemporaryDirectory() as work:
        source = Path(work)/'input.glb'
        source.write_bytes(raw)
        output = Path(work)/'result.json'
        proc = subprocess.run([engine,'--headless','--path',str(ROOT),'--script',
                               'res://scan.gd','--',str(source),str(output)],
                              capture_output=True, timeout=60, text=True)
        if proc.returncode or 'SCRIPT ERROR:' in proc.stderr or not output.exists():
            raise ValueError(proc.stderr[-800:] or 'Import failed')
        data = json.loads(output.read_text())
        if not data:
            raise ValueError('No nodes imported')
        data.update({'@geometry/'+k:v for k,v in geometry.items()})
        return data


def diff(before, after):
    return [{'field':k,'before':before.get(k),'after':after.get(k)}
            for k in sorted(before.keys() | after.keys()) if before.get(k)!=after.get(k)]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('file', type=Path)
    parser.add_argument('--godot',default='godot')
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument('--record',type=Path)
    group.add_argument('--against',type=Path)
    args = parser.parse_args()
    try:
        current = scan(args.file,args.godot)
        if args.record:
            with args.record.open('x') as out:
                json.dump(current,out,indent=2,sort_keys=True)
            print(json.dumps({'recorded':len(current)}))
            return 0
        changes = diff(json.loads(args.against.read_text()),current)
        print(json.dumps({'changes':changes},indent=2))
        return int(bool(changes))
    except Exception as exc:
        print(json.dumps({'error':str(exc)}))
        return 2


if __name__ == '__main__':
    raise SystemExit(main())
