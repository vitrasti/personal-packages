#!/usr/bin/bash
# Keep updates under RPM control, including on read-only rpm-ostree /usr.
# Based on the launcher in amazingakai/copr's antigravity-cli package.
export AGY_CLI_DISABLE_AUTO_UPDATE=true
exec /usr/libexec/antigravity-cli/agy "$@"
