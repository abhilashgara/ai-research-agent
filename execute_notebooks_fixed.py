#!/usr/bin/env python3
"""
Execute all project notebooks with necessary compatibility patches.
"""

import sys
import os

# =============================================================================
# Apply Python 3.10+ compatibility patches BEFORE importing anything else
# =============================================================================

# Patch 1: Fix collections.Mapping (moved to collections.abc in Python 3.9+)
import collections
if not hasattr(collections, 'Mapping'):
    from collections.abc import Mapping, MutableMapping, Sequence, MutableSequence, Set, MutableSet
    collections.Mapping = Mapping
    collections.MutableMapping = MutableMapping
    collections.Sequence = Sequence
    collections.MutableSequence = MutableSequence
    collections.Set = Set
    collections.MutableSet = MutableSet

# Patch 2: Fix sqlite3 version requirement for chromadb
try:
    import pysqlite3
    sys.modules['sqlite3'] = pysqlite3
    print("✓ Using pysqlite3 as sqlite3 backend for chromadb compatibility")
except ImportError:
    print("⚠ pysqlite3 not available, using system sqlite3")

# =============================================================================
# Now import the rest of the modules
# =============================================================================

import subprocess
from pathlib import Path

os.chdir(Path(__file__).parent)

def run_notebook(notebook_name, description):
    """Run a single notebook with proper environment."""
    print("\n" + "=" * 70)
    print(f"{description}")
    print("=" * 70)
    print()

    # Create environment with the patches applied
    env = os.environ.copy()
    env['PYTHONSTARTUP'] = str(Path(__file__).absolute())

    cmd = [
        sys.executable, "-m", "jupyter",
        "nbconvert",
        "--to", "notebook",
        "--execute",
        "--output", notebook_name,
        "--ExecutePreprocessor.timeout=1200",
        "--ExecutePreprocessor.kernel_name=python3",
        notebook_name
    ]

    result = subprocess.run(cmd, env=env)

    if result.returncode == 0:
        print(f"\n✅ {description} - SUCCESS")
        return True
    else:
        print(f"\n❌ {description} - FAILED (exit code: {result.returncode})")
        return False

def main():
    """Execute both notebooks."""
    print("╔═════════════════════════════════════════════════════════════════╗")
    print("║           RAG Game Agent - Notebook Execution                   ║")
    print("║           With Python 3.10+ Compatibility Patches               ║")
    print("╚═════════════════════════════════════════════════════════════════╝")
    print()

    # Verify notebooks exist
    notebooks = [
        ("Udaplay_01_starter_project.ipynb", "PART 1: Vector Database Setup"),
        ("Udaplay_02_starter_project.ipynb", "PART 2: Agent Implementation"),
    ]

    for nb_name, _ in notebooks:
        if not Path(nb_name).exists():
            print(f"❌ Notebook not found: {nb_name}")
            return 1

    print("✓ All notebooks found")
    print()

    # Run notebooks
    all_success = True
    for nb_name, description in notebooks:
        success = run_notebook(nb_name, description)
        all_success = all_success and success

        # Check for database after Part 1
        if "Part 1" in description:
            if Path("chromadb").exists():
                print("\n✓ ChromaDB database created successfully")
            else:
                print("\n⚠ ChromaDB database not found (this may be expected)")

    print("\n" + "=" * 70)
    if all_success:
        print("✅ ALL NOTEBOOKS EXECUTED SUCCESSFULLY!")
        print("=" * 70)
        print("\nNotebooks are ready for submission with outputs:")
        print("  • Udaplay_01_starter_project.ipynb")
        print("  • Udaplay_02_starter_project.ipynb")
        print()
        print("NEXT STEPS:")
        print("  1. Clear the .env file (remove any API keys)")
        print("  2. Submit the workspace")
        print()
        return 0
    else:
        print("❌ SOME NOTEBOOKS FAILED")
        print("=" * 70)
        print("\nTroubleshooting:")
        print("  1. Check the error messages above")
        print("  2. Ensure all dependencies are installed: pip install -r requirements.txt")
        print("  3. Try running notebooks manually: jupyter notebook")
        print()
        return 1

if __name__ == "__main__":
    sys.exit(main())
