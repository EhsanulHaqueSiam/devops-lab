#!/usr/bin/env bash
# Install tools and set up the lab's starting (usually broken) state.
set -euo pipefail
export DEBIAN_FRONTEND=noninteractive
apt-get update -y
apt-get install -y jq curl
