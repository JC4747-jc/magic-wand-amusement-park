from validate_yolo import HERE, inspect, rows
import csv, io, unittest


def encode(data):
    s = io.StringIO()
    csv.writer(s).writerows(data)
    return s.getvalue().encode('utf-8-sig')


class ReturnTests(unittest.TestCase):
    def setUp(self):
        self.data = rows((HERE / 'YOLO.csv').read_bytes())

    def test_template(self):
        result = inspect(encode(self.data))
        self.assertEqual((result['recorded'], result['untested']), (0, 34))
        self.assertFalse(result['accepted'])

    def test_reordered_partial(self):
        self.data[1][6] = '位置偏移'
        self.data[1][15] = '多行,备注\n测试'
        result = inspect(encode(self.data[:1] + self.data[:0:-1]))
        self.assertEqual(result['recorded'], 1)
        self.assertIn('日志帧号', result['missingFields']['四季树-A'])
        self.assertEqual(result['review'], ['四季树-A'])

    def test_wrong_identity(self):
        for i in range(6):
            with self.subTest(column=i):
                data = [r.copy() for r in self.data]
                data[1][i] += 'X'
                with self.assertRaises(ValueError):
                    inspect(encode(data))

    def test_missing_or_duplicate(self):
        for data in [self.data[:-1], self.data[:-1] + self.data[1:2]]:
            with self.assertRaises(ValueError):
                inspect(encode(data))

    def test_complete_is_still_unverified(self):
        for r in self.data[1:]:
            r[6:] = ['符合预期'] + ['模拟'] * 9
        result = inspect(encode(self.data))
        self.assertEqual(result['recorded'], 34)
        self.assertFalse(result['accepted'])


if __name__ == '__main__':
    unittest.main()
