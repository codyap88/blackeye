"""Simple in-memory blockchain for the mining simulator."""

import time
from dataclasses import dataclass, field

from .block import Block, BlockHeader, Transaction, bits_to_target, target_to_difficulty
from .miner import DIFFICULTY_PRESETS, Miner, MiningResult

GENESIS_HASH = "0" * 64


@dataclass
class BlockchainStats:
    """Aggregate statistics for the blockchain."""

    total_blocks: int
    total_hashes: int
    total_time: float
    average_hash_rate: float
    total_btc_mined: float
    current_difficulty: float


class Blockchain:
    """A simplified in-memory blockchain for mining simulation."""

    BLOCK_REWARD = 6.25  # current Bitcoin block reward (post-2024 halving: 3.125)
    HALVING_INTERVAL = 210_000

    def __init__(self, difficulty: str = "easy"):
        if difficulty in DIFFICULTY_PRESETS:
            self.bits = DIFFICULTY_PRESETS[difficulty]
        else:
            self.bits = DIFFICULTY_PRESETS["easy"]

        self.chain: list[Block] = []
        self.pending_transactions: list[Transaction] = []
        self.miner = Miner(bits=self.bits)
        self.mining_results: list[MiningResult] = []
        self.miner_address = "miner_default"

    @property
    def height(self) -> int:
        return len(self.chain)

    @property
    def tip_hash(self) -> str:
        if self.chain:
            return self.chain[-1].block_hash
        return GENESIS_HASH

    def current_reward(self) -> float:
        """Calculate current block reward based on halving schedule."""
        halvings = self.height // self.HALVING_INTERVAL
        reward = 50.0  # initial reward
        for _ in range(halvings):
            reward /= 2
        return reward

    def add_transaction(self, sender: str, receiver: str, amount: float, fee: float = 0.0001):
        """Add a transaction to the pending pool."""
        import hashlib
        import os

        tx = Transaction(
            txid=hashlib.sha256(os.urandom(32)).hexdigest(),
            sender=sender,
            receiver=receiver,
            amount=amount,
            fee=fee,
        )
        self.pending_transactions.append(tx)
        return tx

    def mine_next_block(self, max_transactions: int = 10) -> MiningResult:
        """Mine the next block in the chain."""
        # Select transactions from the pending pool (highest fee first)
        sorted_txs = sorted(self.pending_transactions, key=lambda t: t.fee, reverse=True)
        block_txs = sorted_txs[:max_transactions]

        result = self.miner.mine_block(
            prev_hash=self.tip_hash,
            transactions=block_txs,
            block_reward=self.current_reward(),
            coinbase_address=self.miner_address,
        )

        if result.success:
            header = BlockHeader(
                version=2,
                prev_block_hash=self.tip_hash,
                merkle_root="0" * 64,
                timestamp=int(time.time()),
                bits=self.bits,
                nonce=result.nonce,
            )
            block = Block(header=header, transactions=block_txs)
            self.chain.append(block)

            # Remove mined transactions from pending pool
            mined_txids = {tx.txid for tx in block_txs}
            self.pending_transactions = [
                tx for tx in self.pending_transactions if tx.txid not in mined_txids
            ]

        self.mining_results.append(result)
        return result

    def get_stats(self) -> BlockchainStats:
        """Get aggregate blockchain statistics."""
        total_hashes = sum(r.hashes_computed for r in self.mining_results)
        total_time = sum(r.elapsed_seconds for r in self.mining_results)
        avg_rate = total_hashes / total_time if total_time > 0 else 0
        total_btc = sum(self.current_reward() for _ in self.chain)

        return BlockchainStats(
            total_blocks=self.height,
            total_hashes=total_hashes,
            total_time=total_time,
            average_hash_rate=avg_rate,
            total_btc_mined=total_btc,
            current_difficulty=self.miner.difficulty,
        )

    def set_difficulty(self, difficulty: str):
        """Change the mining difficulty."""
        if difficulty in DIFFICULTY_PRESETS:
            self.bits = DIFFICULTY_PRESETS[difficulty]
            self.miner.set_difficulty(self.bits)
