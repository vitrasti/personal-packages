# Build the Bramble RPM locally

Run these commands from the **root of this repository** on an x86_64 machine with Podman. This example builds for Fedora 44; use a matching Fedora container for the system where you will install the RPM.

The container downloads both upstream RPMs (~37 MB total; only the x86_64 one is unpacked) and does not install the resulting RPM on your host.

```bash
mkdir -p bramble/tmp/rpmbuild/{BUILD,RPMS,SPECS,SOURCES,SRPMS}

podman run --rm \
  -v "$PWD/bramble:/package:ro,z" \
  -v "$PWD/bramble/tmp:/work:z" \
  -w /work -e TMPDIR=/work \
  registry.fedoraproject.org/fedora-toolbox:44 \
  bash -euo pipefail -c '
    dnf -y install rpm-build cpio
    cp /package/bramble.spec /work/rpmbuild/SPECS/
    curl -fL --retry 3 \
      -o /work/rpmbuild/SOURCES/bramble-0.29.0-linux-x86_64.rpm \
      https://github.com/bramble-sh/bramble/releases/download/0.29.0-desktop/Bramble-0.29.0-1.x86_64.rpm
    curl -fL --retry 3 \
      -o /work/rpmbuild/SOURCES/bramble-0.29.0-linux-aarch64.rpm \
      https://github.com/bramble-sh/bramble/releases/download/0.29.0-desktop/Bramble-0.29.0-1.aarch64.rpm
    rpmbuild -bb \
      --define "_topdir /work/rpmbuild" \
      /work/rpmbuild/SPECS/bramble.spec
  '
```

`%prep` verifies the pinned sha256 of the upstream RPM before unpacking it, so a mismatched download fails the build. `%check` verifies both binaries, the desktop entry, the icons, and that nothing landed under `/opt`.

The RPM is written to `bramble/tmp/rpmbuild/RPMS/x86_64/`. For the current spec, its name is `bramble-0.29.0-1.fc44.x86_64.rpm`. Inspect it without installing:

```bash
RPM=bramble/tmp/rpmbuild/RPMS/x86_64/bramble-0.29.0-1.fc44.x86_64.rpm
rpm -qlp "$RPM"
rpm -qpR "$RPM" | rg -v '^/bin/sh|rpmlib'   # soname deps + libayatana-appindicator-gtk3 + xdg-utils
rpm -qp --dump "$RPM" | rg '^/usr/bin/'     # bramble-desktop and bramble-proxy, 0100755
```

When changing `Version:` in `bramble.spec`, update the upstream RPM URLs and output filenames in the command, and update both `upstream_sha256_*` values from the release's `SHA256SUMS`. The `bramble/tmp/` directory is ignored by Git and holds all retained build outputs; the container itself is removed when it exits.
