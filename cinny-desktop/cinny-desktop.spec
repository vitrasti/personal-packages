# Binary repackage of upstream's prebuilt Linux x86_64 .deb (Tauri).
# Upstream publishes no aarch64 Linux build and no RPM.
# COPR has network access, so the Source URL is fetched at build time.
# Prebuilt native binary — do not strip, generate debuginfo, or emit
# build-id links. The payload already lives under /usr, so no relocation
# is needed. No scriptlets: icon and desktop caches are file triggers,
# and /usr stays owned by rpm-ostree.
%global debug_package %{nil}
%global __strip /bin/true
%global _build_id_links none

Name:           cinny-desktop
Version:        5.0.3
Release:        1%{?dist}
Summary:        Matrix client with a simple desktop interface

# Upstream package.json. The desktop repo and the bundled Cinny frontend
# are both AGPL-3.0-only. Tauri and its crates are compiled into the binary.
License:        AGPL-3.0-only
URL:            https://github.com/cinnyapp/cinny-desktop

Source0:        %{url}/releases/download/v%{version}/Cinny_desktop-x86_64.deb#/%{name}-%{version}-x86_64.deb
Source1:        LICENSE

# sha256 of the upstream .deb. Update this on every version bump.
%global upstream_sha256 2743f62582c17128ea2ad02f161f1ca722e4e021bdc932f132fc0cb16b080054

ExclusiveArch:  x86_64

BuildRequires:  binutils
BuildRequires:  tar
BuildRequires:  gzip
BuildRequires:  xz
BuildRequires:  zstd

# The .deb Depends on libwebkit2gtk-4.1-0 and libgtk-3-0. Those sonames
# are also auto-detected from the ELF. xdg-open is used by the opener
# plugin and is not a NEEDED entry. Matrix HTTPS uses the system CA bundle.
Requires:       webkit2gtk4.1
Requires:       gtk3
Requires:       xdg-utils
Requires:       ca-certificates

%description
Cinny is a Matrix client focused on a simple, elegant, and secure
interface. This package is the official Tauri desktop build.

It repackages upstream's prebuilt Linux x86_64 .deb for %{version}.
Upstream publishes no aarch64 Linux build. The official binary includes
the Tauri updater; it cannot replace files under /usr on Fedora CoreOS
or other rpm-ostree systems, so updates come through the package manager.

All packaged files live under /usr, with no installation scriptlets,
for Fedora CoreOS and rpm-ostree layering. The same package installs
on regular Fedora. The desktop entry launches the cinny command.

%prep
%setup -q -c -n %{name}-%{version} -T
echo "%{upstream_sha256}  %{SOURCE0}" | sha256sum -c -
mkdir payload
ar x %{SOURCE0}
# data.tar may be .gz, .xz, or .zst depending on the release.
for f in data.tar.*; do
  case "$f" in
    *.zst) tar --use-compress-program=unzstd -xf "$f" -C payload ;;
    *)     tar -xf "$f" -C payload ;;
  esac
done
cp -p %{SOURCE1} LICENSE
# Fail the bump if upstream adds a file this spec does not install.
find payload -type f | LC_ALL=C sort > payload.files
cat > expected.files <<'EOF'
payload/usr/bin/cinny
payload/usr/share/applications/Cinny.desktop
payload/usr/share/icons/hicolor/128x128/apps/cinny.png
payload/usr/share/icons/hicolor/256x256@2/apps/cinny.png
payload/usr/share/icons/hicolor/32x32/apps/cinny.png
EOF
diff -u expected.files payload.files

%build
# Prebuilt native app — nothing to compile.

%install
install -Dpm0755 payload/usr/bin/cinny %{buildroot}%{_bindir}/cinny
install -Dm0644 payload/usr/share/applications/Cinny.desktop \
    %{buildroot}%{_datadir}/applications/Cinny.desktop
install -Dm0644 payload/usr/share/icons/hicolor/32x32/apps/cinny.png \
    %{buildroot}%{_datadir}/icons/hicolor/32x32/apps/cinny.png
install -Dm0644 payload/usr/share/icons/hicolor/128x128/apps/cinny.png \
    %{buildroot}%{_datadir}/icons/hicolor/128x128/apps/cinny.png
install -Dm0644 payload/usr/share/icons/hicolor/256x256@2/apps/cinny.png \
    %{buildroot}%{_datadir}/icons/hicolor/256x256@2/apps/cinny.png

%check
test -x %{buildroot}%{_bindir}/cinny
# Nothing may land under /opt: that path cannot be unpacked on bootc.
test ! -e %{buildroot}/opt
grep -Fxq "Exec=cinny" %{buildroot}%{_datadir}/applications/Cinny.desktop
grep -Fxq "Icon=cinny" %{buildroot}%{_datadir}/applications/Cinny.desktop
test -s %{buildroot}%{_datadir}/icons/hicolor/32x32/apps/cinny.png
test -s %{buildroot}%{_datadir}/icons/hicolor/128x128/apps/cinny.png
test -s %{buildroot}%{_datadir}/icons/hicolor/256x256@2/apps/cinny.png

%files
%license LICENSE
%{_bindir}/cinny
%{_datadir}/applications/Cinny.desktop
%{_datadir}/icons/hicolor/32x32/apps/cinny.png
%{_datadir}/icons/hicolor/128x128/apps/cinny.png
%{_datadir}/icons/hicolor/256x256@2/apps/cinny.png

%changelog
* Fri Jan 01 2027 vitrasti <vitrasti@protonmail.com> - 5.0.3-1
- Initial package for personal COPR
- Repackage upstream's prebuilt Linux x86_64 .deb
- Pin sha256 of the upstream .deb in %%prep
- Media upload content type, call encryption, and stable RTC transports
- Security fix: neurone / matrix-sdk-crypto-wasm 19.3.1
