# Binary repackage of upstream's prebuilt Linux desktop RPM (Tauri bundle).
# COPR has network access, so the Source URLs are fetched at build time.
# Prebuilt native binaries — do not strip, generate debuginfo, or emit
# build-id links. Upstream already installs under /usr/bin and
# /usr/share, so no relocation is needed.
%global debug_package %{nil}
%global __strip /bin/true
%global _build_id_links none

Name:           bramble
Version:        0.30.0
Release:        1%{?dist}
Summary:        Local-first password manager with device-to-device sync
License:        GPL-3.0-only
URL:            https://bramble.sh

# Upstream release tag is "<version>-desktop"; the RPM Release is always 1.
Source0:        https://github.com/bramble-sh/bramble/releases/download/%{version}-desktop/Bramble-%{version}-1.x86_64.rpm#/%{name}-%{version}-linux-x86_64.rpm
Source1:        https://github.com/bramble-sh/bramble/releases/download/%{version}-desktop/Bramble-%{version}-1.aarch64.rpm#/%{name}-%{version}-linux-aarch64.rpm

# sha256 of the upstream RPMs (from the release's SHA256SUMS).
# Update both on every version bump.
%global upstream_sha256_x86_64 788da9548ec0d32886b32159bbe0bfbe68b2da575725a37e65fabe04cc8c67e1
%global upstream_sha256_aarch64 4480633e49d6251ba133a8d1d29dd16f5802b00791585dc3406f9116e4971f97

ExclusiveArch:  x86_64 aarch64

BuildRequires:  cpio

# libayatana-appindicator3 is dlopen()ed by the tray code, so the
# auto-dependency generator misses it. xdg-open is used by the opener
# plugin. The rest (webkit2gtk4.1, gtk3, libudev, libsecret, ...) are
# auto-detected from the ELF payload.
Requires:       libayatana-appindicator-gtk3
Requires:       xdg-utils

%description
Bramble is a local-first password manager. Vaults are encrypted on the
device and sync peer-to-peer, end-to-end encrypted, between the user's
own devices — no account and no server holding the data.

The desktop app (Tauri) adds quick access via Ctrl+Shift+Space, browser
linking, an SSH agent, and backups that run while the vault is locked.

This package repackages upstream's official prebuilt Linux RPM for
%{version}. On Linux the app only self-updates from an AppImage, so
updates arrive through the package manager.

%prep
%setup -q -c -n %{name}-%{version} -T
%ifarch x86_64
echo "%{upstream_sha256_x86_64}  %{SOURCE0}" | sha256sum -c -
%endif
%ifarch aarch64
echo "%{upstream_sha256_aarch64}  %{SOURCE1}" | sha256sum -c -
%endif
mkdir payload
%ifarch x86_64
(cd payload && rpm2cpio %{SOURCE0} | cpio -idm --quiet)
%endif
%ifarch aarch64
(cd payload && rpm2cpio %{SOURCE1} | cpio -idm --quiet)
%endif

%build
# Prebuilt native app — nothing to compile.

%install
install -Dpm0755 payload/usr/bin/bramble-desktop %{buildroot}%{_bindir}/bramble-desktop
install -Dpm0755 payload/usr/bin/bramble-proxy %{buildroot}%{_bindir}/bramble-proxy
install -Dm0644 payload/usr/share/applications/Bramble.desktop \
    %{buildroot}%{_datadir}/applications/Bramble.desktop
install -Dm0644 payload/usr/share/icons/hicolor/32x32/apps/bramble-desktop.png \
    %{buildroot}%{_datadir}/icons/hicolor/32x32/apps/bramble-desktop.png
install -Dm0644 payload/usr/share/icons/hicolor/128x128/apps/bramble-desktop.png \
    %{buildroot}%{_datadir}/icons/hicolor/128x128/apps/bramble-desktop.png
install -Dm0644 payload/usr/share/icons/hicolor/256x256@2/apps/bramble-desktop.png \
    %{buildroot}%{_datadir}/icons/hicolor/256x256@2/apps/bramble-desktop.png

%check
test -x %{buildroot}%{_bindir}/bramble-desktop
test -x %{buildroot}%{_bindir}/bramble-proxy
# Nothing may land under /opt: that path cannot be unpacked on bootc.
test ! -e %{buildroot}/opt
grep -Fxq "Exec=bramble-desktop" %{buildroot}%{_datadir}/applications/Bramble.desktop
grep -Fxq "Icon=bramble-desktop" %{buildroot}%{_datadir}/applications/Bramble.desktop
test -s %{buildroot}%{_datadir}/icons/hicolor/32x32/apps/bramble-desktop.png
test -s %{buildroot}%{_datadir}/icons/hicolor/128x128/apps/bramble-desktop.png
test -s %{buildroot}%{_datadir}/icons/hicolor/256x256@2/apps/bramble-desktop.png

%files
%{_bindir}/bramble-desktop
%{_bindir}/bramble-proxy
%{_datadir}/applications/Bramble.desktop
%{_datadir}/icons/hicolor/32x32/apps/bramble-desktop.png
%{_datadir}/icons/hicolor/128x128/apps/bramble-desktop.png
%{_datadir}/icons/hicolor/256x256@2/apps/bramble-desktop.png

%changelog
* Wed Dec 30 2026 vitrasti <vitrasti@protonmail.com> - 0.30.0-1
- Update to 0.30.0
- Cloud backup after each save, NordPass CSV import, 200 MB import limit
- Update pinned upstream RPM checksums

* Mon Dec 21 2026 vitrasti <vitrasti@protonmail.com> - 0.29.0-1
- Initial package for personal COPR
- Repackage upstream's prebuilt Linux x86_64 and aarch64 desktop RPMs
- Pin sha256 of both upstream RPMs in %%prep
- Custom fields can be a link, a site's recovery codes or a Login ID, and
  on Linux a fingerprint unlocks Bramble after an auto-lock
