#!/bin/sh
# Install SmartShroom as user services that start at boot (no sudo needed
# except for enable-linger, which some systems ask a password for).
set -e
cd "$(dirname "$0")"
mkdir -p ~/.config/systemd/user
cp systemd/*.service ~/.config/systemd/user/
loginctl enable-linger "$USER"
systemctl --user daemon-reload
systemctl --user enable --now smartshroom-logger smartshroom-app
systemctl --user --no-pager status smartshroom-logger smartshroom-app | grep -E "●|Active"
