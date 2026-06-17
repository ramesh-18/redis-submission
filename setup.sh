#!/bin/bash
set -e

echo "===================================================="
echo "   Redis Cluster Tool - Prerequisites Bootstrap"
echo "===================================================="

# Check OS
OS="$(uname -s)"
echo "Detected OS: $OS"

if [ "$OS" = "Linux" ]; then
    echo "Checking and installing dependencies for Linux (Apt-based)..."
    sudo apt-get update -qq
    
    # Install Python and Pip
    sudo apt-get install -y python3 python3-pip -qq
    
    # Install Docker if missing
    if ! command -v docker &> /dev/null; then
        echo "Installing Docker..."
        sudo apt-get install -y docker.io docker-compose -qq
        sudo usermod -aG docker $USER
        echo "LOGOUT REQUIRED: You may need to log out and back in to run docker without sudo."
    fi

    # Install Ansible if missing
    if ! command -v ansible &> /dev/null; then
        echo "Installing Ansible..."
        sudo apt-get install -y ansible -qq
    fi

elif [ "$OS" = "Darwin" ]; then
    echo "Checking dependencies for macOS (Homebrew)..."
    if ! command -v brew &> /dev/null; then
        echo "Error: Homebrew is required for automated setup on macOS."
        echo "Please install it from https://brew.sh/ or install prerequisites manually."
        exit 1
    fi
    brew install ansible docker-compose
else
    echo "Unsupported OS for automated bootstrap. Please install prerequisites manually."
fi

# Install required Python libraries
echo "Installing required Python libraries (redis)..."
python3 -m pip install redis --quiet

# Ensure proper permissions
echo "Setting permissions..."
chmod +x redis-tool
chmod 600 ansible/id_rsa

echo "===================================================="
echo "   Setup Complete! You are ready to go."
echo "===================================================="
