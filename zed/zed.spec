%global toolchain clang
%global crate zed
%global appid dev.zed.Zed
# Avoid conflict with ZFS Event Daemon (/usr/sbin/zed); Arch uses the same name.
%global binname zeditor

%global rustflags_debuginfo 0

Name:           zed
Version:        1.34.0
Release:        1%{?dist}
Summary:        High-performance, multiplayer code editor

License:        Apache-2.0 AND GPL-3.0-or-later AND MIT AND BSD-2-Clause AND BSD-3-Clause AND ISC AND MPL-2.0 AND Zlib AND CC0-1.0 AND Unicode-3.0
URL:            https://zed.dev/
Source0:        https://github.com/zed-industries/zed/archive/refs/tags/v%{version}.tar.gz

BuildRequires:  cargo
BuildRequires:  rust
BuildRequires:  gcc
BuildRequires:  gcc-c++
BuildRequires:  clang
BuildRequires:  cmake
BuildRequires:  mold
BuildRequires:  gettext-envsubst
BuildRequires:  alsa-lib-devel
BuildRequires:  fontconfig-devel
BuildRequires:  wayland-devel
BuildRequires:  libxkbcommon-x11-devel
BuildRequires:  openssl-devel
BuildRequires:  libzstd-devel
BuildRequires:  libcurl-devel
BuildRequires:  vulkan-loader
BuildRequires:  perl-FindBin
BuildRequires:  perl-IPC-Cmd
BuildRequires:  perl-File-Compare
BuildRequires:  perl-File-Copy
BuildRequires:  perl-lib
%ifarch x86_64
BuildRequires:  libedit(x86-64)
%endif

Requires:       hicolor-icon-theme

%description
Zed is a high-performance, multiplayer code editor from the creators of Atom
and Tree-sitter. It is designed for speed and collaboration.

%prep
%autosetup -n %{crate}-%{version} -p1

# Do NOT use %%cargo_prep – it forces offline mode and Zed needs git deps.
# COPR has network enabled, so we let cargo fetch normally.
mkdir -p .cargo

# Generate .desktop and AppStream metadata
export DO_STARTUP_NOTIFY="true"
export APP_ID="%{appid}"
export APP_ICON="%{appid}"
export APP_NAME="Zed"
export APP_CLI="%{binname}"
export APP="%{_libexecdir}/zed-editor"
export APP_ARGS="%U"
export ZED_UPDATE_EXPLANATION="Update the zed package."
export ZED_RELEASE_CHANNEL=stable
export BRANDING_LIGHT="#e9aa6a"
export BRANDING_DARK="#1a5fb4"

envsubst < crates/zed/resources/zed.desktop.in > %{appid}.desktop
sed -i 's|@release_info@||g' crates/zed/resources/flatpak/zed.metainfo.xml.in
envsubst < crates/zed/resources/flatpak/zed.metainfo.xml.in > %{appid}.metainfo.xml

%build
echo "stable" > crates/zed/RELEASE_CHANNEL
export ZED_UPDATE_EXPLANATION="Update the zed package."

# Compiled into the binary via option_env!("RELEASE_VERSION"); without it
# `zed --version` and the About dialog report a blank version.
export RELEASE_VERSION=%{version}

# Online build (network is available on COPR)
export CARGO_HOME=%{_builddir}/.cargo
cargo build -j%{?_smp_ncpus_max}%{!?_smp_ncpus_max:4} \
    --release \
    --package zed \
    --package cli

%install
# Binaries land in target/release/ with a normal --release build
install -Dm755 target/release/zed %{buildroot}%{_libexecdir}/zed-editor
install -Dm755 target/release/cli %{buildroot}%{_bindir}/%{binname}

install -Dm644 %{appid}.desktop %{buildroot}%{_datadir}/applications/%{appid}.desktop
install -Dm644 crates/zed/resources/app-icon.png \
    %{buildroot}%{_datadir}/icons/hicolor/512x512/apps/%{appid}.png
install -Dm644 %{appid}.metainfo.xml %{buildroot}%{_metainfodir}/%{appid}.metainfo.xml

%files
%doc README.md CODE_OF_CONDUCT.md
%license LICENSE-APACHE LICENSE-GPL
%{_bindir}/%{binname}
%{_libexecdir}/zed-editor
%{_datadir}/applications/%{appid}.desktop
%{_datadir}/icons/hicolor/512x512/apps/%{appid}.png
%{_metainfodir}/%{appid}.metainfo.xml

%changelog
* Wed Dec 30 2026 vitrasti <vitrasti@protonmail.com> - 1.34.0-1
- Update to 1.34.0
- Remove the Inline Assistant; use "agent: add selection to thread"
- Wayland: Agent Panel can request attention
- Fix a Linux crash loading extensions on older x86 CPUs

* Sat Dec 19 2026 vitrasti <vitrasti@protonmail.com> - 1.33.0-1
- Update to 1.33.0
- Wayland IME segment highlight; SSH remotes that report exit status 0 on failure
- Performance and memory-leak fixes in the editor, terminal, and Git panel

* Wed Dec 10 2026 vitrasti <vitrasti@protonmail.com> - 1.32.0-1
- Update to 1.32.0
- Compare new themes against the current one in the theme picker
- Switch between staged and unstaged changes in single-file Git diff
- Performance: more responsive editing/rendering, lower memory use

* Thu Dec 03 2026 vitrasti <vitrasti@protonmail.com> - 1.31.0-1
- Update to 1.31.0
- Per-thread agent settings, remote global skills, faster scanning and rendering
- Fix rare file truncation and private env values remaining visible over SSH

* Sun Nov 29 2026 vitrasti <vitrasti@protonmail.com> - 1.30.2-1
- Update to 1.30.2
- Reduced GPU usage, faster scanning of large projects
- GPT-6.1 Terra support, model picker for AI commit messages
- Setting to hide the title bar; keyboard nav for agent thread switcher

* Mon Nov 23 2026 vitrasti <vitrasti@protonmail.com> - 1.29.3-1
- Update to 1.29.3
- Fix prompt caching for reusable OpenAI system instructions on GPT-6.2+
- Fix Text Finder showing results of a previous query on no-match searches

* Wed Nov 18 2026 vitrasti <vitrasti@protonmail.com> - 1.29.2-1
- Update to 1.29.2
- Git Panel branch mode, bookmark picker, configurable Git date formats
- Claude Fable 5.2 / Mythos 5.2 for Anthropic BYOK; official Linux Snap

* Thu Nov 12 2026 vitrasti <vitrasti@protonmail.com> - 1.28.1-1
- Update to 1.28.1
- Optional automatic Git fetching, resizable Refs column in the Git Graph
- ACP agent compatibility improvements; drag Git Panel files into terminal/editor

* Fri Nov 06 2026 vitrasti <vitrasti@protonmail.com> - 1.27.0-1
- Update to 1.27.0

* Wed Oct 28 2026 vitrasti <vitrasti@protonmail.com> - 1.26.2-1
- Update to 1.26.2

* Fri Oct 23 2026 vitrasti <vitrasti@protonmail.com> - 1.25.3-1
- Update to 1.25.3

* Thu Oct 22 2026 vitrasti <vitrasti@protonmail.com> - 1.25.2-1
- Update to 1.25.2

* Fri Oct 16 2026 vitrasti <vitrasti@protonmail.com> - 1.24.2-1
- Update to 1.24.2

* Tue Oct 13 2026 vitrasti <vitrasti@protonmail.com> - 1.23.3-1
- Update to 1.23.3

* Wed Oct 07 2026 vitrasti <vitrasti@protonmail.com> - 1.23.2-1
- Update to 1.23.2

* Sun Oct 04 2026 vitrasti <vitrasti@protonmail.com> - 1.22.0-1
- Update to 1.22.0

* Wed Sep 30 2026 vitrasti <vitrasti@protonmail.com> - 1.21.0-1
- Update to 1.21.0

* Sat Aug 08 2026 vitrasti <vitrasti@protonmail.com> - 1.14.2-1
- Update to 1.14.2
- Install CLI as zeditor to avoid conflict with ZFS Event Daemon (zed)

* Mon Aug 03 2026 vitrasti <vitrasti@protonmail.com> - 1.13.2-1
- Initial package for personal COPR
