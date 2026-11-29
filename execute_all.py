#!/usr/bin/env python3
"""
Execute all project notebooks with sqlite3 workaround.
"""

import sys
import os
import subprocess
from pathlib import Path

# Apply sqlite3 workaround
try:
    import pysqlite3
    sys.modules['sqlite3'] = pysqlite3
    print("✓ Using pysqlite3 as sqlite3 backend")
except ImportError:
    print("⚠ pysqlite3 not available, using system sqlite3")

os.chdir(Path(__file__).parent)

def run_notebook(notebook_name, description):
    """Run a single notebook."""
    print("\n" + "=" * 70)
    print(f"{description}")
    print("=" * 70)
    print()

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

    result = subprocess.run(cmd)

    if result.returncode == 0:
        print(f"\n✅ {description} - SUCCESS")
        return True
    else:
        print(f"\n❌ {description} - FAILED")
        return False

def main():
    """Execute both notebooks."""
    print("╔═════════════════════════════════════════════════════════════════╗")
    print("║           RAG Game Agent - Notebook Execution                   ║")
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
                print("\n⚠ ChromaDB database not created (this may be expected)")

    print("\n" + "=" * 70)
    if all_success:
        print("✅ ALL NOTEBOOKS EXECUTED SUCCESSFULLY!")
        print("=" * 70)
        print("\nNotebooks are ready for submission with outputs:")
        print("  • Udaplay_01_starter_project.ipynb")
        print("  • Udaplay_02_starter_project.ipynb")
        print()
        return 0
    else:
        print("❌ SOME NOTEBOOKS FAILED")
        print("=" * 70)
        return 1

if __name__ == "__main__":
    sys.exit(main())
