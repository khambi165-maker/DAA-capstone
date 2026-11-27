# File Compression System Using Huffman Coding
> **Design and Analysis of Algorithms (DAA) Capstone Project 3**

[![Python Version](https://img.shields.io/badge/Python-3.8%2B-blue.svg)](https://www.python.org/)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Zero Dependencies](https://img.shields.io/badge/Dependencies-Standard%20Library%20Only-brightgreen.svg)](#requirements)
[![Tests Passing](https://img.shields.io/badge/Tests-14%2F14%20Passing-success.svg)](#test-suite)

---

## 📌 Executive Summary

This project implements a complete, industrial-strength **Lossless File Compression and Decompression System** based on **Huffman Coding** (a classic Greedy Algorithm). The system achieves true physical compression by packing variable-length binary prefix codes into real packed byte streams (`.huff`), rather than string representations.

The project features:
- **Core Algorithmic Engine**: Byte-level frequency counting, min-heap priority queue construction, pre-order serialized self-delimiting tree header, and bitstream encoding/decoding.
- **Unified CLI (`main.py`)**: Subcommands for `compress`, `decompress`, `analyze`, `benchmark`, `interactive`, `gui`, and `web`.
- **Tkinter Desktop GUI**: A clean dual-tab graphical interface for one-click file compression/decompression and a live interactive text lab.
- **Interactive Web Visualizer (`web/index.html`)**: SVG tree renderer, interactive bitstream inspector, real-time metrics, and a step-by-step tree traversal decoder simulation.
- **Automated Test Suite**: 14 comprehensive unit tests covering edge cases (empty files, single-character files, Unicode, binary files, 100KB+ payloads, roundtrip byte-exact integrity).
- **Formal Academic Report (`REPORT.md`)**: Complete mathematical derivations of time and space complexity, Shannon entropy, and experimental benchmarks.

---

## 📂 Project Structure

```
Harsh  DAA capstone/
├── README.md               # Quickstart, project overview & usage manual
├── REPORT.md               # Formal DAA Capstone Project Report
├── requirements.txt        # Zero external dependencies (standard library)
├── main.py                 # Unified executable CLI entry point
│
├── src/
│   ├── __init__.py         # Package exports
│   ├── bit_io.py           # BitWriter and BitReader bit-level I/O streams
│   ├── tree.py             # HuffmanNode, Min-Heap, Tree serialization & ASCII renderer
│   ├── analyzer.py         # Shannon Entropy, Efficiency, Redundancy & Metrics
│   ├── huffman.py          # Core Engine (Compressor, Decompressor, File I/O)
│   ├── benchmark.py        # Automated benchmarking suite
│   └── gui.py              # Tkinter Desktop Graphical User Interface
│
├── web/
│   ├── index.html          # Interactive Web Visualizer & Demonstration Tool
│   ├── style.css           # Modern dark-mode styling
│   └── app.js              # Live Huffman tree builder & SVG renderer
│
├── samples/
│   ├── sample_short.txt    # English pangram & short text
│   ├── sample_literature.txt # Classic literature prose excerpt (Hamlet soliloquy)
│   ├── sample_repetitive.txt # High-redundancy text (up to 70% space savings)
│   ├── sample_code.txt     # Python programming source code
│   └── sample_dna.txt      # Genomic sequence (A, C, G, T)
│
└── tests/
    ├── __init__.py
    └── test_huffman.py     # 14 unit tests with 100% pass rate
```

---

## ⚡ Quickstart Guide

### 1. Requirements
The system runs purely on **Python 3.8+** standard library modules (`heapq`, `struct`, `io`, `hashlib`, `tkinter`, `argparse`). **No `pip install` is required.**

### 2. Compress a File
```bash
python3 main.py compress samples/sample_literature.txt compressed.huff
```
Output:
```
[+] Compressing 'samples/sample_literature.txt' -> 'compressed.huff'...
=================================================================
                    COMPRESSION SUMMARY
=================================================================
Original File:        samples/sample_literature.txt
Compressed File:      compressed.huff
Original Size:        1,412 bytes
Compressed Size:      863 bytes
Space Saved:          38.88%
Compression Ratio:    61.12%
Time Taken:           2.95 ms
Shannon Entropy:      4.4624 bits/symbol
Avg Code Length:      4.4915 bits/symbol
Coding Efficiency:    99.35%
Original SHA-256:     ...
=================================================================
```

### 3. Decompress a File
```bash
python3 main.py decompress compressed.huff restored.txt
```
Verify bit-exact match:
```bash
diff -s samples/sample_literature.txt restored.txt
# Output: Files samples/sample_literature.txt and restored.txt are identical
```

### 4. Analyze File Entropy and Tree
Inspect character frequencies, probability distribution, prefix codes, and view an ASCII rendering of the Huffman tree:
```bash
python3 main.py analyze samples/sample_short.txt
```

### 5. Run the Automated Benchmark
Evaluates compression ratio, space saving %, entropy, average code length, and speed across all test datasets:
```bash
python3 main.py benchmark --markdown
```

### 6. Launch Desktop GUI (Tkinter)
```bash
python3 main.py gui
```

### 7. Launch Interactive Web Visualizer
```bash
python3 main.py web --port 8080
```
Then visit `http://localhost:8080` in your browser. (Or simply double-click `web/index.html` to open directly!).

---

## 📊 Experimental Results

Benchmarked across varied dataset profiles:

| File Name | Description | Original Size | Compressed Size | Space Saving | Shannon Entropy | Avg Code Length | Verified |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| `sample_dna.txt` | Genomic 4-base sequence | 566 B | 174 B | **+69.26%** | 2.046 b/sym | 2.194 b/sym | ✅ Bit-exact |
| `sample_repetitive.txt` | Repeated symbol patterns | 816 B | 250 B | **+69.36%** | 2.100 b/sym | 2.265 b/sym | ✅ Bit-exact |
| `sample_literature.txt` | English literary prose | 1,412 B | 863 B | **+38.88%** | 4.462 b/sym | 4.492 b/sym | ✅ Bit-exact |
| `sample_code.txt` | Python source code | 721 B | 458 B | **+36.48%** | 4.345 b/sym | 4.377 b/sym | ✅ Bit-exact |
| `sample_short.txt` | Short pangrams | 215 B | 185 B | **+13.95%** | 4.710 b/sym | 4.763 b/sym | ✅ Bit-exact |

---

## 🔬 Asymptotic Complexity Summary

Let $N$ = total number of bytes in the file, and $K$ = number of unique symbols ($K \le 256$ for standard byte data):

| Phase | Time Complexity | Space Complexity | Explanation |
| :--- | :---: | :---: | :--- |
| **Frequency Counting** | $O(N)$ | $O(K)$ | Single linear scan through input bytes |
| **Min-Heap Initialization** | $O(K)$ | $O(K)$ | Bottom-up `heapify` on $K$ leaves |
| **Huffman Tree Construction** | $O(K \log K)$ | $O(K)$ | $(K-1)$ iterations of 2 `heappop` and 1 `heappush` |
| **Code Generation** | $O(K)$ | $O(K)$ | Depth-first traversal of tree with $2K-1$ nodes |
| **Bitstream Encoding** | $O(N)$ | $O(1)$ | Hash lookup & bit-packing for each byte |
| **Bitstream Decoding** | $O(N)$ | $O(1)$ | Bit-by-bit walk from root to leaf $N$ times |
| **Total Compression** | **$O(N + K \log K) \to O(N)$** | **$O(K) \to O(1)$** | Since $K \le 256$ is constant, overall complexity is linear |
| **Total Decompression** | **$O(N)$** | **$O(K) \to O(1)$** | Linear in terms of decompressed file size |

---

## 🧪 Test Suite

Run the automated test suite with:
```bash
python3 -m unittest discover -s tests -v
```
All 14 tests pass with 100% success rate:
- BitWriter bit buffering & alignment
- BitReader EOF handling & multi-bit reads
- Standard ASCII text round-trip
- Empty byte string handling
- Single distinct character repeated 1,000 times
- Two distinct characters
- Full 256-byte binary domain round-trip
- Multi-byte UTF-8 Unicode characters (Devanagari, CJK, Emojis)
- Large payload stress test (100KB+)
- Space saving verification on skewed frequencies
- Corrupted file header exception handling
- Temporary disk file compression and bit-exact reconstruction
