#!/bin/bash
set -euo pipefail

echo "🔧 Installing Julia and Vela.jl dependencies..."

# Activate virtual environment
source .venv/bin/activate

# Debug system information
echo "🔍 System information:"
echo "Architecture: $(uname -m)"
echo "OS: $(uname -s)"
echo "Julia path: $(which julia 2>/dev/null || echo 'Not found')"

# Verify Julia installation
echo "📦 Verifying Julia installation..."
if ! command -v julia &> /dev/null; then
    echo "❌ Julia not found. Please check the Dockerfile Julia installation."
    echo "💡 This might be an architecture issue. Check if you're running on ARM64 vs x86_64."
    exit 1
fi

echo "✅ Julia found, checking version..."
julia --version

# Check if Julia can actually run (not just be found)
echo "🧪 Testing Julia execution..."
if ! julia -e "println(\"Julia is working!\")" 2>/dev/null; then
    echo "❌ Julia found but cannot execute. This might be an architecture mismatch."
    echo "💡 Try rebuilding the devcontainer with the updated Dockerfile."
    exit 1
fi

# Install Julia packages
echo "🎯 Installing Julia packages..."
julia -e "
using Pkg
Pkg.add([
    \"Vela\",
    \"Distributions\",
    \"DoubleFloats\",
    \"GeometricUnits\",
    \"JLSO\",
    \"LinearAlgebra\",
    \"LocalRegistry\",
    \"PkgVersion\",
    \"Unrolled\"
])
"

# Install pyvela
echo "🎯 Installing pyvela..."
pip install --no-cache-dir pyvela

# Install additional Python dependencies for Vela.jl
echo "🎯 Installing additional Python dependencies..."
pip install --no-cache-dir \
    juliacall \
    emcee \
    corner \
    h5py \
    nestle \
    dynesty \
    ptemcee

# Verify installations
echo "✅ Verifying installations..."
python -c "
import julia
import pyvela
import emcee
import corner
print('✅ All packages imported successfully!')
print(f'pyvela version: {pyvela.__version__}')
print(f'emcee version: {emcee.__version__}')
"

echo "✅ Julia and Vela.jl setup complete!"

