#!/usr/bin/env bash
# Build the site and upload it to the UMK hosting (https://human-network-lab.umk.pl).
# The humnet account is SFTP-only and password-only (no SSH keys), and accepts
# connections from Polish IP addresses with the UMK VPN switched off.
# Takes the humnet password from the macOS Keychain (item humnet-umk-sftp,
# see umk_askpass.sh); without that item it asks for the password as before.
# Usage: ./deploy_umk.sh
set -euo pipefail

HOST="humnet@puma.uci.umk.pl"
REMOTE_DIR="WWW"   # path inside the SFTP account (chrooted, / = account root)

cd "$(dirname "$0")"
hugo --gc --minify --cleanDestinationDir

# Upload every top-level entry of public/ except Netlify-only files
batch=$(mktemp)
trap 'rm -f "$batch"' EXIT
find public -mindepth 1 -maxdepth 1 ! -name '_headers' ! -name '_redirects' |
  while read -r f; do
    if [ -d "$f" ]; then echo "put -r \"$f\" \"$REMOTE_DIR/\""; else echo "put \"$f\" \"$REMOTE_DIR/\""; fi
  done > "$batch"
# Password from the Keychain when it is stored there, otherwise typed at the prompt
if /usr/bin/security find-generic-password -s humnet-umk-sftp -a humnet >/dev/null 2>&1; then
  export SSH_ASKPASS="$PWD/umk_askpass.sh" SSH_ASKPASS_REQUIRE=force
  echo "Using the humnet password from the Keychain"
fi
# Commands come from the batch file on stdin
sftp -q -o ControlMaster=no "$HOST" < "$batch" > /dev/null
echo "Uploaded to https://human-network-lab.umk.pl/"
