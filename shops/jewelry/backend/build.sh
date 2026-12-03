#!/bin/bash
# Build function.zip for AWS Lambda (Python 3.12, x86_64).
# Run from this directory:
#   cd shops/jewelry/backend
#   bash build.sh

set -e

PACKAGE_DIR="package"
ZIP_FILE="function.zip"

echo "Cleaning..."
rm -rf "$PACKAGE_DIR" "$ZIP_FILE"

echo "Installing dependencies..."
pip install -r requirements.txt -t "$PACKAGE_DIR" \
  --platform manylinux2014_x86_64 \
  --python-version 3.12 \
  --only-binary=:all: \
  --implementation cp \
  --no-user \
  --quiet

echo "Copying source..."
cp -r src/app "$PACKAGE_DIR/app"

echo "Zipping..."
python -c "
import zipfile, os, pathlib
pkg = pathlib.Path('$PACKAGE_DIR')
out = pathlib.Path('$ZIP_FILE')
with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED) as zf:
    for f in pkg.rglob('*'):
        if f.suffix == '.pyc' or '__pycache__' in f.parts:
            continue
        zf.write(f, f.relative_to(pkg))
"

echo "Done: $ZIP_FILE ($(du -sh $ZIP_FILE | cut -f1))"
