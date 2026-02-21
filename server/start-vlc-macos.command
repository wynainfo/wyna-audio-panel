#!/bin/bash
#
# Start VLC with HTTP API for Wyna Audio Panel
# macOS double-clickable version
#
# This is a convenience wrapper around start-vlc.sh for macOS.
# Double-click this file in Finder to start VLC with the HTTP API.
#

cd "$(dirname "$0")"
exec ./start-vlc.sh "$@"
