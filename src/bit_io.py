"""
Bit-level I/O streams for Huffman Compression.
Enables writing and reading individual bits to and from standard byte streams.
"""

from typing import BinaryIO, Optional


class BitWriter:
    """
    Buffers individual bits and writes full bytes to an underlying binary stream.
    """
    def __init__(self, stream: BinaryIO):
        self.stream = stream
        self.buffer = 0
        self.bit_count = 0
        self.total_bits_written = 0

    def write_bit(self, bit: int) -> None:
        """Write a single bit (0 or 1)."""
        bit = 1 if bit else 0
        self.buffer = (self.buffer << 1) | bit
        self.bit_count += 1
        self.total_bits_written += 1

        if self.bit_count == 8:
            self.stream.write(bytes([self.buffer]))
            self.buffer = 0
            self.bit_count = 0

    def write_bits(self, value: int, num_bits: int) -> None:
        """Write `num_bits` from an integer value, most-significant bit first."""
        for i in range(num_bits - 1, -1, -1):
            bit = (value >> i) & 1
            self.write_bit(bit)

    def write_code(self, code_str: str) -> None:
        """Write a binary string code (e.g., '10110')."""
        for char in code_str:
            if char == '1':
                self.write_bit(1)
            elif char == '0':
                self.write_bit(0)
            else:
                raise ValueError(f"Invalid bit character in code: {char}")

    def write_byte(self, byte_val: int) -> None:
        """Write an 8-bit byte value bit-by-bit to maintain alignment with bit buffer."""
        self.write_bits(byte_val & 0xFF, 8)

    def flush(self) -> int:
        """
        Pad remaining bits with zeros to complete the final byte and flush to stream.
        Returns the number of padding bits added (0-7).
        """
        padding = 0
        if self.bit_count > 0:
            padding = 8 - self.bit_count
            self.buffer = self.buffer << padding
            self.stream.write(bytes([self.buffer]))
            self.buffer = 0
            self.bit_count = 0
        self.stream.flush()
        return padding


class BitReader:
    """
    Reads individual bits from an underlying binary stream.
    """
    def __init__(self, stream: BinaryIO):
        self.stream = stream
        self.buffer = 0
        self.bit_count = 0
        self.total_bits_read = 0
        self._eof_reached = False

    def read_bit(self) -> Optional[int]:
        """
        Read a single bit (0 or 1).
        Returns None if end-of-file is reached and buffer is empty.
        """
        if self.bit_count == 0:
            byte_data = self.stream.read(1)
            if not byte_data:
                self._eof_reached = True
                return None
            self.buffer = byte_data[0]
            self.bit_count = 8

        self.bit_count -= 1
        bit = (self.buffer >> self.bit_count) & 1
        self.total_bits_read += 1
        return bit

    def read_bits(self, num_bits: int) -> Optional[int]:
        """
        Read `num_bits` and return as an integer value.
        Returns None if EOF is encountered before all bits are read.
        """
        value = 0
        for _ in range(num_bits):
            bit = self.read_bit()
            if bit is None:
                return None
            value = (value << 1) | bit
        return value

    def read_byte(self) -> Optional[int]:
        """Read 8 bits as a single byte integer (0-255)."""
        return self.read_bits(8)

    @property
    def is_eof(self) -> bool:
        """Check if reader reached EOF and buffer is drained."""
        return self._eof_reached and self.bit_count == 0
