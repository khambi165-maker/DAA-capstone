"""
Benchmark suite for empirical performance and complexity verification.
Evaluates compression ratio, space savings, execution time, and Shannon entropy.
"""

import os
import time
import hashlib
from typing import List, Dict, Any, Optional
from .huffman import HuffmanEngine


class BenchmarkRunner:
    """
    Executes compression benchmarks across files and records comprehensive DAA metrics.
    """

    @classmethod
    def benchmark_file(cls, filepath: str) -> Dict[str, Any]:
        """Runs compression and decompression on a single file, verifying SHA-256 match."""
        with open(filepath, "rb") as f:
            data = f.read()

        orig_sha256 = hashlib.sha256(data).hexdigest()
        orig_size = len(data)

        # Time compression
        t0 = time.perf_counter()
        compressed, comp_stats = HuffmanEngine.compress_bytes(data)
        comp_time = time.perf_counter() - t0

        comp_size = len(compressed)

        # Time decompression
        t1 = time.perf_counter()
        decompressed, decomp_stats = HuffmanEngine.decompress_bytes(compressed)
        decomp_time = time.perf_counter() - t1

        decomp_sha256 = hashlib.sha256(decompressed).hexdigest()
        is_exact_match = (orig_sha256 == decomp_sha256)

        ratio = (comp_size / orig_size * 100.0) if orig_size > 0 else 0.0
        saving = ((orig_size - comp_size) / orig_size * 100.0) if orig_size > 0 else 0.0

        return {
            "filename": os.path.basename(filepath),
            "orig_size": orig_size,
            "comp_size": comp_size,
            "ratio_pct": round(ratio, 2),
            "saving_pct": round(saving, 2),
            "entropy": comp_stats.get("entropy_bits_per_symbol", 0.0),
            "avg_code_len": comp_stats.get("avg_code_length_bits", 0.0),
            "comp_time_ms": round(comp_time * 1000, 3),
            "decomp_time_ms": round(decomp_time * 1000, 3),
            "match": is_exact_match,
            "distinct_chars": comp_stats.get("distinct_symbols", 0),
        }

    @classmethod
    def run_suite(cls, filepaths: List[str]) -> List[Dict[str, Any]]:
        """Runs benchmark over multiple files."""
        results = []
        for path in filepaths:
            if os.path.isfile(path):
                results.append(cls.benchmark_file(path))
        return results

    @classmethod
    def format_table(cls, results: List[Dict[str, Any]]) -> str:
        """Formats results into a clean ASCII table."""
        header = (
            f"{'File Name':<22} {'Orig (B)':<10} {'Comp (B)':<10} {'Saving %':<10} "
            f"{'Entropy':<9} {'Avg Len':<9} {'Comp(ms)':<10} {'Dec(ms)':<9} {'Match':<6}"
        )
        separator = "-" * len(header)
        lines = [separator, header, separator]

        for r in results:
            match_str = "YES" if r["match"] else "FAIL"
            saving_str = f"{r['saving_pct']:+.1f}%"
            lines.append(
                f"{r['filename']:<22} {r['orig_size']:<10} {r['comp_size']:<10} {saving_str:<10} "
                f"{r['entropy']:<9.3f} {r['avg_code_len']:<9.3f} {r['comp_time_ms']:<10.2f} "
                f"{r['decomp_time_ms']:<9.2f} {match_str:<6}"
            )
        lines.append(separator)
        return "\n".join(lines)

    @classmethod
    def format_markdown_table(cls, results: List[Dict[str, Any]]) -> str:
        """Generates GitHub flavored Markdown table for academic capstone reports."""
        md = [
            "| File Name | Original Size (Bytes) | Compressed Size (Bytes) | Space Saving (%) | Shannon Entropy (b/sym) | Avg Code Length (b/sym) | Compression Time (ms) | Decompression Time (ms) | Bit-Exact Verified |",
            "| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |",
        ]
        for r in results:
            saving_str = f"{r['saving_pct']:+.2f}%"
            match_str = "✅ Yes" if r["match"] else "❌ No"
            md.append(
                f"| `{r['filename']}` | {r['orig_size']:,} | {r['comp_size']:,} | {saving_str} | "
                f"{r['entropy']:.4f} | {r['avg_code_len']:.4f} | {r['comp_time_ms']:.2f} | "
                f"{r['decomp_time_ms']:.2f} | {match_str} |"
            )
        return "\n".join(md)
