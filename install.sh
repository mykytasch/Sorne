#!/bin/bash
# Installs Sorne on macOS (Apple Silicon or Intel).
# Usage: ./install.sh [--dock] [--login-item]
set -e
cd "$(dirname "$0")"; DIR="$(pwd)"
export PATH=/opt/homebrew/bin:$HOME/.local/bin:$PATH
command -v brew >/dev/null || { echo "Homebrew is required: https://brew.sh"; exit 1; }
command -v uv >/dev/null  || brew install uv
command -v gh >/dev/null  || brew install gh
command -v ant >/dev/null || brew install anthropics/tap/ant
[ -d .venv ] || uv venv --python 3.12 .venv
uv pip install --python .venv/bin/python anthropic
./app/build_app.sh /Applications
mkdir -p "$HOME/.local/bin" "$HOME/Library/LaunchAgents" "$HOME/.config/sorne"
for f in bin/sorne*; do ln -sf "$DIR/$f" "$HOME/.local/bin/$(basename "$f")"; done
[ -f "$HOME/.config/sorne/projects.json" ] || cp projects.example.json "$HOME/.config/sorne/projects.json"
PL="$HOME/Library/LaunchAgents/dev.sorne.panel.plist"
cat > "$PL" <<PLIST
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0"><dict>
<key>Label</key><string>dev.sorne.panel</string>
<key>ProgramArguments</key><array><string>$DIR/.venv/bin/python</string><string>$DIR/panel.py</string></array>
<key>EnvironmentVariables</key><dict><key>PATH</key><string>/opt/homebrew/bin:$HOME/.local/bin:/usr/bin:/bin</string></dict>
<key>WorkingDirectory</key><string>$DIR</string>
<key>RunAtLoad</key><true/><key>KeepAlive</key><true/>
<key>StandardOutPath</key><string>/tmp/sorne-panel.log</string><key>StandardErrorPath</key><string>/tmp/sorne-panel.log</string>
</dict></plist>
PLIST
launchctl bootout "gui/$(id -u)" "$PL" 2>/dev/null || true
launchctl bootstrap "gui/$(id -u)" "$PL"
APP="/Applications/Sorne.app"
for a in "$@"; do case "$a" in
  --dock) defaults read com.apple.dock persistent-apps | grep -q "Sorne" || { defaults write com.apple.dock persistent-apps -array-add "<dict><key>tile-data</key><dict><key>file-data</key><dict><key>_CFURLString</key><string>file://$APP/</string><key>_CFURLStringType</key><integer>15</integer></dict><key>file-label</key><string>Sorne</string></dict><key>tile-type</key><string>file-tile</string></dict>"; killall Dock; } ;;
  --login-item) osascript -e "tell application \"System Events\" to make login item at end with properties {path:\"$APP\", hidden:false}" ;;
esac; done
cat <<'MSG'

Installed. Next steps:
  1. security add-generic-password -U -a "$USER" -s sorne-anthropic-key -w     # paste your Anthropic API key (input hidden)
  2. gh auth login                                                                 # GitHub CLI
  3. sorne-init                                                                # creates the cloud environment, vault and agents (once)
  4. open -a "Sorne"
Optional: sorne-set-github-token (fine-grained PAT), sorne-setup-tailscale (phone access with PIN).
MSG
