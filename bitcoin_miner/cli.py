"""Command-line interface for the Bitcoin mining simulator."""

import argparse
import signal
import sys
import time

from .blockchain import Blockchain
from .miner import DIFFICULTY_PRESETS, Miner, MiningResult


def format_hash_rate(rate: float) -> str:
    """Format hash rate with appropriate unit."""
    if rate >= 1e12:
        return f"{rate / 1e12:.2f} TH/s"
    elif rate >= 1e9:
        return f"{rate / 1e9:.2f} GH/s"
    elif rate >= 1e6:
        return f"{rate / 1e6:.2f} MH/s"
    elif rate >= 1e3:
        return f"{rate / 1e3:.2f} KH/s"
    return f"{rate:.2f} H/s"


def format_time(seconds: float) -> str:
    """Format elapsed time."""
    if seconds < 1:
        return f"{seconds * 1000:.1f}ms"
    elif seconds < 60:
        return f"{seconds:.2f}s"
    elif seconds < 3600:
        return f"{seconds / 60:.1f}m {seconds % 60:.0f}s"
    return f"{seconds / 3600:.1f}h"


def print_banner():
    """Print the app banner."""
    banner = r"""
  ____  _ _          _         __  __ _
 | __ )(_) |_ ___ __(_)_ __   |  \/  (_)_ __   ___ _ __
 |  _ \| | __/ __/ _` | '_ \  | |\/| | | '_ \ / _ \ '__|
 | |_) | | || (_| (_| | | | | | |  | | | | | |  __/ |
 |____/|_|\__\___\__,_|_| |_| |_|  |_|_|_| |_|\___|_|

              [ CPU Mining Simulator v1.0 ]
    """
    print(banner)


def print_result(result: MiningResult, block_num: int):
    """Print a mining result."""
    if result.success:
        print(f"\n  [BLOCK #{block_num}] MINED!")
        print(f"  Hash:     {result.block_hash}")
        print(f"  Nonce:    {result.nonce:,}")
        print(f"  Hashes:   {result.hashes_computed:,}")
        print(f"  Time:     {format_time(result.elapsed_seconds)}")
        print(f"  Rate:     {format_hash_rate(result.hash_rate)}")
    else:
        print(f"\n  Block #{block_num}: Failed to mine (exhausted nonce space)")


def cmd_mine(args):
    """Handle the 'mine' subcommand."""
    print_banner()

    difficulty = args.difficulty
    num_blocks = args.blocks
    address = args.address

    print(f"  Difficulty: {difficulty}")
    print(f"  Blocks:     {num_blocks}")
    print(f"  Address:    {address}")
    print(f"  {'─' * 50}")

    blockchain = Blockchain(difficulty=difficulty)
    blockchain.miner_address = address

    # Handle Ctrl+C gracefully
    def signal_handler(sig, frame):
        print("\n\n  Mining stopped by user.")
        stats = blockchain.get_stats()
        print_stats(stats)
        sys.exit(0)

    signal.signal(signal.SIGINT, signal_handler)

    for i in range(num_blocks):
        print(f"\n  Mining block #{blockchain.height + 1}...", end="", flush=True)
        result = blockchain.mine_next_block()
        print_result(result, blockchain.height)

    stats = blockchain.get_stats()
    print_stats(stats)


def print_stats(stats):
    """Print blockchain statistics."""
    print(f"\n  {'═' * 50}")
    print(f"  MINING SUMMARY")
    print(f"  {'─' * 50}")
    print(f"  Blocks mined:      {stats.total_blocks}")
    print(f"  Total hashes:      {stats.total_hashes:,}")
    print(f"  Total time:        {format_time(stats.total_time)}")
    print(f"  Avg hash rate:     {format_hash_rate(stats.average_hash_rate)}")
    print(f"  BTC earned:        {stats.total_btc_mined:.8f} BTC")
    print(f"  Difficulty:        {stats.current_difficulty:.4f}")
    print(f"  {'═' * 50}\n")


def cmd_benchmark(args):
    """Handle the 'benchmark' subcommand."""
    print_banner()
    print("  Running benchmark across difficulty levels...\n")

    levels = ["trivial", "easy", "medium"]
    if args.full:
        levels.append("hard")

    for level in levels:
        print(f"  [{level.upper()}] Mining 1 block...", end="", flush=True)
        miner = Miner(bits=DIFFICULTY_PRESETS[level])
        result = miner.mine_block(prev_hash="0" * 64)
        if result.success:
            print(f" done in {format_time(result.elapsed_seconds)} "
                  f"({result.hashes_computed:,} hashes, "
                  f"{format_hash_rate(result.hash_rate)})")
        else:
            print(" failed")

    print()


def cmd_info(args):
    """Handle the 'info' subcommand."""
    print_banner()
    print("  Bitcoin Mining - How It Works")
    print(f"  {'─' * 50}")
    print("""
  Bitcoin mining secures the network through proof-of-work:

  1. BLOCK HEADER: Each block has an 80-byte header containing
     the version, previous block hash, Merkle root of transactions,
     timestamp, difficulty target (bits), and a nonce.

  2. DOUBLE SHA-256: The header is hashed using SHA-256 twice:
     hash = SHA256(SHA256(header))

  3. TARGET: The resulting hash must be less than the current
     target value. Lower target = higher difficulty.

  4. NONCE: Miners increment the nonce (0 to 2^32) and re-hash
     until the hash meets the target, or the nonce space is
     exhausted.

  5. REWARD: The miner who finds a valid hash earns the block
     reward (currently 3.125 BTC after the 2024 halving) plus
     transaction fees.

  6. DIFFICULTY ADJUSTMENT: Every 2,016 blocks (~2 weeks),
     the difficulty adjusts so blocks arrive every ~10 minutes.

  Difficulty presets in this simulator:""")

    for name, bits in DIFFICULTY_PRESETS.items():
        from .block import bits_to_target, target_to_difficulty
        target = bits_to_target(bits)
        diff = target_to_difficulty(target)
        print(f"    {name:10s}  difficulty={diff:.4f}  bits=0x{bits:08X}")

    print()


def main():
    """Entry point for the CLI."""
    parser = argparse.ArgumentParser(
        prog="bitcoin-miner",
        description="Bitcoin CPU Mining Simulator",
    )
    subparsers = parser.add_subparsers(dest="command", help="Available commands")

    # mine command
    mine_parser = subparsers.add_parser("mine", help="Mine blocks")
    mine_parser.add_argument(
        "-d", "--difficulty",
        choices=list(DIFFICULTY_PRESETS.keys()),
        default="easy",
        help="Mining difficulty preset (default: easy)",
    )
    mine_parser.add_argument(
        "-n", "--blocks",
        type=int,
        default=5,
        help="Number of blocks to mine (default: 5)",
    )
    mine_parser.add_argument(
        "-a", "--address",
        default="1SimulatedMinerAddress",
        help="Miner reward address",
    )
    mine_parser.set_defaults(func=cmd_mine)

    # benchmark command
    bench_parser = subparsers.add_parser("benchmark", help="Run mining benchmark")
    bench_parser.add_argument(
        "--full",
        action="store_true",
        help="Include 'hard' difficulty (may be slow)",
    )
    bench_parser.set_defaults(func=cmd_benchmark)

    # info command
    info_parser = subparsers.add_parser("info", help="Learn about Bitcoin mining")
    info_parser.set_defaults(func=cmd_info)

    args = parser.parse_args()

    if args.command is None:
        parser.print_help()
        sys.exit(1)

    args.func(args)


if __name__ == "__main__":
    main()
