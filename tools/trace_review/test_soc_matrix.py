import unittest
from unittest.mock import patch
import soc_matrix as m


class MatrixTests(unittest.TestCase):
    def test_reference(self):
        data = m.evaluate()
        self.assertEqual(len(data['cases']),16)
        self.assertEqual(data['totals']['accepted'],105)
        self.assertEqual(data['totals']['cancelled'],6)

    def test_order(self):
        real = m.inspect
        def wrong(path):
            counts, resets = real(path)
            counts['aw_first'] += 1
            return counts,resets
        with patch.object(m,'inspect',wrong), self.assertRaisesRegex(ValueError,'smoke aw_first'):
            m.evaluate()

    def test_reset(self):
        with patch.dict(m.RESET,reset_aw_only='w'), self.assertRaisesRegex(ValueError,'reset_aw_only reset phase'):
            m.evaluate()

    def test_missing_hash_match(self):
        with patch.object(m.archive,'tree',return_value={'results.json':'0'*40}), self.assertRaisesRegex(ValueError,'Git bytes differ'):
            m.evaluate()

    def test_stalls(self):
        real = m.archive.measure
        def wrong(path):
            data = real(path)
            data['stalls']['r'] += 1
            return data
        with patch.object(m.archive,'measure',wrong), self.assertRaisesRegex(ValueError,'smoke stall_r'):
            m.evaluate()


if __name__=='__main__':
    unittest.main(verbosity=2)
