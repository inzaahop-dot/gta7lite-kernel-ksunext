import hashlib
import mmap
import tempfile
import unittest
from pathlib import Path

from verify_avb_fec_hashtree import (
    BLOCK,
    EXP,
    ROOTS,
    RS_DATA,
    decode_codeword,
    gf_div,
    gf_mul,
    rebuild_tree,
    syndromes,
)


class ReedSolomonTests(unittest.TestCase):
    @staticmethod
    def make_codeword(data=None):
        if data is None:
            data = bytes((i * 17 + 3) & 0xFF for i in range(RS_DATA))
        if len(data) != RS_DATA:
            raise ValueError("RS test data must contain 253 symbols")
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
            decode_codeword(bytes(254))


class FECReconstructionTests(unittest.TestCase):
    @staticmethod
    def make_image_with_fec():
        data_size = BLOCK
        tree_size = BLOCK
        fec_offset = data_size + tree_size
        fec_size = ROOTS * BLOCK  # one interleave round
        salt = bytes.fromhex("00112233445566778899aabbccddeeff")
        data = bytes((i * 29 + 7) & 0xFF for i in range(BLOCK))
        leaf = hashlib.sha256(salt + data).digest()
        tree = leaf + bytes(BLOCK - len(leaf))
        protected = data + tree
        parity = bytearray(fec_size)

        # AOSP libfec stores two parity symbols for each byte position.
        # With two protected blocks and one interleave round, the first two
        # RS data symbols are block 0 and block 1; the remaining symbols are 0.
        for byte_index in range(BLOCK):
            symbols = bytearray(RS_DATA)
            symbols[0] = protected[byte_index]
            symbols[1] = protected[BLOCK + byte_index]
            codeword = ReedSolomonTests.make_codeword(bytes(symbols))
            parity[byte_index * ROOTS] = codeword[RS_DATA]
            parity[byte_index * ROOTS + 1] = codeword[RS_DATA + 1]

        image = bytearray(protected + parity)
        # Simulate one bad symbol in data block 0 for 255 byte positions.
        for byte_index in range(255):
            image[byte_index] ^= 0x5A
        return image, data_size, tree_size, fec_offset, fec_size, salt, tree

    def test_rebuild_tree_corrects_target_block_and_matches_stored_tree(self):
        image, data_size, tree_size, fec_offset, fec_size, salt, expected_tree = (
            self.make_image_with_fec()
        )
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "synthetic-fec.img"
            path.write_bytes(image)
            with path.open("rb") as handle:
                with mmap.mmap(handle.fileno(), 0, access=mmap.ACCESS_READ) as mm:
                    rebuilt, report = rebuild_tree(
                        mm, data_size, tree_size, fec_offset, fec_size, salt, 0
                    )

        self.assertEqual(rebuilt, expected_tree)
        self.assertTrue(report["tree_matches_byte_for_byte"])
        self.assertEqual(report["fec"]["corrected_target_bytes"], 255)
        self.assertEqual(report["fec"]["corrected_other_symbols"], 0)
        self.assertEqual(report["fec"]["uncorrectable_codewords"], 0)
        self.assertEqual(report["fec"]["unchanged_codewords"], BLOCK - 255)

    def test_rejects_inconsistent_fec_geometry(self):
        image, data_size, tree_size, fec_offset, fec_size, salt, _ = (
            self.make_image_with_fec()
        )
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "synthetic-fec.img"
            path.write_bytes(image)
            with path.open("rb") as handle:
                with mmap.mmap(handle.fileno(), 0, access=mmap.ACCESS_READ) as mm:
                    with self.assertRaises(ValueError):
                        rebuild_tree(
                            mm, data_size, tree_size, fec_offset, fec_size - 1, salt, 0
                        )


if __name__ == "__main__":
    unittest.main()
