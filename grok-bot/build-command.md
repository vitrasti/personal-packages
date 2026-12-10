# Build the Grok Bot RPM locally

Run these commands from the **root of this repository** on an x86_64 machine with Podman. This example builds for Fedora 44; use a matching Fedora container for the system where you will install the RPM.

The container downloads the 98 MB upstream RPM and unpacks the ~370 MB payload. It does not install the resulting RPM on your host.

```bash
mkdir -p grok-bot/tmp/rpmbuild/{BUILD,RPMS,SPECS,SOURCES,SRPMS}

podman run --rm \
  -v "$PWD/grok-bot:/package:ro,z" \
  -v "$PWD/grok-bot/tmp:/work:z" \
  -w /work -e TMPDIR=/work \
  registry.fedoraproject.org/fedora-toolbox:44 \
  bash -euo pipefail -c '
    dnf -y install rpm-build cpio curl sed
    cp /package/grok-bot.spec /work/rpmbuild/SPECS/
    curl -fL --retry 3 \
      -o /work/rpmbuild/SOURCES/grok-bot-1.10.1-1.x86_64.rpm \
      https://downloads.cursor.com/grokbot/stable/0076fb5d2e11c009908f1dc4476e7be70d373fa9/linux/x64/grok-bot-1.10.1-1.x86_64.rpm
    rpmbuild -bb \
      --define "_topdir /work/rpmbuild" \
      /work/rpmbuild/SPECS/grok-bot.spec
  '
```

`rpmbuild` does not fetch URL sources for a local `-bb` build, so the script stages the upstream RPM in SOURCES first (COPR fetches it automatically when building the spec). `%prep` verifies the staged artifact against `%global upstream_sha256`. The build needs only `rpm-build`, `cpio`, and `curl`, and `%check` is the meaningful gate: it verifies the relocated executable, the byte-identical `app.asar`, the `4755` sandbox mode, the wrapper, the desktop entry, the rewritten AppArmor profile path, the COPR update marker, and the absence of any stale `/opt/Grok Bot` reference in the payload. A successful build proves the RPM was assembled correctly; installing it is still a separate step.

The RPM is written to `grok-bot/tmp/rpmbuild/RPMS/x86_64/grok-bot-1.10.1-1.fc44.x86_64.rpm`. Inspect it without installing:

```bash
RPM=grok-bot/tmp/rpmbuild/RPMS/x86_64/grok-bot-1.10.1-1.fc44.x86_64.rpm
rpm -qlp "$RPM" | rg '^/usr/lib/grok-bot/(grok-bot|chrome-sandbox)$|^/(usr/bin|etc/yum\.repos\.d|usr/share/applications|usr/share/icons)/'
rpm -qlp "$RPM" | rg -q '^/opt/' && echo 'unexpected /opt payload' && exit 1
rpm -qlp --dump "$RPM" | awk '$1 ~ /chrome-sandbox$/ {print $5, $6, $7}'   # expect 0104755 root root
rpm -qpR "$RPM" | rg -v '^/bin/sh|rpmlib'                                  # xdg-utils + sonames
```

The `grok-bot/tmp/` directory is ignored by Git and holds all retained build outputs; the container itself is removed when it exits.

## Updating to a new upstream version

The linux-x64 update feed returns the current release version and the commit the artifacts are pinned to:

```bash
curl -fsSL 'https://api2.cursor.sh/updates/api/update/linux-x64/sand/0.0.0/00000000-0000-0000-0000-000000000000/stable'
```

The `url` field is the AppImage at `downloads.cursor.com/grokbot/stable/<commit>/linux/x64/`; the RPM lives in the same directory as `grok-bot-<version>-1.x86_64.rpm`. Bump `Version:`, `%global upstream_commit`, and `%global upstream_sha256` (sha256 of the new upstream RPM) in the spec, update the two `curl` commands in the build and SRPM blocks above, and add a changelog entry. Note the feed's `sha256hash` field covers the AppImage, not the RPM.

## Publishing to COPR

**Run only after the user has confirmed.** Build the SRPM in the same container and submit it to the `vitrasti/personal-packages` project (the fedora-43/44/45/rawhide x86_64 chroots are already enabled):

```bash
podman run --rm \
  -v "$PWD/grok-bot:/package:ro,z" \
  -v "$PWD/grok-bot/tmp:/work:z" \
  -w /work -e TMPDIR=/work \
  registry.fedoraproject.org/fedora-toolbox:44 \
  bash -euo pipefail -c '
    dnf -y install rpm-build cpio curl
    cp /package/grok-bot.spec /work/rpmbuild/SPECS/
    curl -fL --retry 3 \
      -o /work/rpmbuild/SOURCES/grok-bot-1.10.1-1.x86_64.rpm \
      https://downloads.cursor.com/grokbot/stable/0076fb5d2e11c009908f1dc4476e7be70d373fa9/linux/x64/grok-bot-1.10.1-1.x86_64.rpm
    rpmbuild -bs --define "_topdir /work/rpmbuild" /work/rpmbuild/SPECS/grok-bot.spec
  '
copr build vitrasti/personal-packages grok-bot/tmp/rpmbuild/SRPMS/grok-bot-1.10.1-1.fc44.src.rpm
```

The SRPM embeds the ~98 MB upstream RPM as a local source (that is why the build container fetches it again). COPR rebuilds the spec in each of the project's chroots with its own `%dist`, so one SRPM serves all four targets.

## Installing on Fedora CoreOS

```bash
rpm-ostree install grok-bot
systemctl reboot
```

After the reboot, launch Grok Bot from the application menu. That launch is the real proof of the relocated SUID sandbox: the app must start without `--no-sandbox` and without a Chromium sandbox crash.
