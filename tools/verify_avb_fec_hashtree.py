#!/usr/bin/env python3
"""Verify one suspect dm-verity data block using Android AVB FEC, then rebuild the full tree.

This is a read-only audit helper for AVB hashtree images whose FEC parity is stored
at the descriptor's fec_offset. It corrects only the requested data block in
memory; it never changes the supplied image. The reconstructed complete hashtree
must match the stored tree byte-for-byte and its root must match the signed
AVB descriptor digest.

The RS parameters and interleave mapping follow AOSP system/extras/libfec:
GF(2^8), polynomial 0x11d, first root 0, primitive element 1, two roots.
"""
from __future__ import annotations
import argparse
import hashlib
import mmap
from pathlib import Path

BLOCK = 4096
ROOTS = 2
RS_DATA = 255 - ROOTS
FIELD_POLY = 0x11D


def gf_tables():
    exp = [0] * 512
    log = [0] * 256
    value = 1
    for i in range(255):
        exp[i] = value
        log[value] = i
        value <<= 1
        if value & 0x100:
            value ^= FIELD_POLY
    for i in range(255, 512):
        exp[i] = exp[i - 255]
    return exp, log


EXP, LOG = gf_tables()


def gf_mul(a: int, b: int) -> int:
    return 0 if not a or not b else EXP[LOG[a] + LOG[b]]


def gf_div(a: int, b: int) -> int:
    if not b:
        raise ZeroDivisionError("GF division by zero")
    return 0 if not a else EXP[(LOG[a] - LOG[b]) % 255]


def syndromes(codeword: bytes | bytearray) -> tuple[int, int]:
    s0 = s1 = 0
    for index, value in enumerate(codeword):
        s0 ^= value
        if value:
            s1 ^= gf_mul(value, EXP[(254 - index) % 255])
    return s0, s1


def decode_codeword(codeword: bytes | bytearray) -> tuple[bytes, int | None]:
    """Correct at most one unknown symbol in an RS(255,253) codeword."""
    if len(codeword) != 255:
        raise ValueError("RS codeword must contain exactly 255 symbols")
    corrected = bytearray(codeword)
    s0, s1 = syndromes(corrected)
    if s0 == 0 and s1 == 0:
        return bytes(corrected), None
    if s0 == 0:
        raise ValueError("two-root syndrome cannot locate an error")
    ratio = gf_div(s1, s0)
    error_pos = next((p for p in range(255)
                      if EXP[(254 - p) % 255] == ratio), None)
    if error_pos is None:
        raise ValueError("RS error location is outside the codeword")
    corrected[error_pos] ^= s0
    if syndromes(corrected) != (0, 0):
        raise ValueError("RS codeword remains invalid after correction")
    return bytes(corrected), error_pos


def interleave(offset: int, rounds: int) -> int:
    return (offset // RS_DATA) + (offset % RS_DATA) * rounds * BLOCK


def correct_block(mm: mmap.mmap, input_size: int, fec_offset: int,
                  target_block: int) -> tuple[bytes, dict]:
    """Reconstruct one 4096-byte block using AVB FEC and one-error RS decoding."""
    data_blocks = (input_size + BLOCK - 1) // BLOCK
    rounds = (data_blocks + RS_DATA - 1) // RS_DATA
    target_offset = target_block * BLOCK
    if target_offset >= input_size:
        raise ValueError("target block is outside FEC-protected input")
    rsb = target_offset - (target_offset // (rounds * BLOCK)) * rounds * BLOCK
    data_index = None
    for i in range(RS_DATA):
        if interleave(rsb * RS_DATA + i, rounds) == target_offset:
            data_index = i
            break
    if data_index is None:
        raise ValueError("could not map target block into its RS codeword")

    output = bytearray(BLOCK)
    stats = {"corrected_target_bytes": 0, "corrected_other_symbols": 0,
             "unchanged_codewords": 0, "uncorrectable_codewords": 0}
    for byte_index in range(BLOCK):
        codeword = bytearray(255)
        for i in range(RS_DATA):
            physical = interleave(rsb * RS_DATA + i, rounds)
            if physical < input_size:
                codeword[i] = mm[physical + byte_index]
        parity_offset = fec_offset + (byte_index + rsb) * ROOTS
        if parity_offset + ROOTS > len(mm):
            raise ValueError("FEC parity bytes exceed image bounds")
        codeword[RS_DATA] = mm[parity_offset]
        codeword[RS_DATA + 1] = mm[parity_offset + 1]

        try:
            decoded, error_pos = decode_codeword(codeword)
        except ValueError:
            stats["uncorrectable_codewords"] += 1
            continue
        if error_pos is None:
            stats["unchanged_codewords"] += 1
        elif error_pos == data_index:
            stats["corrected_target_bytes"] += 1
        else:
            stats["corrected_other_symbols"] += 1
        output[byte_index] = decoded[data_index]

    if stats["uncorrectable_codewords"]:
        raise ValueError(f"FEC could not correct {stats['uncorrectable_codewords']} codewords")
    return bytes(output), {**stats, "rounds": rounds, "target_rs_data_index": data_index}


def rebuild_tree(mm: mmap.mmap, data_size: int, tree_size: int,
                 fec_offset: int, fec_size: int, salt: bytes,
                 target_block: int) -> tuple[bytes, dict]:
    if data_size % BLOCK or tree_size % BLOCK or fec_offset != data_size + tree_size:
        raise ValueError("image/tree/FEC geometry is not block-aligned or contiguous")
    if fec_offset + fec_size > len(mm):
        raise ValueError("FEC region exceeds raw image")
    rounds = (((fec_offset + BLOCK - 1) // BLOCK) + RS_DATA - 1) // RS_DATA
    if fec_size != rounds * ROOTS * BLOCK:
        raise ValueError("FEC size does not match AOSP libfec interleave geometry")

    if target_block < 0 or target_block >= data_size // BLOCK:
        raise ValueError("target block is outside the AVB data image")
    corrected, fec_stats = correct_block(mm, fec_offset, fec_offset, target_block)
    hashes = bytearray()
    block_count = data_size // BLOCK
    for index in range(block_count):
        block = corrected if index == target_block else mm[index * BLOCK:(index + 1) * BLOCK]
        hashes.extend(hashlib.sha256(salt + block).digest())

    levels = []
    current = bytes(hashes)
    while True:
        current += bytes((-len(current)) % BLOCK)
        levels.append(current)
        if len(current) == BLOCK:
            break
        next_level = bytearray()
        for offset in range(0, len(current), BLOCK):
            next_level.extend(hashlib.sha256(salt + current[offset:offset + BLOCK]).digest())
        current = bytes(next_level)

    rebuilt = b"".join(reversed(levels))
    stored = mm[data_size:data_size + tree_size]
    root = hashlib.sha256(salt + rebuilt[:BLOCK]).digest()
    return rebuilt, {
        "data_blocks": block_count,
        "level_sizes_leaf_to_root": [len(level) for level in levels],
        "tree_size": len(rebuilt),
        "stored_tree_size": len(stored),
        "tree_matches_byte_for_byte": rebuilt == stored,
        "calculated_root_sha256": root.hex(),
        "stored_tree_sha256": hashlib.sha256(stored).hexdigest(),
        "fec": fec_stats,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--image", required=True, type=Path, help="full raw partition image")
    parser.add_argument("--data-size", required=True, type=int, help="AVB hashtree image_size")
    parser.add_argument("--tree-size", required=True, type=int, help="AVB hashtree tree_size")
    parser.add_argument("--fec-offset", required=True, type=int, help="AVB hashtree fec_offset")
    parser.add_argument("--fec-size", required=True, type=int, help="AVB hashtree fec_size")
    parser.add_argument("--salt", required=True, help="AVB hashtree salt, hex")
    parser.add_argument("--expected-root", required=True, help="signed AVB root digest, hex")
    parser.add_argument("--target-block", type=int, default=0,
                        help="zero-based suspect data block (default: 0)")
    args = parser.parse_args()

    salt = bytes.fromhex(args.salt)
    expected_root = args.expected_root.lower()
    with args.image.open("rb") as handle:
        with mmap.mmap(handle.fileno(), 0, access=mmap.ACCESS_READ) as mm:
            _, report = rebuild_tree(mm, args.data_size, args.tree_size,
                                     args.fec_offset, args.fec_size,
                                     salt, args.target_block)
    report["expected_root_sha256"] = expected_root
    report["root_matches_signed_descriptor"] = (
        report["calculated_root_sha256"] == expected_root
    )
    report["result"] = (
        "PASS" if report["tree_matches_byte_for_byte"]
        and report["root_matches_signed_descriptor"] else "FAIL"
    )
    import json
    print(json.dumps(report, indent=2))
    return 0 if report["result"] == "PASS" else 2


if __name__ == "__main__":
    raise SystemExit(main())
