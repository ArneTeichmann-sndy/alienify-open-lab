"""Run two actual Godot editor imports in an isolated temporary project."""
import argparse
import json
from pathlib import Path
import subprocess
import tempfile
import shutil
import os
from compare import ROOT, diff
from check import audit


def pair(first, second, engine='godot'):
    snapshots = []
    with tempfile.TemporaryDirectory() as work:
        root = Path(work)
        (root/'project.godot').write_text('config_version=5\n[application]\nconfig/name="Import comparison"\n[rendering]\nrenderer/rendering_method="gl_compatibility"\n')
        for script in ('inspect_asset.gd','editor_scan.gd'):
            shutil.copyfile(ROOT/script,root/script)
        target = root/'fixture.glb'
        for file in (first,second):
            raw = Path(file).read_bytes()
            audit(raw)
            prior = target.stat().st_mtime if target.exists() else None
            target.write_bytes(raw)
            if prior is not None:
                os.utime(target,(prior+3, prior+3))
            report = root/'report.json'
            report.unlink(missing_ok=True)
            for args in (['--import'],['--script','res://editor_scan.gd']):
                result = subprocess.run([engine,'--headless','--path',work,*args],
                                        capture_output=True,text=True,timeout=90)
                if result.returncode or 'ERROR:' in result.stderr:
                    raise RuntimeError(result.stderr[-800:] or 'Editor failed')
            snapshot = json.loads(report.read_text())
            if not snapshot:
                raise RuntimeError('Empty scene')
            snapshots.append(snapshot)
    return diff(*snapshots)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('before')
    parser.add_argument('after')
    parser.add_argument('--godot',default='godot')
    args = parser.parse_args()
    try:
        changes = pair(args.before,args.after,args.godot)
        print(json.dumps({'changes':changes},indent=2))
        raise SystemExit(int(bool(changes)))
    except Exception as exc:
        print(json.dumps({'error':str(exc)}))
        raise SystemExit(2)
