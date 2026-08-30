#!/usr/bin/env bash
set -e
BASE="${1:-/}"
echo "Building StoryLoom site with basepath=$BASE"
python3 -m storyloom.cli build --basepath "$BASE"
