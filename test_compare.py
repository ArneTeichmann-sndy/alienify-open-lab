"""Generate valid synthetic mutations in memory. Each mutation changes one property."""
import json
from pathlib import Path
import tempfile
import struct
import unittest
from compare import scan, diff, ROOT
from reimport import pair

ORIGINAL = ROOT/'avatar.glb'


def change(kind):
    data = ORIGINAL.read_bytes()
    end = 20+struct.unpack_from('<I',data,12)[0]
    doc = json.loads(data[20:end])
    binary = data[end:]
    head = next(n for n in doc['nodes'] if n['name']=='Head')
    surface = doc['meshes'][head['mesh']]['primitives'][0]
    material = doc['materials'][surface['material']]
    if kind=='rename':
        head['name']='Skull'
    elif kind=='scale':
        head['scale']=[1.05]*3
    elif kind=='offset':
        head['translation'][1]+=.15
    elif kind=='material':
        material['name']='Ceramic'
    elif kind=='tint':
        material['pbrMetallicRoughness']['baseColorFactor']=[.5,.4,.8,1]
    elif kind=='binding':
        surface['material']=(surface['material']+1)%len(doc['materials'])
    elif kind=='clip':
        doc['animations'][0]['name']='Glance'
    elif kind=='removed':
        del doc['animations']
    elif kind=='retarget':
        doc['animations'][0]['channels'][0]['target']['node']=next(i for i,n in enumerate(doc['nodes']) if n['name']=='Core')
    elif kind=='metadata':
        doc['asset']['generator']='fixture'
    else:
        raise ValueError(kind)
    header = json.dumps(doc).encode()
    header += b' '*(-len(header)%4)
    return struct.pack('<4sIII4s',b'glTF',2,20+len(header)+len(binary),len(header),b'JSON')+header+binary


class Runtime(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.before = scan(ORIGINAL)

    def test_same(self):
        self.assertEqual(diff(self.before,scan(ORIGINAL)),[])


def make_test(kind, expected):
    def run(self):
        with tempfile.TemporaryDirectory() as work:
            test = Path(work)/'fixture.glb'
            test.write_bytes(change(kind))
            changes = diff(self.before,scan(test))
            if expected:
                self.assertTrue(any(expected in c['field'] for c in changes),changes)
            else:
                self.assertEqual([],changes)
    return run


for name,field in dict(rename='Skull',scale='Head/@transform',offset='Head/@transform',
                       material='@surface',tint='@surface',binding='Head/@surface',
                       clip='Glance',removed='@clip',retarget='/track/',metadata=None).items():
    setattr(Runtime,'test_'+name,make_test(name,field))


class Editor(unittest.TestCase):
    def test_editor_reimport(self):
        changes = pair(ORIGINAL,ROOT/'variant.glb')
        fields = [c['field'] for c in changes]
        self.assertIn('Head/@transform',fields)
        self.assertIn('Head/@surface/0',fields)

    def test_editor_same(self):
        self.assertEqual(pair(ORIGINAL,ORIGINAL),[])
