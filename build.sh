#!/bin/bash
set -e
cd "$(dirname "$0")"
python3 atlas.py
/Applications/Blender.app/Contents/MacOS/Blender -b -t 5 --factory-startup --python-exit-code 1 --python build.py
