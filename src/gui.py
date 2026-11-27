"""
Modern Tkinter Graphical User Interface for Huffman File Compression.
Features File Compression, File Decompression, and an Interactive Text Lab
with real-time Shannon Entropy and Huffman Tree visualizer.
"""

import os
import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext
from typing import Optional

from .huffman import HuffmanEngine
from .analyzer import CompressionAnalyzer


class HuffmanGUI:
    """Tkinter Desktop Application."""

    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("Huffman File Compression System - DAA Capstone")
        self.root.geometry("860x650")
        self.root.minsize(720, 500)

        # Style configuration
        self.style = ttk.Style()
        try:
            self.style.theme_use("clam")
        except Exception:
            pass

        self._build_ui()

    def _build_ui(self):
        # Header banner
        header_frame = tk.Frame(self.root, bg="#1e293b", pady=12, padx=16)
        header_frame.pack(fill=tk.X)

        title_lbl = tk.Label(
            header_frame,
            text="Huffman Coding File Compression System",
            font=("Helvetica", 16, "bold"),
            fg="#f8fafc",
            bg="#1e293b",
        )
        title_lbl.pack(anchor="w")

        sub_lbl = tk.Label(
            header_frame,
            text="Greedy Algorithm • Prefix-Free Coding • Bit-Level Packing • DAA Capstone Project",
            font=("Helvetica", 10),
            fg="#94a3b8",
            bg="#1e293b",
        )
        sub_lbl.pack(anchor="w")

        # Notebook (Tabs)
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=12, pady=12)

        # Tab 1: File Compression & Decompression
        self.tab_files = ttk.Frame(self.notebook, padding=12)
        self.notebook.add(self.tab_files, text=" 📁 File Operations ")
        self._build_file_tab()

        # Tab 2: Interactive Text Lab & Real-Time Analyzer
        self.tab_lab = ttk.Frame(self.notebook, padding=12)
        self.notebook.add(self.tab_lab, text=" 🔬 Interactive Visualizer Lab ")
        self._build_lab_tab()

    def _build_file_tab(self):
        # File compression section
        comp_frame = ttk.LabelFrame(self.tab_files, text="Compress File (.txt -> .huff)", padding=10)
        comp_frame.pack(fill=tk.X, pady=6)

        self.comp_input_var = tk.StringVar()
        ttk.Label(comp_frame, text="Input File:").grid(row=0, column=0, sticky="w", padx=4, pady=4)
        ttk.Entry(comp_frame, textvariable=self.comp_input_var, width=54).grid(row=0, column=1, padx=4, pady=4)
        ttk.Button(comp_frame, text="Browse...", command=self._browse_compress_input).grid(row=0, column=2, padx=4, pady=4)

        ttk.Button(comp_frame, text="⚡ Compress File", command=self._do_compress).grid(row=1, column=1, sticky="w", padx=4, pady=6)

        # File decompression section
        decomp_frame = ttk.LabelFrame(self.tab_files, text="Decompress File (.huff -> original)", padding=10)
        decomp_frame.pack(fill=tk.X, pady=6)

        self.decomp_input_var = tk.StringVar()
        ttk.Label(decomp_frame, text="Compressed File:").grid(row=0, column=0, sticky="w", padx=4, pady=4)
        ttk.Entry(decomp_frame, textvariable=self.decomp_input_var, width=54).grid(row=0, column=1, padx=4, pady=4)
        ttk.Button(decomp_frame, text="Browse...", command=self._browse_decomp_input).grid(row=0, column=2, padx=4, pady=4)

        ttk.Button(decomp_frame, text="🔓 Decompress File", command=self._do_decompress).grid(row=1, column=1, sticky="w", padx=4, pady=6)

        # Output / Results display
        results_frame = ttk.LabelFrame(self.tab_files, text="Operation Statistics & Analysis", padding=10)
        results_frame.pack(fill=tk.BOTH, expand=True, pady=6)

        self.file_results_text = scrolledtext.ScrolledText(results_frame, font=("Courier", 10), height=12)
        self.file_results_text.pack(fill=tk.BOTH, expand=True)

    def _browse_compress_input(self):
        path = filedialog.askopenfilename(title="Select File to Compress")
        if path:
            self.comp_input_var.set(path)

    def _browse_decomp_input(self):
        path = filedialog.askopenfilename(title="Select .huff File to Decompress", filetypes=[("Huffman files", "*.huff"), ("All files", "*.*")])
        if path:
            self.decomp_input_var.set(path)

    def _do_compress(self):
        input_path = self.comp_input_var.get().strip()
        if not input_path or not os.path.isfile(input_path):
            messagebox.showerror("Error", "Please select a valid input file to compress.")
            return

        output_path = filedialog.asksaveasfilename(
            title="Save Compressed File As",
            initialfile=os.path.basename(input_path) + ".huff",
            defaultextension=".huff",
            filetypes=[("Huffman files", "*.huff")]
        )
        if not output_path:
            return

        try:
            stats = HuffmanEngine.compress_file(input_path, output_path)
            self.file_results_text.delete("1.0", tk.END)

            res = (
                f"✅ COMPRESSION SUCCESSFUL!\n"
                f"{'='*60}\n"
                f"Source File:         {stats['input_file']}\n"
                f"Target File:         {stats['output_file']}\n"
                f"Original Size:       {stats['original_size_bytes']:,} bytes\n"
                f"Compressed Size:     {stats['compressed_size_bytes']:,} bytes\n"
                f"Space Savings:       {stats['space_saving_percent']}%\n"
                f"Compression Ratio:   {stats['compression_ratio_percent']}%\n"
                f"Time Taken:          {stats['compression_time_ms']} ms\n"
                f"Shannon Entropy:     {stats['entropy_bits_per_symbol']} bits/symbol\n"
                f"Avg Code Length:     {stats['avg_code_length_bits']} bits/symbol\n"
                f"Coding Efficiency:   {stats['efficiency_percent']}%\n"
                f"Original SHA-256:    {stats['sha256_original']}\n"
                f"{'='*60}\n\n"
                f"ASCII HUFFMAN TREE (depth <= 4):\n"
                f"{stats.get('ascii_tree', '')}\n"
            )
            self.file_results_text.insert(tk.END, res)
            messagebox.showinfo("Success", f"File compressed successfully!\nSpace Saved: {stats['space_saving_percent']}%")
        except Exception as e:
            messagebox.showerror("Compression Failed", str(e))

    def _do_decompress(self):
        input_path = self.decomp_input_var.get().strip()
        if not input_path or not os.path.isfile(input_path):
            messagebox.showerror("Error", "Please select a valid .huff file to decompress.")
            return

        default_name = os.path.basename(input_path)
        if default_name.endswith(".huff"):
            default_name = default_name[:-5]
        else:
            default_name += ".decompressed"

        output_path = filedialog.asksaveasfilename(
            title="Save Decompressed File As",
            initialfile=default_name,
        )
        if not output_path:
            return

        try:
            stats = HuffmanEngine.decompress_file(input_path, output_path)
            self.file_results_text.delete("1.0", tk.END)

            res = (
                f"✅ DECOMPRESSION SUCCESSFUL!\n"
                f"{'='*60}\n"
                f"Source Archive:      {stats['input_file']}\n"
                f"Restored File:       {stats['output_file']}\n"
                f"Restored Size:       {stats['decompressed_size_bytes']:,} bytes\n"
                f"Time Taken:          {stats['decompression_time_ms']} ms\n"
                f"Restored SHA-256:    {stats['sha256_decompressed']}\n"
                f"{'='*60}\n"
            )
            self.file_results_text.insert(tk.END, res)
            messagebox.showinfo("Success", "File restored with exact bit-level integrity!")
        except Exception as e:
            messagebox.showerror("Decompression Failed", str(e))

    def _build_lab_tab(self):
        # Top: Text input
        input_box_frame = ttk.LabelFrame(self.tab_lab, text="Type or Paste Text to Analyze Live", padding=8)
        input_box_frame.pack(fill=tk.X, pady=4)

        self.lab_input = tk.Text(input_box_frame, height=4, font=("Helvetica", 11))
        self.lab_input.pack(fill=tk.X, pady=4)
        self.lab_input.insert(tk.END, "ABRACADABRA")

        btn_row = tk.Frame(input_box_frame)
        btn_row.pack(fill=tk.X)
        ttk.Button(btn_row, text="🔬 Analyze & Generate Huffman Codes", command=self._analyze_lab_text).pack(side=tk.LEFT, padx=4)

        # Bottom split: Codes table & Tree
        paned = ttk.PanedWindow(self.tab_lab, orient=tk.HORIZONTAL)
        paned.pack(fill=tk.BOTH, expand=True, pady=6)

        left_frame = ttk.LabelFrame(paned, text="Character Frequencies & Binary Codes", padding=6)
        paned.add(left_frame, weight=1)

        self.lab_table_text = scrolledtext.ScrolledText(left_frame, font=("Courier", 10))
        self.lab_table_text.pack(fill=tk.BOTH, expand=True)

        right_frame = ttk.LabelFrame(paned, text="Huffman Tree Structure & Metrics", padding=6)
        paned.add(right_frame, weight=1)

        self.lab_tree_text = scrolledtext.ScrolledText(right_frame, font=("Courier", 10))
        self.lab_tree_text.pack(fill=tk.BOTH, expand=True)

        # Trigger initial lab analysis
        self._analyze_lab_text()

    def _analyze_lab_text(self):
        text = self.lab_input.get("1.0", tk.END).strip()
        if not text:
            return

        data = text.encode("utf-8")
        compressed, stats = HuffmanEngine.compress_bytes(data)

        # Populate left table
        code_table = CompressionAnalyzer.format_code_table(stats["frequencies"], stats["codes"])
        self.lab_table_text.delete("1.0", tk.END)
        self.lab_table_text.insert(tk.END, code_table)

        # Populate right tree & metrics
        tree_info = (
            f"Shannon Entropy:   {stats['entropy_bits_per_symbol']} bits/symbol\n"
            f"Avg Code Length:   {stats['avg_code_length_bits']} bits/symbol\n"
            f"Coding Efficiency: {stats['efficiency_percent']}%\n"
            f"Original Size:     {stats['original_size_bytes']} bytes ({stats['original_size_bits']} bits)\n"
            f"Compressed Size:   {stats['compressed_size_bytes']} bytes ({stats['compressed_size_bits']} bits)\n"
            f"Space Savings:     {stats['space_saving_percent']}%\n"
            f"{'='*40}\n"
            f"ASCII Tree Representation:\n"
            f"{stats.get('ascii_tree', '')}\n"
        )
        self.lab_tree_text.delete("1.0", tk.END)
        self.lab_tree_text.insert(tk.END, tree_info)


def launch_gui():
    """Starts the Tkinter UI."""
    root = tk.Tk()
    app = HuffmanGUI(root)
    root.mainloop()
