"""
Huffman Tree data structures, priority queue construction,
serialization, and ASCII visualization for DAA analysis.
"""

from typing import Optional, Dict, List, Tuple
from .bit_io import BitWriter, BitReader


class HuffmanNode:
    """
    Node in a Huffman Binary Tree.
    Leaf nodes hold an 8-bit byte value (0-255).
    Internal nodes combine the frequencies of their left and right children.
    """
    __slots__ = ('byte', 'freq', 'left', 'right', 'order')

    def __init__(
        self,
        byte: Optional[int] = None,
        freq: int = 0,
        left: Optional['HuffmanNode'] = None,
        right: Optional['HuffmanNode'] = None,
        order: int = 0
    ):
        self.byte = byte
        self.freq = freq
        self.left = left
        self.right = right
        self.order = order  # Tie-breaker for stable priority queue ordering

    def is_leaf(self) -> bool:
        return self.left is None and self.right is None

    def __lt__(self, other: 'HuffmanNode') -> bool:
        """
        Comparator for Min-Heap Priority Queue.
        Primary key: frequency (ascending)
        Secondary key: insertion order (ascending) for deterministic tree structure
        """
        if self.freq != other.freq:
            return self.freq < other.freq
        return self.order < other.order

    def __repr__(self) -> str:
        if self.is_leaf():
            char_repr = self._format_byte(self.byte)
            return f"Leaf({char_repr}, freq={self.freq})"
        return f"Node(freq={self.freq})"

    @staticmethod
    def _format_byte(byte_val: Optional[int]) -> str:
        if byte_val is None:
            return "None"
        # Printable ASCII representation or hex code
        if 32 <= byte_val <= 126:
            char = chr(byte_val)
            if char == ' ':
                return "'SPACE'"
            return f"'{char}'"
        elif byte_val == 10:
            return "'\\n'"
        elif byte_val == 13:
            return "'\\r'"
        elif byte_val == 9:
            return "'\\t'"
        else:
            return f"0x{byte_val:02X}"


def serialize_tree(node: HuffmanNode, writer: BitWriter) -> None:
    """
    Serializes a Huffman tree using pre-order traversal into the bitstream:
    - Internal Node: bit 0
    - Leaf Node: bit 1 followed by the 8-bit byte value
    """
    if node.is_leaf():
        writer.write_bit(1)
        writer.write_byte(node.byte if node.byte is not None else 0)
    else:
        writer.write_bit(0)
        serialize_tree(node.left, writer)
        serialize_tree(node.right, writer)


def deserialize_tree(reader: BitReader) -> HuffmanNode:
    """
    Reconstructs the Huffman tree from the bitstream using pre-order traversal.
    Because every internal node has strictly degree 2, tree structure is self-delimiting.
    """
    bit = reader.read_bit()
    if bit is None:
        raise ValueError("Unexpected EOF while parsing Huffman tree header")

    if bit == 1:
        byte_val = reader.read_byte()
        if byte_val is None:
            raise ValueError("Unexpected EOF while reading leaf byte value")
        return HuffmanNode(byte=byte_val, freq=0)
    else:
        left = deserialize_tree(reader)
        right = deserialize_tree(reader)
        return HuffmanNode(freq=0, left=left, right=right)


def generate_codes_from_tree(root: Optional[HuffmanNode]) -> Dict[int, str]:
    """
    Traverses the Huffman tree to generate prefix-free binary codes for each leaf.
    Left branch = '0', Right branch = '1'.
    Special case: If tree has only a single leaf, code is '0'.
    """
    codes: Dict[int, str] = {}
    if root is None:
        return codes

    if root.is_leaf():
        codes[root.byte] = "0"
        return codes

    def _traverse(node: Optional[HuffmanNode], current_code: List[str]):
        if node is None:
            return
        if node.is_leaf():
            codes[node.byte] = "".join(current_code)
            return

        current_code.append("0")
        _traverse(node.left, current_code)
        current_code.pop()

        current_code.append("1")
        _traverse(node.right, current_code)
        current_code.pop()

    _traverse(root, [])
    return codes


def render_ascii_tree(root: Optional[HuffmanNode], max_depth: int = 6) -> str:
    """
    Generates a clear ASCII visual tree representation for terminal output and report.
    """
    if root is None:
        return "(empty tree)"

    lines: List[str] = []

    def _build_lines(node: Optional[HuffmanNode], prefix: str = "", is_left: bool = True, depth: int = 0):
        if node is None:
            return
        if depth > max_depth:
            lines.append(prefix + ("└── " if is_left else "├── ") + "...")
            return

        connector = "└── " if is_left else "├── "
        node_str = repr(node)
        lines.append(prefix + connector + node_str)

        new_prefix = prefix + ("    " if is_left else "│   ")
        children = []
        if node.left is not None:
            children.append((node.left, True if node.right is None else False))
        if node.right is not None:
            children.append((node.right, True))

        for child, is_last in children:
            _build_lines(child, new_prefix, is_last, depth + 1)

    lines.append(repr(root))
    if root.left or root.right:
        if root.left:
            _build_lines(root.left, "", root.right is None, 1)
        if root.right:
            _build_lines(root.right, "", True, 1)

    return "\n".join(lines)


def get_tree_stats(root: Optional[HuffmanNode]) -> Dict[str, float]:
    """
    Calculates tree structural properties: total leaves, total nodes, min depth, max depth.
    """
    if root is None:
        return {"leaves": 0, "nodes": 0, "min_depth": 0, "max_depth": 0}

    leaves = 0
    total_nodes = 0
    min_depth = float('inf')
    max_depth = 0

    def _walk(node: Optional[HuffmanNode], depth: int):
        nonlocal leaves, total_nodes, min_depth, max_depth
        if node is None:
            return
        total_nodes += 1
        if node.is_leaf():
            leaves += 1
            min_depth = min(min_depth, depth)
            max_depth = max(max_depth, depth)
            return
        _walk(node.left, depth + 1)
        _walk(node.right, depth + 1)

    _walk(root, 0)
    return {
        "leaves": leaves,
        "nodes": total_nodes,
        "min_depth": 0 if min_depth == float('inf') else min_depth,
        "max_depth": max_depth
    }
