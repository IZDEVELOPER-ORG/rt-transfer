#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
python -m rt_transfer.download --config configs/download.yaml
