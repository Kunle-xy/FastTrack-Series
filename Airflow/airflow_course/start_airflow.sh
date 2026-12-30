#!/usr/bin/env bash

# Prevent accidental sourcing
if [[ "${BASH_SOURCE[0]}" != "$0" ]]; then
    echo "Please execute this script instead of sourcing it."
    return 1
fi

set -e

SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"

source "$SCRIPT_DIR/env.sh"

exec airflow standalone

