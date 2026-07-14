#!/bin/zsh
set -e

ROOT="${0:A:h}"
cd "$ROOT"

python3 -m pip install --user -r requirements-build.txt

python3 -m PyInstaller --noconfirm --clean --windowed \
  --name "Offline Agent Setup" \
  --osx-bundle-identifier "com.offlineagent.setup" \
  --icon "assets/offline-agent-icon.png" \
  --add-data "assets:assets" \
  --collect-all llama_cpp \
  --collect-all PySide6 \
  --hidden-import psutil \
  setup_app.py

codesign --force --deep --sign - "dist/Offline Agent Setup.app"

rm -f "dist/Offline-Agent-Setup.dmg"
hdiutil create -volname "Offline Agent Setup" \
  -srcfolder "dist/Offline Agent Setup.app" \
  -ov -format UDZO "dist/Offline-Agent-Setup.dmg"

echo "Created: $ROOT/dist/Offline-Agent-Setup.dmg"
