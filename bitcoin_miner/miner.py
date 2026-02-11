"""Bitcoin mining engine with proof-of-work implementation."""

import hashlib
import os
import time
from dataclasses import dataclass

from .block import (
    Block,
    BlockHeader,
    Transaction,
    bits_to_target,
    compute_merkle_root,
    target_to_difficulty,
)


@dataclass
class MiningResult:
    """Result of a mining attempt."""

    success: bool
    block_hash: str
    nonce: int
    hashes_computed: int
    elapsed_seconds: float
    hash_rate: float  # hashes per second
    difficulty: float


class Miner:
    """Bitcoin proof-of-work miner."""

    # Default bits value for easy difficulty (good for simulation)
    DEFAULT_BITS = 0x1F00FFFF  # very easy target for CPU demo

    def __init__(self, bits: int | None = None):
        self.bits = bits or self.DEFAULT_BITS
        self.target = bits_to_target(self.bits)
        self.difficulty = target_to_difficulty(self.target)
        self._stop_flag = False

    def stop(self):
        """Signal the miner to stop."""
        self._stop_flag = True

    def mine_block(
        self,
        prev_hash: str,
        transactions: list[Transaction] | None = None,
        version: int = 2,
        max_nonce: int = 2**32,
        coinbase_address: str = "miner",
        block_reward: float = 6.25,
    ) -> MiningResult:
        """
        Mine a single block by iterating nonces until the hash meets the target.

        Args:
            prev_hash: Hash of the previous block.
            transactions: List of transactions to include.
            version: Block version number.
            max_nonce: Maximum nonce to try before giving up.
            coinbase_address: Address to receive the coinbase reward.
            block_reward: BTC reward for mining the block.

        Returns:
            MiningResult with mining outcome details.
        """
        self._stop_flag = False

        if transactions is None:
            transactions = []

        # Create coinbase transaction
        coinbase_tx = Transaction(
            txid=hashlib.sha256(os.urandom(32)).hexdigest(),
            sender="coinbase",
            receiver=coinbase_address,
            amount=block_reward + sum(tx.fee for tx in transactions),
            fee=0.0,
        )
        all_transactions = [coinbase_tx] + transactions

        # Compute Merkle root
        txids = [tx.txid for tx in all_transactions]
        merkle_root = compute_merkle_root(txids)

        # Build block header
        header = BlockHeader(
            version=version,
            prev_block_hash=prev_hash,
            merkle_root=merkle_root,
            timestamp=int(time.time()),
            bits=self.bits,
            nonce=0,
        )

        target_hex = format(self.target, "064x")
        start_time = time.time()
        hashes_computed = 0

        for nonce in range(max_nonce):
            if self._stop_flag:
                break

            header.nonce = nonce
            block_hash = header.hash()
            hashes_computed += 1

            if block_hash < target_hex:
                elapsed = time.time() - start_time
                hash_rate = hashes_computed / elapsed if elapsed > 0 else 0

                return MiningResult(
                    success=True,
                    block_hash=block_hash,
                    nonce=nonce,
                    hashes_computed=hashes_computed,
                    elapsed_seconds=elapsed,
                    hash_rate=hash_rate,
                    difficulty=self.difficulty,
                )

        elapsed = time.time() - start_time
        hash_rate = hashes_computed / elapsed if elapsed > 0 else 0

        return MiningResult(
            success=False,
            block_hash="",
            nonce=0,
            hashes_computed=hashes_computed,
            elapsed_seconds=elapsed,
            hash_rate=hash_rate,
            difficulty=self.difficulty,
        )

    def set_difficulty(self, bits: int):
        """Update the mining difficulty."""
        self.bits = bits
        self.target = bits_to_target(bits)
        self.difficulty = target_to_difficulty(self.target)


# Preset difficulty levels for simulation
DIFFICULTY_PRESETS = {
    "trivial": 0x2100FFFF,   # ~1 hash to solve
    "easy": 0x1F00FFFF,      # a few hundred hashes
    "medium": 0x1E00FFFF,    # thousands of hashes
    "hard": 0x1D00FFFF,      # hundreds of thousands
    "bitcoin": 0x1703024E,   # approximate real Bitcoin difficulty (illustrative)
}
