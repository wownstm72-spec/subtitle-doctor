import unittest
import tempfile
from pathlib import Path
from subtitle_doctor import parse, inspect, repair, serialize, parse_stamp, main

SAMPLE='2\n00:00:01,000 --> 00:00:03,000\n안녕\n\n5\n00:00:02,000 --> 00:00:04,000\n世界\n'
class SubtitleTests(unittest.TestCase):
    def test_unicode(self):
        cues, errors=parse(SAMPLE)
        self.assertFalse(errors)
        self.assertIn('世界',serialize(cues))
    def test_overlap(self):
        cues,_=parse(SAMPLE)
        self.assertTrue(any('overlap' in x for x in inspect(cues)))
        self.assertFalse(inspect(repair(cues,True)))
    def test_no_implicit_trim(self):
        cues,_=parse(SAMPLE)
        self.assertEqual(repair(cues)[0].end,3000)
    def test_bad_stamp(self):
        with self.assertRaises(ValueError): parse_stamp('00:70:00,000')
    def test_invalid_duration(self):
        self.assertTrue(parse('1\n00:00:03,000 --> 00:00:01,000\nHi')[1])
    def test_same_start(self):
        cues,_=parse(SAMPLE.replace('00:00:02,000','00:00:01,000'))
        with self.assertRaises(ValueError): repair(cues,True)
    def test_order(self):
        cues,_=parse(SAMPLE)
        self.assertEqual(repair(cues[::-1],True)[0].start,1000)
    def test_empty(self):
        self.assertTrue(parse('')[1])
    def test_preserve_input(self):
        with tempfile.TemporaryDirectory() as d:
            source=Path(d)/'in.srt'; output=Path(d)/'out.srt'; source.write_text(SAMPLE,encoding='utf-8')
            self.assertEqual(main([str(source),'--fix',str(output),'--trim-overlaps']),0)
            self.assertEqual(source.read_text(encoding='utf-8'),SAMPLE)
            self.assertEqual(main([str(source),'--fix',str(output),'--trim-overlaps']),2)
    def test_bom_crlf(self):
        self.assertFalse(parse('\ufeff'+SAMPLE.replace('\n','\r\n'))[1])
if __name__=='__main__': unittest.main()
