#!/bin/bash
# CARLA 0.9.15 Setup Script for Ubuntu 22.04
# Run: bash setup_carla.sh

set -e
PROJECT_DIR="$HOME/Desktop/VisalAutoRacing"
CARLA_DIR="$PROJECT_DIR/carla"

echo "============================================"
echo "  CARLA 0.9.15 Setup - VisalAutoRacing"
echo "============================================"

# Step 1: Create conda environment
echo ""
echo "[Step 1] Creating conda environment (Python 3.8)..."
if conda env list | grep -q "carla_racing"; then
    echo "  Environment 'carla_racing' already exists, skipping."
else
    conda create -n carla_racing python=3.8 -y
fi

# Step 2: Install Python packages
echo ""
echo "[Step 2] Installing Python packages..."
eval "$(conda shell.bash hook)"
conda activate carla_racing
pip install carla==0.9.15 numpy pygame matplotlib

# Step 3: Download CARLA
echo ""
echo "[Step 3] Downloading CARLA 0.9.15 (~15GB)..."
mkdir -p "$CARLA_DIR"
cd "$CARLA_DIR"

if [ -f "CarlaUE4.sh" ]; then
    echo "  CarlaUE4.sh already exists, skipping download."
else
    CARLA_URL="https://carla-releases.s3.us-east-005.backblazeb2.com/Linux/CARLA_0.9.15.tar.gz"
    echo "  Downloading from: $CARLA_URL"
    wget -q --show-progress "$CARLA_URL" -O CARLA_0.9.15.tar.gz

    echo "  Extracting..."
    tar -xzf CARLA_0.9.15.tar.gz
    rm CARLA_0.9.15.tar.gz
    echo "  Done!"
fi

# Step 4: Verify
echo ""
echo "============================================"
echo "  Setup Complete!"
echo "============================================"
echo ""
echo "To run CARLA:"
echo "  cd $CARLA_DIR"
echo "  ./CarlaUE4.sh -prefernvidia"
echo ""
echo "To test connection (in another terminal):"
echo "  conda activate carla_racing"
echo "  cd $PROJECT_DIR"
echo "  python test_carla_connection.py"
