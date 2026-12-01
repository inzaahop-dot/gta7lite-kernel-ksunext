#!/usr/bin/env python3
"""Unit tests for the read-only AVB parser and structural boot audit helpers."""
import hashlib
import struct
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import repack_android_boot_v2_analysis as target


def make_hash_descriptor(name="boot", algorithm="sha256", digest=b"X" * 32,
                         salt=b"salt", image_size=123):
    name_bytes = name.encode("utf-8")
    algorithm_bytes = algorithm.encode("ascii")
    body = (
        struct.pack(">Q", image_size)
        + algorithm_bytes + b"\0" * (32 - len(algorithm_bytes))
        + struct.pack(">IIII", len(name_bytes), len(salt), len(digest), 0)
        + b"\0" * 60 + name_bytes + salt + digest
    )
    body += b"\0" * ((-len(body)) % 8)
    return struct.pack(">QQ", 2, len(body)) + body


def make_vbmeta(*descriptors, auth_size=0, aux_extra=b""):
    descriptor_block = b"".join(descriptors)
    aux = descriptor_block + aux_extra
    header = bytearray(256)
    header[:4] = b"AVB0"
    struct.pack_into(">IIQQ", header, 4, 1, 0, auth_size, len(aux))
    struct.pack_into(">QQ", header, 96, 0, len(descriptor_block))
    return bytes(header) + bytes(auth_size) + aux


class PinnedInputTests(unittest.TestCase):
    def test_pinned_be_y_e4_input_hashes_are_exact_and_well_formed(self):
        self.assertEqual(target.BOOT_SHA, "cd658fa18f82f209c08d1a0fe8c10146691a3af002fe600886c6c478e5a7eea6")
        self.assertEqual(target.DTBO_SHA, "e796b381c63ab3fde925155221517b8625315ce689e639d79d2ba6e9cd9932db")
        self.assertEqual(target.VBMETA_SHA, "dca0a0e647b715f405b71271251940d9f7d5cd2f01638f0ec8e97302d6c91852")
        for value in (target.BOOT_SHA, target.DTBO_SHA, target.VBMETA_SHA):
            self.assertEqual(len(value), 64)
            self.assertTrue(all(ch in "0123456789abcdef" for ch in value))


class AVBDescriptorTests(unittest.TestCase):
    def test_valid_boot_descriptor(self):
        parsed = target.boot_hash_descriptor(make_vbmeta(
            make_hash_descriptor(digest=b"A" * 32, salt=b"B" * 8, image_size=999)
        ))
        self.assertEqual(parsed["image_size"], 999)
        self.assertEqual(parsed["algorithm"], "sha256")
        self.assertEqual(parsed["salt"], b"B" * 8)
        self.assertEqual(parsed["digest"], b"A" * 32)

    def test_missing_boot_descriptor(self):
        with self.assertRaisesRegex(ValueError, "expected one boot hash descriptor"):
            target.boot_hash_descriptor(make_vbmeta(make_hash_descriptor(name="system")))

    def test_duplicate_boot_descriptors(self):
        with self.assertRaisesRegex(ValueError, "found 2"):
            target.boot_hash_descriptor(make_vbmeta(make_hash_descriptor(), make_hash_descriptor()))

    def test_descriptor_bounds(self):
        truncated = struct.pack(">QQ", 2, 100) + b"1234"
        with self.assertRaisesRegex(ValueError, "exceeds descriptor block"):
            target.boot_hash_descriptor(make_vbmeta(truncated))

    def test_truncated_hash_body(self):
        truncated = struct.pack(">QQ", 2, 8) + b"12345678"
        with self.assertRaisesRegex(ValueError, "truncated hash descriptor"):
            target.boot_hash_descriptor(make_vbmeta(truncated))

    def test_variable_fields_bounds(self):
        malformed = bytearray(make_hash_descriptor())
        struct.pack_into(">I", malformed, 16 + 40, 0xFFFFFFFF)
        with self.assertRaisesRegex(ValueError, "variable fields truncated"):
            target.boot_hash_descriptor(make_vbmeta(bytes(malformed)))

    def test_wrong_magic(self):
        with self.assertRaisesRegex(ValueError, "invalid AVB0 header"):
            target.boot_hash_descriptor(b"NOPE" + bytes(300))

    def test_auxiliary_bounds(self):
        malformed = bytearray(make_vbmeta(make_hash_descriptor()))
        struct.pack_into(">Q", malformed, 20, 0xFFFFFFFFFFFFFFFF)
        with self.assertRaisesRegex(ValueError, "bounds invalid"):
            target.boot_hash_descriptor(bytes(malformed))

    def test_unsupported_algorithm(self):
        with self.assertRaisesRegex(ValueError, "unsupported boot hash"):
            target.boot_hash_descriptor(make_vbmeta(
                make_hash_descriptor(algorithm="sha512", digest=b"X" * 64)
            ))

    def test_invalid_digest_size(self):
        with self.assertRaisesRegex(ValueError, "unsupported boot hash"):
            target.boot_hash_descriptor(make_vbmeta(make_hash_descriptor(digest=b"X" * 31)))


class AVBDigestVerificationTests(unittest.TestCase):
    def fixture(self):
        stock = b"stock-boot-image" + bytes(64)
        salt = b"device-specific-salt"
        image_size = len(b"stock-boot-image")
        digest = hashlib.sha256(salt + stock[:image_size]).digest()
        vbmeta = make_vbmeta(make_hash_descriptor(
            digest=digest, salt=salt, image_size=image_size
        ))
        return vbmeta, stock

    def test_stock_digest_matches(self):
        vbmeta, stock = self.fixture()
        result = target.verify_boot_descriptor(vbmeta, stock, verify_signature=False)
        self.assertTrue(result["stock_boot_digest_matches"])

    def test_stock_digest_mismatch_rejected(self):
        vbmeta, stock = self.fixture()
        with self.assertRaisesRegex(ValueError, "does not match"):
            target.verify_boot_descriptor(vbmeta, b"modified" + stock[8:], verify_signature=False)

    def test_candidate_digest_mismatch_is_reported(self):
        vbmeta, stock = self.fixture()
        result = target.verify_boot_descriptor(vbmeta, stock, b"candidate-image" + bytes(64), verify_signature=False)
        self.assertFalse(result["candidate_digest_matches"])
        self.assertNotEqual(result["candidate_digest"], result["expected_digest"])

    def test_identical_candidate_digest_matches(self):
        vbmeta, stock = self.fixture()
        result = target.verify_boot_descriptor(vbmeta, stock, stock, verify_signature=False)
        self.assertTrue(result["candidate_digest_matches"])

    def test_descriptor_larger_than_stock_rejected(self):
        vbmeta, stock = self.fixture()
        with self.assertRaisesRegex(ValueError, "outside the stock boot image"):
            target.verify_boot_descriptor(vbmeta, stock[:4], verify_signature=False)

    def test_candidate_shorter_than_descriptor_rejected(self):
        vbmeta, stock = self.fixture()
        with self.assertRaisesRegex(ValueError, "shorter than the stock vbmeta descriptor"):
            target.verify_boot_descriptor(vbmeta, stock, b"tiny", verify_signature=False)

    def test_candidate_payload_fit_boundaries(self):
        self.assertTrue(target.candidate_fits_descriptor(100, 100))
        self.assertTrue(target.candidate_fits_descriptor(99, 100))
        self.assertFalse(target.candidate_fits_descriptor(101, 100))
        self.assertFalse(target.candidate_fits_descriptor(-1, 100))


class AVBSignatureTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tempdir = tempfile.TemporaryDirectory()
        root = Path(cls.tempdir.name)
        key_path = root / "test-rsa.pem"
        data_path = root / "signed-data.bin"
        sig_path = root / "signature.bin"
        subprocess.run([
            "openssl", "genpkey", "-algorithm", "RSA", "-pkeyopt",
            "rsa_keygen_bits:2048", "-out", str(key_path)
        ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        modulus_line = subprocess.check_output([
            "openssl", "rsa", "-in", str(key_path), "-noout", "-modulus"
        ], text=True).strip()
        modulus = int(modulus_line.split("=", 1)[1], 16)
        bits = 2048
        n0inv = (-pow(modulus & 0xFFFFFFFF, -1, 2 ** 32)) % (2 ** 32)
        rr = pow(2, bits * 2, modulus)
        key_blob = (
            struct.pack(">II", bits, n0inv)
            + modulus.to_bytes(bits // 8, "big")
            + rr.to_bytes(bits // 8, "big")
        )
        header = bytearray(256)
        header[:4] = b"AVB0"
        struct.pack_into(">IIQQ", header, 4, 1, 0, 288, len(key_blob))
        struct.pack_into(">I", header, 28, 1)
        struct.pack_into(">10Q", header, 32,
                         0, 32, 32, 256, 0, len(key_blob),
                         len(key_blob), 0, len(key_blob), 0)
        data = bytes(header) + key_blob
        digest = hashlib.sha256(data).digest()
        data_path.write_bytes(data)
        subprocess.run([
            "openssl", "dgst", "-sha256", "-sign", str(key_path),
            "-out", str(sig_path), str(data_path)
        ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        signature = sig_path.read_bytes()
        cls.valid_vbmeta = bytes(header) + digest + signature + key_blob

    @classmethod
    def tearDownClass(cls):
        cls.tempdir.cleanup()

    def test_valid_embedded_signature(self):
        result = target.verify_vbmeta_signature(self.valid_vbmeta)
        self.assertTrue(result["embedded_signature_valid"])
        self.assertFalse(result["device_root_of_trust_verified"])
        self.assertEqual(result["algorithm"], "SHA256_RSA2048")

    def test_modified_signature_rejected(self):
        malformed = bytearray(self.valid_vbmeta)
        malformed[256 + 32] ^= 1
        with self.assertRaisesRegex(ValueError, "RSA signature"):
            target.verify_vbmeta_signature(bytes(malformed))

    def test_modified_auxiliary_data_rejected(self):
        malformed = bytearray(self.valid_vbmeta)
        malformed[128] ^= 1
        with self.assertRaisesRegex(ValueError, "digest mismatch"):
            target.verify_vbmeta_signature(bytes(malformed))


if __name__ == "__main__":
    unittest.main(verbosity=2)
