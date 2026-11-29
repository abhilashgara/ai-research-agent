#!/usr/bin/env python3
"""
Run Part 1 notebook with SQLite3 workaround.

This script works around chromadb's sqlite3 version requirement by using pysqlite3-binary.
"""

import sys
import os

# Workaround for chromadb's sqlite3 requirement
try:
    import pysqlite3
    sys.modules['sqlite3'] = pysqlite3
except ImportError:
    print("⚠️ pysqlite3 not available, using system sqlite3 (may fail if version too old)")

# Now import the necessary modules
import subprocess
import json
from pathlib import Path

def main():
    """Execute Part 1 notebook."""
    notebook_path = Path.cwd() / "Udaplay_01_starter_project.ipynb"

    if not notebook_path.exists():
        print(f"❌ Notebook not found: {notebook_path}")
        return 1

    print("=" * 70)
    print("Part 1: RAG Pipeline - Game Data Embedding and Vector Database Setup")
    print("=" * 70)
    print()

    # Execute notebook
    cmd = [
        sys.executable, "-m", "jupyter",
        "nbconvert",
        "--to", "notebook",
        "--execute",
        "--output", str(notebook_path),
        "--ExecutePreprocessor.timeout=600",
        "--ExecutePreprocessor.kernel_name=python3",
        str(notebook_path)
    ]

    print(f"Command: {' '.join(cmd)}\n")

    result = subprocess.run(cmd, cwd=Path.cwd())

    if result.returncode == 0:
        print("\n" + "=" * 70)
        print("✅ Part 1 Complete!")
        print("=" * 70)

        # Check if chromadb was created
        chromadb_path = Path.cwd() / "chromadb"
        if chromadb_path.exists():
            print(f"\n✓ ChromaDB database created at: {chromadb_path}")
        else:
            print("\n⚠️ Warning: chromadb folder not found")

        return 0
    else:
        print("\n" + "=" * 70)
        print("❌ Part 1 Failed!")
        print("=" * 70)
        return 1

if __name__ == "__main__":
    sys.exit(main())
