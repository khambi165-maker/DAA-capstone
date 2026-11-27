"""
Comprehensive Unit and Integration Test Suite for Huffman Compression System.
Tests boundary conditions, edge cases, bit packing, and file I/O integrity.
"""

import os
import unittest
import tempfile
import hashlib
import random

from src.huffman import HuffmanEngine
from src.bit_io import BitWriter, BitReader
import io


class TestBitIO(unittest.TestCase):
    """Tests for BitWriter and BitReader primitives."""

    def test_bit_read_write(self):
        stream = io.BytesIO()
        writer = BitWriter(stream)

        # Write pattern: 1, 0, 1, 1, 0, 0, 1, 0 -> 0b10110010 = 178 = 0xB2
        bits = [1, 0, 1, 1, 0, 0, 1, 0]
        for b in bits:
            writer.write_bit(b)
        writer.flush()

        data = stream.getvalue()
        self.assertEqual(len(data), 1)
        self.assertEqual(data[0], 0b10110010)

        # Read back
        read_stream = io.BytesIO(data)
        reader = BitReader(read_stream)
        read_bits = [reader.read_bit() for _ in range(8)]
        self.assertEqual(read_bits, bits)
        self.assertIsNone(reader.read_bit())

    def test_bit_padding(self):
        stream = io.BytesIO()
        writer = BitWriter(stream)
        writer.write_bit(1)
        writer.write_bit(1)
        writer.write_bit(1)
        padding = writer.flush()

        self.assertEqual(padding, 5)
        data = stream.getvalue()
        self.assertEqual(len(data), 1)
        self.assertEqual(data[0], 0b11100000)

    def test_multibit_write_read(self):
        stream = io.BytesIO()
        writer = BitWriter(stream)
        writer.write_bits(0b10101, 5)
        writer.write_bits(0b110, 3)
        writer.flush()

        data = stream.getvalue()
        self.assertEqual(len(data), 1)
        self.assertEqual(data[0], 0b10101110)

        read_stream = io.BytesIO(data)
        reader = BitReader(read_stream)
        self.assertEqual(reader.read_bits(5), 0b10101)
        self.assertEqual(reader.read_bits(3), 0b110)


class TestHuffmanCore(unittest.TestCase):
    """Tests for Huffman encoding and decoding algorithms."""

    def _assert_roundtrip(self, original: bytes):
        compressed, stats = HuffmanEngine.compress_bytes(original)
        decompressed, dstats = HuffmanEngine.decompress_bytes(compressed)
        self.assertEqual(decompressed, original, f"Roundtrip failed for data length {len(original)}")

    def test_standard_ascii_text(self):
        text = b"Hello, world! This is a test for Huffman Coding in DAA Capstone."
        self._assert_roundtrip(text)

    def test_empty_input(self):
        self._assert_roundtrip(b"")

    def test_single_character_once(self):
        self._assert_roundtrip(b"A")

    def test_single_character_repeated(self):
        self._assert_roundtrip(b"Z" * 1000)

    def test_two_distinct_characters(self):
        self._assert_roundtrip(b"ABABABABABABBAAB")

    def test_all_256_bytes(self):
        all_bytes = bytes(range(256))
        self._assert_roundtrip(all_bytes)

    def test_utf8_unicode(self):
        unicode_text = "Huffman Compression: नमस्ते, 你好, 🚀, ©, 2026!".encode("utf-8")
        self._assert_roundtrip(unicode_text)

    def test_large_random_text(self):
        # 100 KB of simulated natural English text
        words = ["algorithm", "complexity", "huffman", "greedy", "binary", "tree", "compression", "data", "node", "queue"]
        text = " ".join(random.choices(words, k=15000)).encode("utf-8")
        self._assert_roundtrip(text)

    def test_space_savings_on_repetitive_text(self):
        rep = (b"A" * 10000) + (b"B" * 5000) + (b"C" * 2500)
        compressed, stats = HuffmanEngine.compress_bytes(rep)
        decompressed, _ = HuffmanEngine.decompress_bytes(compressed)
        self.assertEqual(decompressed, rep)
        self.assertGreater(stats["space_saving_percent"], 60.0)

    def test_invalid_header_rejection(self):
        with self.assertRaises(ValueError):
            HuffmanEngine.decompress_bytes(b"INVALID_HEADER_DATA_12345")


class TestFileOperations(unittest.TestCase):
    """Tests disk file compression and decompression."""

    def test_file_compression_roundtrip(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            src_path = os.path.join(tmpdir, "original.txt")
            comp_path = os.path.join(tmpdir, "compressed.huff")
            restored_path = os.path.join(tmpdir, "restored.txt")

            test_content = (
                "Design and Analysis of Algorithms - Capstone Project.\n"
                "Huffman Coding achieves optimal prefix coding under given symbol probabilities.\n"
            ) * 50

            with open(src_path, "w", encoding="utf-8") as f:
                f.write(test_content)

            # Compress
            comp_stats = HuffmanEngine.compress_file(src_path, comp_path)
            self.assertTrue(os.path.isfile(comp_path))
            self.assertGreater(comp_stats["space_saving_percent"], 0)

            # Decompress
            decomp_stats = HuffmanEngine.decompress_file(comp_path, restored_path)
            self.assertTrue(os.path.isfile(restored_path))

            # Verify byte-for-byte exact equality
            with open(src_path, "rb") as f1, open(restored_path, "rb") as f2:
                self.assertEqual(f1.read(), f2.read())


if __name__ == "__main__":
    unittest.main()
