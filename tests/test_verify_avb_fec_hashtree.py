import unittest

from verify_avb_fec_hashtree import EXP, decode_codeword, gf_div, gf_mul, syndromes


class ReedSolomonTests(unittest.TestCase):
    @staticmethod
    def make_codeword():
        data = bytes((i * 17 + 3) & 0xFF for i in range(253))
        s0 = 0
        s1 = 0
        for i, value in enumerate(data):
            s0 ^= value
            if value:
                s1 ^= gf_mul(value, EXP[(254 - i) % 255])
        # Solve the two parity symbols for roots alpha^0 and alpha^1.
        p0 = gf_div(s1 ^ s0, 3)  # 3 = alpha + 1 in GF(256).
        p1 = s0 ^ p0
        codeword = data + bytes((p0, p1))
        if syndromes(codeword) != (0, 0):
            raise AssertionError("test encoder produced an invalid RS codeword")
        return codeword

    def test_correct_single_symbol_at_data_and_parity_positions(self):
        original = self.make_codeword()
        for position in (0, 127, 252, 253, 254):
            damaged = bytearray(original)
            damaged[position] ^= 0x5A
            repaired, corrected_position = decode_codeword(damaged)
            self.assertEqual(corrected_position, position)
            self.assertEqual(repaired, original)

    def test_unchanged_codeword(self):
        original = self.make_codeword()
        repaired, corrected_position = decode_codeword(original)
        self.assertIsNone(corrected_position)
        self.assertEqual(repaired, original)

    def test_rejects_wrong_codeword_length(self):
        with self.assertRaises(ValueError):
            decode_codeword(b"\\x00" * 254)


if __name__ == "__main__":
    unittest.main()
