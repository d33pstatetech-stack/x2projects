#!/bin/bash
set -e
echo "Building Hugo site..."
cd "$(dirname "$0")/../hugo-site"
if command -v hugo &> /dev/null; then
    hugo --minify
    echo "Site built in public/"
else
    echo "Hugo not installed. Install from https://gohugo.io/installation/"
    exit 1
fi
