"""
Theoretical and empirical analysis for Huffman Compression.
Calculates Shannon Entropy, Average Code Length, Efficiency, Redundancy,
and file size comparisons required by DAA Capstone criteria.
"""

import math
from typing import Dict, List, Tuple, Any, Optional


class CompressionAnalyzer:
    """
    Computes theoretical metrics based on Information Theory
    and empirical compression statistics.
    """

    @staticmethod
    def compute_frequencies(data: bytes) -> Dict[int, int]:
        """Calculates character frequencies in O(N) time."""
        freq: Dict[int, int] = {}
        for b in data:
            freq[b] = freq.get(b, 0) + 1
        return freq

    @staticmethod
    def calculate_entropy(frequencies: Dict[int, int], total_symbols: int) -> float:
        """
        Calculates Shannon Entropy: H(X) = - sum(p_i * log2(p_i))
        Represents the theoretical minimum average bits required per symbol.
        """
        if total_symbols == 0 or not frequencies:
            return 0.0

        entropy = 0.0
        for count in frequencies.values():
            if count > 0:
                p_i = count / total_symbols
                entropy -= p_i * math.log2(p_i)
        return entropy

    @staticmethod
    def calculate_average_code_length(
        frequencies: Dict[int, int],
        codes: Dict[int, str],
        total_symbols: int
    ) -> float:
        """
        Calculates Average Code Length: L_avg = sum(p_i * len(c_i))
        """
        if total_symbols == 0 or not frequencies:
            return 0.0

        avg_len = 0.0
        for byte_val, count in frequencies.items():
            code = codes.get(byte_val, "")
            p_i = count / total_symbols
            avg_len += p_i * len(code)
        return avg_len

    @classmethod
    def analyze(
        cls,
        frequencies: Dict[int, int],
        codes: Dict[int, str],
        original_size: int,
        compressed_size: Optional[int] = None
    ) -> Dict[str, Any]:
        """
        Gathers full statistical profile of the compression.
        """
        total_symbols = original_size
        distinct_symbols = len(frequencies)
        entropy = cls.calculate_entropy(frequencies, total_symbols)
        avg_code_len = cls.calculate_average_code_length(frequencies, codes, total_symbols)

        # Theoretical bounds
        theoretical_min_bits = total_symbols * entropy
        theoretical_min_bytes = math.ceil(theoretical_min_bits / 8) if total_symbols > 0 else 0

        # Efficiency & Redundancy
        efficiency = (entropy / avg_code_len * 100.0) if avg_code_len > 0 else 100.0
        redundancy = max(0.0, avg_code_len - entropy)

        # File size metrics
        metrics = {
            "original_size_bytes": original_size,
            "original_size_bits": original_size * 8,
            "distinct_symbols": distinct_symbols,
            "entropy_bits_per_symbol": round(entropy, 4),
            "avg_code_length_bits": round(avg_code_len, 4),
            "efficiency_percent": round(efficiency, 2),
            "redundancy_bits": round(redundancy, 4),
            "theoretical_min_bytes": theoretical_min_bytes,
        }

        if compressed_size is not None and original_size > 0:
            compression_ratio = (compressed_size / original_size) * 100.0
            space_saving = ((original_size - compressed_size) / original_size) * 100.0
            metrics.update({
                "compressed_size_bytes": compressed_size,
                "compressed_size_bits": compressed_size * 8,
                "compression_ratio_percent": round(compression_ratio, 2),
                "space_saving_percent": round(space_saving, 2),
            })
        elif original_size == 0:
            metrics.update({
                "compressed_size_bytes": compressed_size or 0,
                "compressed_size_bits": (compressed_size or 0) * 8,
                "compression_ratio_percent": 0.0,
                "space_saving_percent": 0.0,
            })

        return metrics

    @staticmethod
    def format_code_table(frequencies: Dict[int, int], codes: Dict[int, str], limit: int = 30) -> str:
        """
        Formats a clean ASCII table of character frequencies and their variable-length binary codes.
        Sorted by frequency in descending order.
        """
        total = sum(frequencies.values())
        sorted_items = sorted(frequencies.items(), key=lambda x: x[1], reverse=True)

        lines = []
        lines.append(f"{'Char':<10} {'Hex':<6} {'Frequency':<10} {'Probability':<12} {'Code':<25} {'Length':<6}")
        lines.append("-" * 75)

        for byte_val, freq in sorted_items[:limit]:
            prob = (freq / total) if total > 0 else 0
            code = codes.get(byte_val, "")
            
            # Printable display
            if 32 <= byte_val <= 126:
                c = chr(byte_val)
                char_str = "' '" if c == ' ' else f"'{c}'"
            elif byte_val == 10:
                char_str = "'\\n'"
            elif byte_val == 13:
                char_str = "'\\r'"
            elif byte_val == 9:
                char_str = "'\\t'"
            else:
                char_str = f"0x{byte_val:02X}"

            hex_str = f"0x{byte_val:02X}"
            lines.append(f"{char_str:<10} {hex_str:<6} {freq:<10} {prob:<12.4f} {code:<25} {len(code):<6}")

        if len(sorted_items) > limit:
            lines.append(f"... ({len(sorted_items) - limit} more unique characters omitted) ...")

        return "\n".join(lines)
