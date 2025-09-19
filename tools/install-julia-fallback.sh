#!/bin/bash
set -euo pipefail

echo "🔧 Fallback Julia installation script..."

# Activate virtual environment
source .venv/bin/activate

# Check if Julia is already working
if command -v julia &> /dev/null; then
    echo "✅ Julia is already installed and working"
    julia --version
    exit 0
fi

# Detect architecture
ARCH=$(uname -m)
echo "🔍 Detected architecture: $ARCH"

# Set Julia architecture based on system architecture
if [ "$ARCH" = "x86_64" ]; then
    JULIA_ARCH="x64"
elif [ "$ARCH" = "aarch64" ] || [ "$ARCH" = "arm64" ]; then
    JULIA_ARCH="aarch64"
else
    echo "❌ Unsupported architecture: $ARCH"
    exit 1
fi

echo "📦 Installing Julia for architecture: $JULIA_ARCH"

# Create temporary directory
TEMP_DIR=$(mktemp -d)
cd "$TEMP_DIR"

# Download and install Julia
JULIA_VERSION="1.10.0"
JULIA_URL="https://julialang-s3.julialang.org/bin/linux/${JULIA_ARCH}/${JULIA_VERSION}/julia-${JULIA_VERSION}-linux-${JULIA_ARCH}.tar.gz"

echo "⬇️ Downloading Julia from: $JULIA_URL"
wget -q "$JULIA_URL" -O julia.tar.gz

echo "📦 Extracting Julia..."
tar -xzf julia.tar.gz

echo "🔧 Installing Julia to /usr/local..."
sudo cp -r julia-${JULIA_VERSION}/* /usr/local/

# Create symlinks
sudo ln -sf /usr/local/bin/julia /usr/local/bin/julia
sudo ln -sf /usr/local/bin/julia-debug /usr/local/bin/julia-debug

# Clean up
cd /
rm -rf "$TEMP_DIR"

# Verify installation
echo "✅ Verifying Julia installation..."
julia --version

echo "✅ Julia installation completed successfully!"

