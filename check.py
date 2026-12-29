"""Offline preflight for embedded, uncompressed GLB 2.0 files."""
import json
import math
import struct
import sys
from pathlib import Path


def require(ok, message):
    if not ok:
        raise ValueError(message)


def item(seq, index):
    require(type(index) is int and 0 <= index < len(seq), 'invalid reference')
    return seq[index]


def audit(raw):
    require(len(raw) >= 28 and struct.unpack_from('<4sII', raw) ==
            (b'glTF', 2, len(raw)), 'bad GLB header or length')
    n, tag = struct.unpack_from('<I4s', raw, 12)
    require(tag == b'JSON' and n % 4 == 0 and n+28 <= len(raw), 'JSON chunk')
    d = json.loads(raw[20:20+n])
    size, tag = struct.unpack_from('<I4s', raw, 20+n)
    require(tag == b'BIN\0' and size % 4 == 0 and size+n+28 == len(raw), 'BIN chunk')
    buf = memoryview(raw)[28+n:]
    require(d['asset']['version'] == '2.0' and len(d['buffers']) == 1, 'profile')
    limit = d['buffers'][0]['byteLength']
    require(0 <= size-limit <= 3 and not d.get('extensionsRequired'), 'buffer or extension')
    for obj in d['buffers'] + d.get('images', []):
        require('uri' not in obj, 'URI outside embedded profile')
    for v in d['bufferViews']:
        require(v['buffer'] == 0 and 0 <= v.get('byteOffset', 0)
                <= limit-v['byteLength'] < limit, 'view bounds')
    spans = []
    for a in d['accessors']:
        v = item(d['bufferViews'], a['bufferView'])
        unit = {5120:1,5121:1,5122:2,5123:2,5125:4,5126:4}[a['componentType']]
        width = unit * {'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}[a['type']]
        stride = v.get('byteStride', width)
        offset = a.get('byteOffset', 0)
        require('sparse' not in a and stride >= width and offset >= 0 and
                type(a['count']) is int and a['count'] > 0 and
                offset + (a['count']-1)*stride + width <= v['byteLength'], 'accessor bounds')
        spans.append((v.get('byteOffset', 0)+offset, stride))

    def values(i, fmt):
        start, step = spans[i]
        for j in range(d['accessors'][i]['count']):
            yield struct.unpack_from('<'+fmt, buf, start+j*step)

    triangles = 0
    for mesh in d['meshes']:
        for p in mesh['primitives']:
            require(p.get('mode',4) == 4, 'triangles only')
            pos = p['attributes']['POSITION']
            a = item(d['accessors'], pos)
            require(a['type']=='VEC3' and a['componentType']==5126, 'position type')
            require(all(math.isfinite(x) for xyz in values(pos,'fff') for x in xyz), 'nonfinite vertex')
            count = a['count']
            if 'indices' in p:
                i = p['indices']
                idx = item(d['accessors'], i)
                fmt = {5121:'B',5123:'H',5125:'I'}[idx['componentType']]
                require(idx['type']=='SCALAR' and all(j < count for j, in values(i,fmt)), 'index range')
                count = idx['count']
            require(count % 3 == 0, 'incomplete triangle')
            triangles += count//3
    require(triangles > 0, 'empty geometry')
    for anim in d.get('animations', []):
        for ch in anim['channels']:
            item(d['nodes'], ch['target']['node'])
            s = item(anim['samplers'], ch['sampler'])
            t = item(d['accessors'], s['input'])
            y = item(d['accessors'], s['output'])
            require(t['type']=='SCALAR' and t['componentType']==5126, 'time format')
            previous = -1
            for second, in values(s['input'],'f'):
                require(math.isfinite(second) and second >= 0 and second > previous, 'key time')
                previous = second
            if ch['target']['path'] != 'weights':
                factor = 3 if s.get('interpolation')=='CUBICSPLINE' else 1
                require(y['count']==factor*t['count'], 'key count')
    return dict(triangles=triangles, meshes=len(d['meshes']), clips=len(d.get('animations', [])))


if __name__ == '__main__':
    if len(sys.argv) != 2:
        sys.exit('Usage: python3 check.py FILE.glb')
    try:
        print(json.dumps(audit(Path(sys.argv[1]).read_bytes())))
    except (OSError, ValueError, LookupError, TypeError, AttributeError, struct.error, RecursionError) as e:
        sys.exit('Invalid or unsupported GLB: '+str(e))
