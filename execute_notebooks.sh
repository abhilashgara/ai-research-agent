#!/bin/bash

# Execute Jupyter Notebooks and save outputs
# This script runs the RAG Game Agent notebooks in sequence

set -e

echo "================================"
echo "RAG Game Agent - Notebook Execution"
echo "================================"
echo ""

PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$PROJECT_DIR"

echo "📂 Project Directory: $PROJECT_DIR"
echo "🐍 Python Version: $(python3 --version)"
echo ""

# Check if notebooks exist
if [[ ! -f "Udaplay_01_starter_project.ipynb" ]]; then
    echo "❌ Part 1 notebook not found!"
    exit 1
fi

if [[ ! -f "Udaplay_02_starter_project.ipynb" ]]; then
    echo "❌ Part 2 notebook not found!"
    exit 1
fi

echo "✓ Both notebooks found"
echo ""

# Execute Part 1
echo "================================"
echo "PART 1: Vector Database Setup"
echo "================================"
echo ""

jupyter nbconvert \
    --to notebook \
    --execute \
    --output Udaplay_01_starter_project.ipynb \
    --ExecutePreprocessor.timeout=600 \
    --ExecutePreprocessor.kernel_name=python3 \
    Udaplay_01_starter_project.ipynb

echo ""
echo "✅ Part 1 Complete!"
echo ""

# Check if chromadb was created
if [[ -d "chromadb" ]]; then
    echo "✓ ChromaDB database created at: chromadb/"
    ls -lh chromadb/
else
    echo "⚠️ Warning: chromadb folder not found after Part 1"
fi

echo ""

# Execute Part 2
echo "================================"
echo "PART 2: Agent Implementation"
echo "================================"
echo ""

jupyter nbconvert \
    --to notebook \
    --execute \
    --output Udaplay_02_starter_project.ipynb \
    --ExecutePreprocessor.timeout=600 \
    --ExecutePreprocessor.kernel_name=python3 \
    Udaplay_02_starter_project.ipynb

echo ""
echo "✅ Part 2 Complete!"
echo ""

echo "================================"
echo "✅ All Notebooks Executed Successfully!"
echo "================================"
echo ""
echo "Output notebooks are ready for submission:"
echo "  - Udaplay_01_starter_project.ipynb (with outputs)"
echo "  - Udaplay_02_starter_project.ipynb (with outputs)"
echo ""
echo "Next steps:"
echo "1. Clear the .env file (remove any API keys)"
echo "2. Submit the project workspace"
echo ""
