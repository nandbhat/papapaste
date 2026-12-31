#!/bin/sh
set -eu
cd "$(dirname "$0")"
swift build "$@" --product PapaPaste
bin=$(swift build "$@" --show-bin-path)
app=.build/PapaPaste.app
mkdir -p "$app/Contents/MacOS" "$app/Contents/Resources"
swift Tools/LogoIcon.swift "$app/Contents/Resources/PapaPaste.icns" Assets/PapaPaste-icon.png
cp Assets/PapaPaste-menu.png "$app/Contents/Resources/PapaPaste-menu.png"
python3 Tools/beta.py changelog > "$app/Contents/Resources/Changes.json"
cp LICENSE "$app/Contents/Resources/LICENSE"
cp "$bin/PapaPaste" "$app/Contents/MacOS/PapaPaste"
cat > "$app/Contents/Info.plist" <<'PLIST'
<?xml version="1.0" encoding="UTF-8"?>
<plist version="1.0">
<dict>
    <key>CFBundleExecutable</key><string>PapaPaste</string>
    <key>CFBundleIconFile</key><string>PapaPaste.icns</string>
    <!-- Retain the original bundle ID so upgrades keep preferences. -->
    <key>CFBundleIdentifier</key><string>local.psst.clipboard</string>
    <key>CFBundleName</key><string>PapaPaste</string>
    <key>CFBundlePackageType</key><string>APPL</string>
    <key>LSMinimumSystemVersion</key><string>13.0</string>
    <key>LSUIElement</key><true/>
    <key>NSDesktopFolderUsageDescription</key><string>PapaPaste reads image files to show thumbnails as you browse clipboard history.</string>
    <key>NSDocumentsFolderUsageDescription</key><string>PapaPaste reads image files to show thumbnails as you browse clipboard history.</string>
    <key>NSDownloadsFolderUsageDescription</key><string>PapaPaste reads image files to show thumbnails as you browse clipboard history.</string>
    <key>NSRemovableVolumesUsageDescription</key><string>PapaPaste reads image files to show thumbnails as you browse clipboard history.</string>
    <key>NSNetworkVolumesUsageDescription</key><string>PapaPaste reads image files to show thumbnails as you browse clipboard history.</string>
</dict>
</plist>
PLIST
plutil -insert CFBundleShortVersionString -string "$(cat VERSION)" "$app/Contents/Info.plist"
plutil -insert CFBundleVersion -string "${PAPAPASTE_BUILD_NUMBER:-1}" "$app/Contents/Info.plist"
PAPAPASTE_SIGN_IDENTITY=${PAPAPASTE_SIGN_IDENTITY:-${COCOPASTE_SIGN_IDENTITY:-${PSST_SIGN_IDENTITY:-}}}
if [ -n "$PAPAPASTE_SIGN_IDENTITY" ]; then
    codesign --force --options runtime --timestamp --sign "$PAPAPASTE_SIGN_IDENTITY" "$app"
else
    codesign --force --sign - "$app"
fi
codesign --verify --strict "$app"
