import json
import struct
import unittest
from pathlib import Path
from check import audit

raw = Path(__file__).with_name('avatar.glb').read_bytes()
end = 20 + struct.unpack_from('<I', raw, 12)[0]
doc = json.loads(raw[20:end])


def patch(accessor, fmt, value):
    a = doc['accessors'][accessor]
    v = doc['bufferViews'][a['bufferView']]
    data = bytearray(raw)
    struct.pack_into('<'+fmt, data, end+8+v.get('byteOffset',0)+a.get('byteOffset',0), value)
    return data


class Lab(unittest.TestCase):
    def test_asset(self):
        self.assertEqual(audit(raw)['clips'], 1)

    def test_short(self):
        self.assertRaisesRegex(ValueError, 'header', audit, raw[:-4])

    def test_vertex(self):
        i = doc['meshes'][0]['primitives'][0]['attributes']['POSITION']
        self.assertRaisesRegex(ValueError, 'nonfinite', audit, patch(i,'f',float('nan')))

    def test_index(self):
        i = doc['meshes'][0]['primitives'][0]['indices']
        fmt = {5121:'B',5123:'H',5125:'I'}[doc['accessors'][i]['componentType']]
        self.assertRaisesRegex(ValueError, 'index range', audit, patch(i,fmt,2**(8*struct.calcsize(fmt))-1))

    def test_keys(self):
        i = doc['animations'][0]['samplers'][0]['input']
        self.assertRaisesRegex(ValueError, 'key time', audit, patch(i,'f',2.0))
