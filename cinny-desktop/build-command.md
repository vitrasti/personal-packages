# Build the Cinny desktop RPM locally

Run these commands from the **root of this repository** on an x86_64 machine with Podman. This example builds for Fedora 44; use a matching Fedora container for the system where you will install the RPM.

The container downloads the 24 MB upstream `.deb` and does not install the resulting RPM on your host. Upstream publishes no aarch64 Linux build.

```bash
mkdir -p cinny-desktop/tmp/rpmbuild/{BUILD,RPMS,SPECS,SOURCES,SRPMS}

podman run --rm \
  -v "$PWD/cinny-desktop:/package:ro,z" \
  -v "$PWD/cinny-desktop/tmp:/work:z" \
  -w /work -e TMPDIR=/work \
  registry.fedoraproject.org/fedora-toolbox:44 \
  bash -euo pipefail -c '
    dnf -y install rpm-build binutils tar gzip xz zstd
    cp /package/cinny-desktop.spec /work/rpmbuild/SPECS/
    cp /package/LICENSE /work/rpmbuild/SOURCES/
    curl -fL --retry 3 \
      -o /work/rpmbuild/SOURCES/cinny-desktop-5.0.3-x86_64.deb \
      https://github.com/cinnyapp/cinny-desktop/releases/download/v5.0.3/Cinny_desktop-x86_64.deb
    rpmbuild -bb \
      --define "_topdir /work/rpmbuild" \
      /work/rpmbuild/SPECS/cinny-desktop.spec
  '
```

`rpmbuild` does not fetch URL sources for a local `-bb` build, so the script stages the upstream `.deb` in SOURCES first (COPR fetches it automatically when building the spec). `%prep` verifies the staged artifact against `%global upstream_sha256` and fails if the `.deb` contains a file the spec does not install. `%check` verifies the binary, the desktop entry, the icons, and that nothing landed under `/opt`.

The RPM is written to `cinny-desktop/tmp/rpmbuild/RPMS/x86_64/`. For the current spec, its name is `cinny-desktop-5.0.3-1.fc44.x86_64.rpm`. Inspect it without installing:

```bash
RPM=cinny-desktop/tmp/rpmbuild/RPMS/x86_64/cinny-desktop-5.0.3-1.fc44.x86_64.rpm
rpm -qlp "$RPM"
rpm -qpR "$RPM" | rg -v '^/bin/sh|rpmlib'   # webkit2gtk4.1, gtk3, xdg-utils, ca-certificates
rpm -qp --dump "$RPM" | rg '^/usr/bin/'     # cinny, 0100755
```

The `cinny-desktop/tmp/` directory is ignored by Git and holds all retained build outputs; the container itself is removed when it exits.

## Updating to a new upstream version

Upstream tags are `v<version>`. The Linux artifact is `Cinny_desktop-x86_64.deb` on that release. There is no aarch64 `.deb`.

Bump `Version:` and `%global upstream_sha256` (sha256 of the new `.deb`) in the spec, update the `curl` command and the RPM filename references above, and add a changelog entry. If `%prep` fails the file-list diff, install the new paths and update `expected.files`.

The official binary includes the Tauri updater. It cannot replace `/usr/bin/cinny` on Fedora CoreOS, so leave updates to the package manager.

## Publishing to COPR

**Run only after the user has confirmed.** Build the SRPM in the same container and submit it to the `vitrasti/personal-packages` project (the fedora-43/44/45/rawhide x86_64 chroots are already enabled):

```bash
podman run --rm \
  -v "$PWD/cinny-desktop:/package:ro,z" \
  -v "$PWD/cinny-desktop/tmp:/work:z" \
  -w /work -e TMPDIR=/work \
  registry.fedoraproject.org/fedora-toolbox:44 \
  bash -euo pipefail -c '
    dnf -y install rpm-build binutils tar gzip xz zstd curl
    cp /package/cinny-desktop.spec /work/rpmbuild/SPECS/
    cp /package/LICENSE /work/rpmbuild/SOURCES/
    curl -fL --retry 3 \
      -o /work/rpmbuild/SOURCES/cinny-desktop-5.0.3-x86_64.deb \
      https://github.com/cinnyapp/cinny-desktop/releases/download/v5.0.3/Cinny_desktop-x86_64.deb
    rpmbuild -bs --define "_topdir /work/rpmbuild" /work/rpmbuild/SPECS/cinny-desktop.spec
  '
copr build vitrasti/personal-packages cinny-desktop/tmp/rpmbuild/SRPMS/cinny-desktop-5.0.3-1.fc44.src.rpm
```

The SRPM embeds the upstream `.deb` as a local source. COPR rebuilds the spec in each enabled x86_64 chroot with its own `%dist`.

## Installing on Fedora CoreOS

```bash
rpm-ostree install cinny-desktop
systemctl reboot
```

The desktop entry is Cinny. The command is `cinny`.
