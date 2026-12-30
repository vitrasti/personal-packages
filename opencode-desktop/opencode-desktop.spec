# Binary repackage of upstream's prebuilt Linux desktop RPM. Upstream
# names its RPM "opencode" and its binary /usr/bin/opencode; rename to
# opencode-desktop so the TUI package and the desktop package can
# coexist. COPR has network access, so the Source URL is fetched at
# build time. Prebuilt native binary — do not strip, generate
# debuginfo, or emit build-id links (the bundled opencode-cli shares a
# build-id with the standalone opencode package).
%global debug_package %{nil}
%global __strip /bin/true
%global _build_id_links none

Name:           opencode-desktop
Version:        2.7.0
Release:        1%{?dist}
Summary:        OpenCode desktop client for the terminal AI coding agent

License:        MIT
URL:            https://opencode.ai

# COPR builds x86_64 chroots; upstream also publishes an aarch64 RPM.
Source0:        https://opencode.ai/files/bin/%{version}/opencode-desktop-linux-x86_64.rpm#/%{name}-%{version}-linux-x86_64.rpm
# Local file in this package directory (must be committed next to the spec).
Source1:        LICENSE

ExclusiveArch:  x86_64

# The app shells out to xdg-open; remaining shared-library deps are
# auto-detected from the payload.
Requires:       xdg-utils

BuildRequires:  bash
BuildRequires:  cpio

%description
OpenCode desktop is a native desktop client for the OpenCode open
source AI coding agent. It bundles its own CLI under
/usr/share/opencode/opencode-cli, so the terminal `opencode` package
is not required.

This package repackages upstream's official prebuilt Linux x86_64 RPM
under the name opencode-desktop. Upstream's /usr/bin/opencode binary
is installed as /usr/bin/opencode-desktop so it coexists with the
terminal `opencode` package, and upstream's /opt/OpenCode
compatibility symlink is omitted so it unpacks cleanly on
bootc/rpm-ostree, where /opt is a symlink.

%prep
%setup -q -c -n %{name}-%{version} -T
# Unpack the upstream RPM payload (entries are ./opt/... and ./usr/...).
mkdir payload
(cd payload && rpm2cpio %{SOURCE0} | cpio -idm --quiet)
cp -a %{SOURCE1} .
cp -a payload/usr/share/doc/opencode/THIRD_PARTY_NOTICES.md .

%build
# Prebuilt native app — nothing to compile.

%install
# Rename desktop binary so it does not conflict with the opencode CLI package.
install -Dpm0755 payload/usr/bin/opencode %{buildroot}%{_bindir}/opencode-desktop

# Bundled CLI, version marker, and AppArmor profile stay at upstream's path
# (relative ../share/opencode/opencode-cli from /usr/bin still resolves).
install -dm0755 %{buildroot}%{_datadir}/opencode
cp -a payload/usr/share/opencode/. %{buildroot}%{_datadir}/opencode/

# Desktop entries: point Exec at the renamed binary.
install -dm0755 %{buildroot}%{_datadir}/applications
cp -a payload/usr/share/applications/. %{buildroot}%{_datadir}/applications/
sed -i "s|^Exec=/usr/bin/opencode\b|Exec=%{_bindir}/opencode-desktop|" \
    %{buildroot}%{_datadir}/applications/ai.opencode.desktop.desktop \
    %{buildroot}%{_datadir}/applications/opencode-desktop.desktop

# Hicolor icons.
install -dm0755 %{buildroot}%{_datadir}/icons
cp -a payload/usr/share/icons/. %{buildroot}%{_datadir}/icons/

%check
test -x %{buildroot}%{_bindir}/opencode-desktop
# Nothing may land under /opt: that path cannot be unpacked on bootc.
test ! -e %{buildroot}/opt
# Must not conflict with the standalone opencode CLI package.
test ! -e %{buildroot}%{_bindir}/opencode
test ! -e %{buildroot}%{_prefix}/lib/.build-id
# The bundled CLI is version-pinned to the app and must run.
grep -Fxq "%{version}" %{buildroot}%{_datadir}/opencode/opencode-cli.version
%{buildroot}%{_datadir}/opencode/opencode-cli --version | grep -Fqe "%{version}"
# Installed desktop entries must point at the renamed binary.
grep -Fq "Exec=%{_bindir}/opencode-desktop %%u" %{buildroot}%{_datadir}/applications/ai.opencode.desktop.desktop
grep -Fq "Exec=%{_bindir}/opencode-desktop %%u" %{buildroot}%{_datadir}/applications/opencode-desktop.desktop

%files
%license LICENSE
%doc THIRD_PARTY_NOTICES.md
%{_bindir}/opencode-desktop
%{_datadir}/opencode/
%{_datadir}/applications/ai.opencode.desktop.desktop
%{_datadir}/applications/opencode-desktop.desktop
%{_datadir}/icons/hicolor/*/apps/opencode.png

%changelog

* Wed Dec 30 2026 vitrasti <vitrasti@protonmail.com> - 2.7.0-1
- Update to 2.7.0
- Cleaner Markdown tables
- Web fetching moves into Code Mode fetch(); the webfetch tool is removed

* Tue Dec 22 2026 vitrasti <vitrasti@protonmail.com> - 2.6.7-1
- Update to 2.6.7
- Export sessions as Markdown or JSON
- Inline HTML previews in Files
- Screen-reader mode under Settings, Appearance

* Mon Dec 21 2026 vitrasti <vitrasti@protonmail.com> - 2.6.6-1
- Update to 2.6.6
- Adapt spec to upstream's native desktop client RPM layout (replaces Electron
  /opt/OpenCode and chrome-sandbox; installs binary as /usr/bin/opencode-desktop
  with bundled CLI under /usr/share/opencode)
- Disable build-id links to avoid collision with the opencode CLI package
- GUI plugins on Web and remote servers, refined sidebar, infinite Media scroll

* Sat Dec 19 2026 vitrasti <vitrasti@protonmail.com> - 2.6.4-1
- Update to 2.6.4
- Automations workbench, two-level subagents, tab tear-out
- Breaking: legacy sidebar and Inbox removed; web links open in the OS browser

* Wed Dec 10 2026 vitrasti <vitrasti@protonmail.com> - 2.5.1-1
- Update to 2.5.1
- Faster desktop tab strip with many open tabs
- Composer model/agent pickers follow changes from other clients

* Wed Dec 09 2026 vitrasti <vitrasti@protonmail.com> - 2.5.0-1
- Update to 2.5.0
- Home search finds sessions by title across the whole server
- Pooled connections for remote MCP servers across directories
- Stricter plugin.use policy for Git/URL plugin sources

* Sun Dec 06 2026 vitrasti <vitrasti@protonmail.com> - 2.4.5-1
- Update to 2.4.5
- New question UI for answering agent questions, on by default
- Run timer automations immediately from the automations list
- Faster OpenCode sign-in and fixed Windows delta updates

* Thu Dec 03 2026 vitrasti <vitrasti@protonmail.com> - 2.4.3-1
- Update to 2.4.3
- Add Automations management, new themes, and OpenMono as the default font
- Require confirmation for project deep links and reject unsafe paths

* Sun Nov 29 2026 vitrasti <vitrasti@protonmail.com> - 2.4.2-1
- Update to 2.4.2
- GPT-6.2 system prompt; Esc takes back your last message when composer is empty
- "Always allow" web fetch approval now scoped to that site only (was: all URLs)
- Automations keep running after a failed run

* Tue Nov 24 2026 vitrasti <vitrasti@protonmail.com> - 2.4.1-1
- Update to 2.4.1

* Mon Nov 23 2026 vitrasti <vitrasti@protonmail.com> - 2.4.0-1
- Update to 2.4.0
- Built-in desktop browser with imported sign-ins, history, and extensions
- Automations: scheduled/on-event prompts, scripts, and shell commands (/automation)
- generate_video tool, new TUI design (opencode-classic theme for the old look)

* Wed Nov 18 2026 vitrasti <vitrasti@protonmail.com> - 2.3.2-1
- Update to 2.3.2
- GPT-6.2 prompt caching, background compaction, plugin updates from Settings
- Add comment on selected code in diff and file viewers

* Mon Nov 16 2026 vitrasti <vitrasti@protonmail.com> - 2.3.0-1
- Update to 2.3.0
- Background subagents, quieter transcripts, jump-to-message in the desktop app

* Tue Nov 10 2026 vitrasti <vitrasti@protonmail.com> - 2.2.7-1
- Update to 2.2.7

* Mon Nov 02 2026 vitrasti <vitrasti@protonmail.com> - 2.2.5-1
- Update to 2.2.5

* Thu Oct 29 2026 vitrasti <vitrasti@protonmail.com> - 2.2.0-2
- Install under /usr/lib/opencode-desktop instead of /opt/OpenCode.
  On bootc/rpm-ostree /opt is a symlink, and RPM unpack fails with
  "mkdir failed - File exists".

* Tue Oct 27 2026 vitrasti <vitrasti@protonmail.com> - 2.2.0-1
- Update to 2.2.0

* Sat Oct 24 2026 vitrasti <vitrasti@protonmail.com> - 2.1.4-1
- Initial package for personal COPR
- Repackage upstream's prebuilt Linux x86_64 desktop RPM
- Setuid chrome-sandbox for restricted-usernames systems (Fedora CoreOS)
- Keep upstream's package-type=rpm marker so in-app self-update stays off
