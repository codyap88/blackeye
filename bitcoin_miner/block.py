"""Bitcoin block structure and hashing."""

import hashlib
import struct
import time
from dataclasses import dataclass, field


@dataclass
class BlockHeader:
    """Represents a Bitcoin block header."""

    version: int
    prev_block_hash: str
    merkle_root: str
    timestamp: int
    bits: int  # compact difficulty target
    nonce: int = 0

    def serialize(self) -> bytes:
        """Serialize the block header into 80 bytes (Bitcoin protocol format)."""
        return struct.pack(
            "<I32s32sIII",
            self.version,
            bytes.fromhex(self.prev_block_hash)[::-1],
            bytes.fromhex(self.merkle_root)[::-1],
            self.timestamp,
            self.bits,
            self.nonce,
        )

    def hash(self) -> str:
        """Compute the double SHA-256 hash of the block header."""
        header_bytes = self.serialize()
        first_hash = hashlib.sha256(header_bytes).digest()
        second_hash = hashlib.sha256(first_hash).digest()
        return second_hash[::-1].hex()


@dataclass
class Transaction:
    """Simplified representation of a Bitcoin transaction."""

    txid: str
    sender: str
    receiver: str
    amount: float  # in BTC
    fee: float = 0.0


@dataclass
class Block:
    """Represents a full Bitcoin block."""

    header: BlockHeader
    transactions: list[Transaction] = field(default_factory=list)

    @property
    def block_hash(self) -> str:
        return self.header.hash()

    @property
    def tx_count(self) -> int:
        return len(self.transactions)

    def total_fees(self) -> float:
        return sum(tx.fee for tx in self.transactions)


def double_sha256(data: bytes) -> bytes:
    """Perform Bitcoin's double SHA-256 hash."""
    return hashlib.sha256(hashlib.sha256(data).digest()).digest()


def compute_merkle_root(txids: list[str]) -> str:
    """Compute the Merkle root from a list of transaction IDs."""
    if not txids:
        return "0" * 64

    hashes = [bytes.fromhex(txid)[::-1] for txid in txids]

    while len(hashes) > 1:
        if len(hashes) % 2 == 1:
            hashes.append(hashes[-1])  # duplicate last hash if odd

        next_level = []
        for i in range(0, len(hashes), 2):
            combined = hashes[i] + hashes[i + 1]
            next_level.append(double_sha256(combined))
        hashes = next_level

    return hashes[0][::-1].hex()


def bits_to_target(bits: int) -> int:
    """Convert compact 'bits' representation to full 256-bit target."""
    exponent = bits >> 24
    coefficient = bits & 0x007FFFFF
    if exponent <= 3:
        target = coefficient >> (8 * (3 - exponent))
    else:
        target = coefficient << (8 * (exponent - 3))
    return target


def target_to_difficulty(target: int) -> float:
    """Convert target to difficulty (relative to genesis block target)."""
    genesis_target = bits_to_target(0x1D00FFFF)
    if target == 0:
        return float("inf")
    return genesis_target / target
