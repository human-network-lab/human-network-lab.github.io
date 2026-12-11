#!/usr/bin/env bash
# Prints the humnet password from the macOS Keychain, for deploy_umk.sh.
# The password is stored once with:
#   security add-generic-password -s humnet-umk-sftp -a humnet -w
exec /usr/bin/security find-generic-password -s humnet-umk-sftp -a humnet -w
