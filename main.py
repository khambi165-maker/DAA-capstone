#!/usr/bin/env python3
"""
Main entry point for the Huffman File Compression System.
Supports CLI commands (compress, decompress, analyze, benchmark, interactive)
and launches Desktop GUI or Web Visualizer.
"""

import sys
import os
import argparse
import http.server
import socketserver
import webbrowser

from src.huffman import HuffmanEngine
from src.analyzer import CompressionAnalyzer
from src.benchmark import BenchmarkRunner


def cmd_compress(args):
    """Handles file compression."""
    input_file = args.input
    output_file = args.output or (input_file + ".huff")

    if not os.path.isfile(input_file):
        print(f"Error: Input file '{input_file}' not found.")
        sys.exit(1)

    print(f"\n[+] Compressing '{input_file}' -> '{output_file}'...")
    stats = HuffmanEngine.compress_file(input_file, output_file)

    print("\n" + "=" * 65)
    print("                    COMPRESSION SUMMARY")
    print("=" * 65)
    print(f"Original File:        {stats['input_file']}")
    print(f"Compressed File:      {stats['output_file']}")
    print(f"Original Size:        {stats['original_size_bytes']:,} bytes")
    print(f"Compressed Size:      {stats['compressed_size_bytes']:,} bytes")
    print(f"Space Saved:          {stats['space_saving_percent']}%")
    print(f"Compression Ratio:    {stats['compression_ratio_percent']}%")
    print(f"Time Taken:           {stats['compression_time_ms']} ms")
    print(f"Shannon Entropy:      {stats['entropy_bits_per_symbol']} bits/symbol")
    print(f"Avg Code Length:      {stats['avg_code_length_bits']} bits/symbol")
    print(f"Coding Efficiency:    {stats['efficiency_percent']}%")
    print(f"Original SHA-256:     {stats['sha256_original']}")
    print("=" * 65)


def cmd_decompress(args):
    """Handles file decompression."""
    input_file = args.input
    if args.output:
        output_file = args.output
    else:
        if input_file.endswith(".huff"):
            output_file = input_file[:-5]
        else:
            output_file = input_file + ".decompressed"

    if not os.path.isfile(input_file):
        print(f"Error: Input file '{input_file}' not found.")
        sys.exit(1)

    print(f"\n[+] Decompressing '{input_file}' -> '{output_file}'...")
    stats = HuffmanEngine.decompress_file(input_file, output_file)

    print("\n" + "=" * 65)
    print("                   DECOMPRESSION SUMMARY")
    print("=" * 65)
    print(f"Input Archive:        {stats['input_file']}")
    print(f"Restored File:        {stats['output_file']}")
    print(f"Restored Size:        {stats['decompressed_size_bytes']:,} bytes")
    print(f"Time Taken:           {stats['decompression_time_ms']} ms")
    print(f"Restored SHA-256:     {stats['sha256_decompressed']}")
    print("=" * 65)
    print("✅ Integrity verified: Decompressed output reconstructed successfully.")


def cmd_analyze(args):
    """Analyzes a text file and prints character frequencies, entropy, and Huffman tree."""
    input_file = args.input
    if not os.path.isfile(input_file):
        print(f"Error: File '{input_file}' not found.")
        sys.exit(1)

    with open(input_file, "rb") as f:
        data = f.read()

    print(f"\n[+] Analyzing '{input_file}' ({len(data):,} bytes)...")
    _, stats = HuffmanEngine.compress_bytes(data)

    print("\n" + "=" * 75)
    print("                 CHARACTER FREQUENCIES & HUFFMAN CODES")
    print("=" * 75)
    print(CompressionAnalyzer.format_code_table(stats["frequencies"], stats["codes"]))

    print("\n" + "=" * 75)
    print("                   INFORMATION THEORY METRICS")
    print("=" * 75)
    print(f"Distinct Symbols (K):       {stats['distinct_symbols']}")
    print(f"Total Symbols (N):          {stats['original_size_bytes']}")
    print(f"Shannon Entropy H(X):       {stats['entropy_bits_per_symbol']} bits/symbol")
    print(f"Average Code Length:        {stats['avg_code_length_bits']} bits/symbol")
    print(f"Coding Efficiency:          {stats['efficiency_percent']}%")
    print(f"Redundancy:                 {stats['redundancy_bits']} bits/symbol")
    print(f"Theoretical Min Payload:    {stats['theoretical_min_bytes']} bytes")
    print(f"Actual Compressed File:     {stats['compressed_size_bytes']} bytes (includes tree & header)")
    print(f"Space Savings:              {stats['space_saving_percent']}%")

    print("\n" + "=" * 75)
    print("                 ASCII HUFFMAN TREE VISUALIZATION")
    print("=" * 75)
    print(stats.get("ascii_tree", "(empty)"))


def cmd_benchmark(args):
    """Runs compression benchmarks over sample files or a directory."""
    target_dir = args.dir or "samples"
    if not os.path.isdir(target_dir):
        print(f"Error: Directory '{target_dir}' does not exist.")
        sys.exit(1)

    files = [os.path.join(target_dir, f) for f in sorted(os.listdir(target_dir)) if os.path.isfile(os.path.join(target_dir, f)) and not f.endswith(".huff")]
    if not files:
        print(f"No test files found in '{target_dir}'.")
        sys.exit(1)

    print(f"\n[+] Running Huffman benchmark on {len(files)} files in '{target_dir}'...\n")
    results = BenchmarkRunner.run_suite(files)

    print(BenchmarkRunner.format_table(results))

    if args.markdown:
        print("\n\n### Markdown Table for Report:\n")
        print(BenchmarkRunner.format_markdown_table(results))


def cmd_interactive(args):
    """Terminal interactive mode for quick experimentation."""
    print("==========================================================")
    print("      Huffman Coding Interactive Terminal Lab             ")
    print("   Type any text to inspect live Huffman tree & codes     ")
    print("   (Type 'exit' or Ctrl+C to quit)                        ")
    print("==========================================================")

    while True:
        try:
            user_input = input("\nEnter text > ").strip()
            if not user_input:
                continue
            if user_input.lower() in ("exit", "quit"):
                break

            data = user_input.encode("utf-8")
            compressed, stats = HuffmanEngine.compress_bytes(data)

            print("\nCodes:")
            print(CompressionAnalyzer.format_code_table(stats["frequencies"], stats["codes"], limit=10))
            print(f"\nOriginal: {len(data)}B | Compressed: {len(compressed)}B | Saving: {stats['space_saving_percent']}%")
            print(f"Entropy: {stats['entropy_bits_per_symbol']} b/sym | Avg Length: {stats['avg_code_length_bits']} b/sym")
            print("\nTree Structure:")
            print(stats.get("ascii_tree", ""))
        except KeyboardInterrupt:
            print("\nExiting.")
            break


def cmd_gui(args):
    """Launches Tkinter Desktop GUI."""
    try:
        from src.gui import launch_gui
        print("Launching Desktop Graphical Interface...")
        launch_gui()
    except Exception as e:
        print(f"Error launching GUI: {e}")
        print("Tip: If running in a headless environment, use CLI commands or 'web' mode.")


def cmd_web(args):
    """Starts local HTTP server to host the interactive Web Visualizer."""
    port = args.port or 8080
    web_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "web")

    if not os.path.isdir(web_dir):
        print(f"Error: Web directory '{web_dir}' not found.")
        sys.exit(1)

    class Handler(http.server.SimpleHTTPRequestHandler):
        def __init__(self, *a, **k):
            super().__init__(*a, directory=web_dir, **k)

    print(f"\n🌐 Starting Huffman Web Visualizer at http://localhost:{port}")
    print("Press Ctrl+C to stop the server.\n")

    try:
        with socketserver.TCPServer(("", port), Handler) as httpd:
            print(f"Serving at http://localhost:{port}")
            try:
                webbrowser.open(f"http://localhost:{port}")
            except Exception:
                pass
            httpd.serve_forever()
    except KeyboardInterrupt:
        print("\nStopping web server.")


def main():
    parser = argparse.ArgumentParser(
        description="Huffman Coding File Compression System (DAA Capstone Project)",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    subparsers = parser.add_subparsers(dest="command", help="Available commands")

    # Compress
    p_comp = subparsers.add_parser("compress", help="Compress a file into a .huff archive")
    p_comp.add_argument("input", help="Path to input file")
    p_comp.add_argument("output", nargs="?", help="Path to output .huff file (optional)")
    p_comp.set_defaults(func=cmd_compress)

    # Decompress
    p_decomp = subparsers.add_parser("decompress", help="Decompress a .huff archive")
    p_decomp.add_argument("input", help="Path to input .huff file")
    p_decomp.add_argument("output", nargs="?", help="Path to restored output file (optional)")
    p_decomp.set_defaults(func=cmd_decompress)

    # Analyze
    p_ana = subparsers.add_parser("analyze", help="Inspect file frequencies, entropy, and Huffman tree")
    p_ana.add_argument("input", help="Path to text file")
    p_ana.set_defaults(func=cmd_analyze)

    # Benchmark
    p_bench = subparsers.add_parser("benchmark", help="Run compression benchmark across files")
    p_bench.add_argument("--dir", default="samples", help="Directory containing test files (default: samples)")
    p_bench.add_argument("--markdown", action="store_true", help="Print table in Markdown format for reports")
    p_bench.set_defaults(func=cmd_benchmark)

    # Interactive
    p_inter = subparsers.add_parser("interactive", help="Start interactive text testing lab in terminal")
    p_inter.set_defaults(func=cmd_interactive)

    # GUI
    p_gui = subparsers.add_parser("gui", help="Launch Tkinter Desktop GUI")
    p_gui.set_defaults(func=cmd_gui)

    # Web Visualizer
    p_web = subparsers.add_parser("web", help="Start local web server for interactive browser visualizer")
    p_web.add_argument("--port", type=int, default=8080, help="Web server port (default: 8080)")
    p_web.set_defaults(func=cmd_web)

    if len(sys.argv) == 1:
        parser.print_help()
        sys.exit(0)

    args = parser.parse_args()
    if hasattr(args, "func"):
        args.func(args)
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
