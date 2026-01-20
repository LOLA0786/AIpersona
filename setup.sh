#!/bin/bash
set -e

echo "📦 Installing dependencies..."
python3 -m pip install --upgrade pip -q
pip install -r requirements.txt

echo "📁 Ensuring dirs..."
mkdir -p data/personas data/memory data/markets results reports audit vaults vault_audit

echo "✅ Setup complete!"
