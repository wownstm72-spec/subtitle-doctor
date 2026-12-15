import io
import json
import random
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

import subtitle_doctor as sd

ONE = '1\n00:00:01,000 --> 00:00:03,000\n  안녕  \n世界  \n'


class Regression(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.src = Path(temp.name) / 'input.srt'
        self.dst = self.src.with_name('new.srt')
        self.src.write_bytes(ONE.encode())

    def cli(self, *args):
        buf = io.StringIO()
        with redirect_stdout(buf):
            code = sd.main(['--json', str(self.src), *map(str, args)])
        rows = json.loads(buf.getvalue())
        self.assertEqual(code, max(row['status'] for row in rows))
        return rows[0]

    def test_no_join(self):
        self.assertTrue(sd.parse(ONE + ONE)[1])

    def test_whitespace(self):
        self.assertEqual(sd.serialize(sd.parse(ONE)[0]), ONE)

    def test_nested(self):
        cues = [sd.Cue(i, a, b, 'x') for i, (a, b) in
                enumerate([(0, 10), (1, 2), (3, 4)], 1)]
        self.assertEqual(len(sd.inspect(cues)), 2)

    def test_reversed_disjoint(self):
        self.assertEqual(len(sd.inspect([sd.Cue(1, 3, 4, 'a'), sd.Cue(2, 1, 2, 'b')])), 1)

    def test_malformed_refuses_partial(self):
        self.src.write_bytes((ONE + '\nbad').encode())
        self.assertEqual(self.cli('--fix', self.dst)['status'], 2)
        self.assertFalse(self.dst.exists())

    def test_preview(self):
        self.src.write_bytes(Path('examples/demo.srt').read_bytes())
        row = self.cli('--preview', '--trim-overlaps')
        self.assertEqual(row['changes'][0]['new_end_ms'], 2500)
        self.assertEqual(list(self.src.parent.iterdir()), [self.src])

    def test_requires_consent(self):
        self.src.write_bytes(Path('examples/demo.srt').read_bytes())
        self.assertEqual(self.cli('--fix', self.dst)['status'], 1)
        self.assertFalse(self.dst.exists())

    def test_batch(self):
        self.assertEqual(self.cli(self.dst)['status'], 0)

    def test_no_text_in_report(self):
        self.assertNotIn('안녕', str(self.cli()))

    def test_bad_encoding(self):
        self.src.write_bytes(b'\xff')
        self.assertEqual(self.cli()['status'], 2)

    def test_limit(self):
        self.src.write_bytes(b'x' * (sd.LIMIT + 1))
        self.assertEqual(self.cli()['status'], 2)

    def test_alias(self):
        self.assertEqual(self.cli('--fix', self.src)['status'], 2)
        self.assertEqual(self.src.read_bytes(), ONE.encode())

    def test_symlink(self):
        try:
            self.dst.symlink_to(self.src)
        except OSError:
            self.skipTest('symlinks unavailable')
        self.assertEqual(self.cli('--fix', self.dst)['status'], 2)
        self.assertEqual(self.src.read_bytes(), ONE.encode())

    def test_round_trips(self):
        rng = random.Random(42)
        for _ in range(500):
            cues = [sd.Cue(i, t, t + rng.randint(1, 8000), '日\n밤 ')
                    for i, t in enumerate(rng.sample(range(30000), 16))]
            fixed = sd.repair(cues, True)
            self.assertEqual(sd.parse(sd.serialize(fixed)), (fixed, []))
            self.assertEqual(sd.repair(fixed, True), fixed)
            self.assertFalse(sd.inspect(fixed))
