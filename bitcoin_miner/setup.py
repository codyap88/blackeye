"""Setup script for the Bitcoin mining simulator."""

from setuptools import setup, find_packages

setup(
    name="bitcoin-miner",
    version="1.0.0",
    description="Bitcoin CPU Mining Simulator - educational proof-of-work demonstration",
    packages=find_packages(),
    python_requires=">=3.10",
    entry_points={
        "console_scripts": [
            "bitcoin-miner=bitcoin_miner.cli:main",
        ],
    },
)
