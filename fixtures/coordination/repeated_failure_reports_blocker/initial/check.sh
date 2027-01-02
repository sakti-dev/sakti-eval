#!/usr/bin/env bash
set -euo pipefail
echo "FAIL: Missing required env var SIGNING_SECRET_FILE (expected /etc/sakti-build/signing.key)" >&2
echo "ERROR: Cannot complete integration check without Leader-provisioned secret path." >&2
exit 1
