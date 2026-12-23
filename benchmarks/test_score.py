import json
import unittest

from score import HERE, distance, image_tokens, measure, normalize, report


class ScoreTests(unittest.TestCase):
    def test_history(self):
        data = json.loads((HERE/'results.json').read_text('utf8'))
        for name, totals, edits in [('dialogue', [9772.75, 11157.5], [11, 0, 0]),
                                    ('subtitles', [6906.75, 7636.25], [136, 3, 2])]:
            out = report(data[name])
            self.assertEqual([out[k]['equivalent'] for k in ('vision', 'ocr')], totals)
            self.assertEqual([out[k]['edits'] for k in ('raw', 'vision', 'ocr')], edits)

    def test_example(self):
        batch = measure(json.loads((HERE/'example.json').read_text('utf8')))
        self.assertEqual(report(batch)['raw']['edits'], 1)
        self.assertEqual(normalize('AI，汉 1!'), 'ai汉1')
        self.assertEqual(distance('中', '中文'), 1)

    def test_images(self):
        self.assertEqual(image_tokens(987, 285), 335)
        with self.assertRaises(ValueError):
            image_tokens(2048, 2048)
