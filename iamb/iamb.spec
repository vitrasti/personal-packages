# iamb is not in the Fedora repositories (no `dnf repoquery iamb` hits
# on Fedora 45).
#
# Fedora CoreOS / rpm-ostree notes:
# - No scriptlets of any kind; safe for ostree layering.
# - All payload installs under /usr (part of the ostree image).
#
# Default features are kept: `bundled` (bundled SQLite, compiled by
# libsqlite3-sys via cc) and `desktop` (desktop notifications and
# clipboard support). TLS uses rustls with aws-lc-rs, so no OpenSSL or
# system SQLite is needed. aws-lc-sys builds AWS-LC through the cmake
# crate.
#
# The build.rs vergen-gitcl setup only emits build instructions and
# works outside a git worktree (fixed in v0.13.1).

%global debug_package %{nil}
%undefine _package_note_file

Name:           iamb
Version:        0.13.1
Release:        1%{?dist}
Summary:        A Matrix chat client that uses Vim keybindings

License:        Apache-2.0
URL:            https://github.com/ulyssa/iamb
Source0:        %{url}/archive/refs/tags/v%{version}/%{name}-%{version}.tar.gz

# rust-version in Cargo.toml is 1.96.
BuildRequires:  cargo >= 1.96
BuildRequires:  rust >= 1.96
# C compiler for the bundled SQLite and AWS-LC sources, and linking.
BuildRequires:  gcc
# aws-lc-sys builds AWS-LC via the cmake crate.
BuildRequires:  cmake
# Clipboard support (arboard via modalkit) on Linux.
BuildRequires:  pkgconfig(wayland-client)

%description
iamb is a Matrix chat client for the terminal that uses Vim keybindings.
It includes support for threads, spaces, end-to-end encryption, read
receipts, image previews, desktop notifications, Markdown and HTML
messages, and multiple profiles.

%prep
%autosetup

%build
# --locked for reproducible builds; the Cargo.lock is committed at the tag.
# AWS_LC_SYS_NO_JITTER_ENTROPY=1 avoids the aws-lc-sys/cc -O2 issue with
# jitterentropy-base.c; on Linux AWS-LC seeds its CSPRNG from getrandom(2).
export AWS_LC_SYS_NO_JITTER_ENTROPY=1
export RUSTFLAGS='-C strip=symbols'
cargo build --release --locked

%install
install -Dpm 0755 target/release/%{name} %{buildroot}%{_bindir}/%{name}

# Generate shell completions using the built binary.
install -d "%{buildroot}%{_datadir}/bash-completion/completions"
target/release/%{name} --completions bash \
    > "%{buildroot}%{_datadir}/bash-completion/completions/%{name}"

install -d "%{buildroot}%{_datadir}/fish/vendor_completions.d"
target/release/%{name} --completions fish \
    > "%{buildroot}%{_datadir}/fish/vendor_completions.d/%{name}.fish"

install -d "%{buildroot}%{_datadir}/zsh/site-functions"
target/release/%{name} --completions zsh \
    > "%{buildroot}%{_datadir}/zsh/site-functions/_%{name}"

# Manual pages (mdoc format, as shipped upstream).
install -Dpm 0644 docs/%{name}.1 %{buildroot}%{_mandir}/man1/%{name}.1
install -Dpm 0644 docs/%{name}.5 %{buildroot}%{_mandir}/man5/%{name}.5

# Desktop entry, icon, and AppStream metainfo.
install -Dpm 0644 %{name}.desktop \
    %{buildroot}%{_datadir}/applications/%{name}.desktop
install -Dpm 0644 docs/%{name}.svg \
    %{buildroot}%{_datadir}/icons/hicolor/scalable/apps/%{name}.svg
install -Dpm 0644 docs/%{name}.metainfo.xml \
    %{buildroot}%{_datadir}/metainfo/%{name}.metainfo.xml

# Bundled themes and example configurations.
install -Dm 0644 themes/*.toml -t \
    %{buildroot}%{_datadir}/%{name}/themes/
install -Dpm 0644 config.example.toml \
    %{buildroot}%{_datadir}/%{name}/config.example.toml
install -Dpm 0644 config.full.toml \
    %{buildroot}%{_datadir}/%{name}/config.full.toml

%check
target/release/%{name} --version | grep -q "%{version}"

%files
%license LICENSE
%doc README.md
%{_bindir}/%{name}
%{_datadir}/bash-completion/completions/%{name}
%{_datadir}/fish/vendor_completions.d/%{name}.fish
%{_datadir}/zsh/site-functions/_%{name}
%{_mandir}/man1/%{name}.1*
%{_mandir}/man5/%{name}.5*
%{_datadir}/applications/%{name}.desktop
%{_datadir}/icons/hicolor/scalable/apps/%{name}.svg
%{_datadir}/metainfo/%{name}.metainfo.xml
%{_datadir}/%{name}/config.example.toml
%{_datadir}/%{name}/config.full.toml
%{_datadir}/%{name}/themes/*.toml

%changelog
* Mon Dec 21 2026 vitrasti <vitrasti@protonmail.com> - 0.13.1-1
- Initial package for personal COPR
