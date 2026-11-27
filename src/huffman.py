"""
Huffman Compression Engine.
Implements the Greedy Huffman Algorithm for optimal prefix-free coding,
full binary file serialization, and byte-exact decompression.
"""

import io
import time
import struct
import hashlib
from typing import Dict, Tuple, Optional, Any
import heapq

from .bit_io import BitWriter, BitReader
from .tree import (
    HuffmanNode,
    serialize_tree,
    deserialize_tree,
    generate_codes_from_tree,
    render_ascii_tree,
    get_tree_stats,
)
from .analyzer import CompressionAnalyzer

MAGIC_HEADER = b"HUFF"
VERSION = 1


class HuffmanEngine:
    """
    Main engine for Huffman file compression and decompression.
    """

    @staticmethod
    def build_frequency_table(data: bytes) -> Dict[int, int]:
        """
        Step 1: Calculate character frequencies.
        Time Complexity: O(N), where N is number of bytes in data.
        Space Complexity: O(K), where K is alphabet size (K <= 256).
        """
        freq: Dict[int, int] = {}
        for b in data:
            freq[b] = freq.get(b, 0) + 1
        return freq

    @staticmethod
    def build_tree(frequencies: Dict[int, int]) -> Optional[HuffmanNode]:
        """
        Step 2: Construct Huffman Tree using Min-Heap Priority Queue.
        Greedy strategy: Repeatedly merge two lowest frequency nodes.
        Time Complexity: O(K log K), where K <= 256.
        Space Complexity: O(K).
        """
        if not frequencies:
            return None

        heap: list[HuffmanNode] = []
        order = 0

        # Initialize leaf nodes in the min-heap
        for byte_val, freq in frequencies.items():
            node = HuffmanNode(byte=byte_val, freq=freq, order=order)
            heap.append(node)
            order += 1

        heapq.heapify(heap)

        # Repeatedly combine the two lowest frequency subtrees
        while len(heap) > 1:
            left = heapq.heappop(heap)
            right = heapq.heappop(heap)
            parent = HuffmanNode(
                byte=None,
                freq=left.freq + right.freq,
                left=left,
                right=right,
                order=order
            )
            order += 1
            heapq.heappush(heap, parent)

        return heap[0]

    @staticmethod
    def generate_codes(root: Optional[HuffmanNode]) -> Dict[int, str]:
        """
        Step 3: Generate prefix-free variable-length binary codes.
        Time Complexity: O(K), Space Complexity: O(K).
        """
        return generate_codes_from_tree(root)

    @classmethod
    def compress_bytes(cls, data: bytes) -> Tuple[bytes, Dict[str, Any]]:
        """
        Encodes raw bytes into a fully self-contained compressed binary format.
        Returns: (compressed_bytes, metadata_dict)
        """
        start_time = time.perf_counter()
        original_size = len(data)

        # Empty data edge case
        if original_size == 0:
            header = MAGIC_HEADER + struct.pack(">Q", 0)
            elapsed = time.perf_counter() - start_time
            stats = CompressionAnalyzer.analyze({}, {}, 0, len(header))
            stats["compression_time_ms"] = round(elapsed * 1000, 3)
            stats["tree_stats"] = get_tree_stats(None)
            return header, stats

        # Step 1: Frequency calculation
        freq = cls.build_frequency_table(data)

        # Step 2: Build Huffman Tree
        root = cls.build_tree(freq)

        # Step 3: Generate binary codes
        codes = cls.generate_codes(root)

        # Step 4: Bit-level packing
        out_stream = io.BytesIO()

        # Write Magic Header (4 bytes) and Original Uncompressed Size (8 bytes, uint64)
        out_stream.write(MAGIC_HEADER)
        out_stream.write(struct.pack(">Q", original_size))

        bit_writer = BitWriter(out_stream)

        # Serialize tree structure into the bitstream
        serialize_tree(root, bit_writer)

        # Encode payload bits if distinct symbols > 1
        # If there's only 1 distinct symbol, the leaf byte + original_size is sufficient!
        if len(freq) > 1:
            for b in data:
                bit_writer.write_code(codes[b])

        # Flush any remaining bits in buffer (padded with zeros)
        padding_bits = bit_writer.flush()

        compressed_data = out_stream.getvalue()
        elapsed = time.perf_counter() - start_time

        stats = CompressionAnalyzer.analyze(freq, codes, original_size, len(compressed_data))
        stats["compression_time_ms"] = round(elapsed * 1000, 3)
        stats["padding_bits"] = padding_bits
        stats["tree_stats"] = get_tree_stats(root)
        stats["ascii_tree"] = render_ascii_tree(root, max_depth=5)
        stats["codes"] = codes
        stats["frequencies"] = freq

        return compressed_data, stats

    @classmethod
    def decompress_bytes(cls, compressed: bytes) -> Tuple[bytes, Dict[str, Any]]:
        """
        Decompresses a Huffman encoded binary stream back to the exact original bytes.
        Returns: (decompressed_bytes, metadata_dict)
        """
        start_time = time.perf_counter()

        if len(compressed) < 12:
            raise ValueError("Invalid format: File smaller than minimum header size (12 bytes).")

        magic = compressed[:4]
        if magic != MAGIC_HEADER:
            raise ValueError(f"Invalid format: Expected magic header '{MAGIC_HEADER.decode()}', got '{magic}'.")

        original_size = struct.unpack(">Q", compressed[4:12])[0]

        # Empty file handling
        if original_size == 0:
            elapsed = time.perf_counter() - start_time
            return b"", {
                "decompressed_size_bytes": 0,
                "decompression_time_ms": round(elapsed * 1000, 3),
            }

        in_stream = io.BytesIO(compressed[12:])
        bit_reader = BitReader(in_stream)

        # Reconstruct tree from bitstream
        root = deserialize_tree(bit_reader)

        # Decompress payload
        output = bytearray()

        if root.is_leaf():
            # Single distinct character repeated original_size times
            output.extend([root.byte] * original_size)
        else:
            decoded_count = 0
            while decoded_count < original_size:
                curr = root
                while not curr.is_leaf():
                    bit = bit_reader.read_bit()
                    if bit is None:
                        raise ValueError(f"Corrupted payload: Unexpected end of stream at {decoded_count}/{original_size} bytes.")
                    curr = curr.right if bit == 1 else curr.left
                output.append(curr.byte)
                decoded_count += 1

        elapsed = time.perf_counter() - start_time
        decompressed_data = bytes(output)

        return decompressed_data, {
            "decompressed_size_bytes": len(decompressed_data),
            "decompression_time_ms": round(elapsed * 1000, 3),
        }

    @classmethod
    def compress_file(cls, input_path: str, output_path: str) -> Dict[str, Any]:
        """Compresses a file from disk and writes the .huff file."""
        with open(input_path, "rb") as f:
            data = f.read()

        sha256_orig = hashlib.sha256(data).hexdigest()
        compressed, stats = cls.compress_bytes(data)

        with open(output_path, "wb") as f:
            f.write(compressed)

        stats["input_file"] = input_path
        stats["output_file"] = output_path
        stats["sha256_original"] = sha256_orig
        stats["sha256_compressed"] = hashlib.sha256(compressed).hexdigest()
        return stats

    @classmethod
    def decompress_file(cls, input_path: str, output_path: str) -> Dict[str, Any]:
        """Decompresses a .huff file from disk and writes the restored file."""
        with open(input_path, "rb") as f:
            compressed = f.read()

        decompressed, stats = cls.decompress_bytes(compressed)

        with open(output_path, "wb") as f:
            f.write(decompressed)

        stats["input_file"] = input_path
        stats["output_file"] = output_path
        stats["sha256_decompressed"] = hashlib.sha256(decompressed).hexdigest()
        return stats
