#!/bin/sh
# Translate config from stdin to XML: ./run.sh < examples/web_server.conf
python3 "$(dirname "$0")/src/main.py" "$@"
