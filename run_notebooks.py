#!/usr/bin/env python3
"""Execute Jupyter notebooks and save outputs."""

import subprocess
import sys
import os

def run_notebook(notebook_path):
    """Execute a Jupyter notebook and save it with outputs."""
    print(f"\n{'='*70}")
    print(f"Running: {notebook_path}")
    print(f"{'='*70}\n")

    # Execute notebook using nbconvert
    cmd = [
        "jupyter",
        "nbconvert",
        "--to", "notebook",
        "--execute",
        "--output", notebook_path,
        "--ExecutePreprocessor.timeout=600",
        notebook_path
    ]

    result = subprocess.run(cmd, cwd=os.getcwd())

    if result.returncode != 0:
        print(f"❌ Failed to execute {notebook_path}")
        return False

    print(f"✅ Successfully executed {notebook_path}")
    return True

def main():
    """Execute both notebooks in sequence."""
    print("📓 Starting Jupyter Notebook Execution")
    print(f"Working directory: {os.getcwd()}\n")

    notebooks = [
        "Udaplay_01_starter_project.ipynb",
        "Udaplay_02_starter_project.ipynb"
    ]

    all_success = True
    for notebook in notebooks:
        notebook_path = os.path.join(os.getcwd(), notebook)
        if not os.path.exists(notebook_path):
            print(f"❌ Notebook not found: {notebook_path}")
            all_success = False
            continue

        success = run_notebook(notebook_path)
        all_success = all_success and success

    print(f"\n{'='*70}")
    if all_success:
        print("✅ All notebooks executed successfully!")
        print("📝 Outputs are saved in the notebook files")
    else:
        print("❌ Some notebooks failed to execute")
        sys.exit(1)

    return 0

if __name__ == "__main__":
    sys.exit(main())
