# Based on amazingakai/copr's antigravity-cli package (Azhar Momin).
# Official prebuilt executable: preserve the payload and omit debuginfo.
%global debug_package %{nil}
%global __strip /bin/true
%global _build_id_links none

Name:           antigravity-cli
Version:        1.6.7
Release:        1%{?dist}
Summary:        Command-line interface for Google Antigravity

License:        LicenseRef-Google-Antigravity
URL:            https://antigravity.google

# Include both architectures in the SRPM for multi-arch COPR builds.
Source0:        https://github.com/google-antigravity/antigravity-cli/releases/download/%{version}/agy_cli_linux_x64.tar.gz#/%{name}-%{version}-linux-x64.tar.gz
Source1:        https://github.com/google-antigravity/antigravity-cli/releases/download/%{version}/agy_cli_linux_arm64.tar.gz#/%{name}-%{version}-linux-arm64.tar.gz
Source2:        agy.sh
# Upstream publishes its proprietary terms on the website, not in the tarball.
Source3:        https://antigravity.google/terms/#/%{name}-terms.html
Source4:        README.md

ExclusiveArch:  x86_64 aarch64

Provides:       agy = %{version}-%{release}
Requires:       bash
Suggests:       git

BuildRequires:  bash

%description
Antigravity CLI (agy) is Google's terminal coding agent, with interactive
sessions, headless prompts, slash commands, and background tasks.

This package installs the official standalone Linux executable under
%{_libexecdir}/antigravity-cli, exposed through agy and antigravity-cli.
No separate Node.js runtime is needed.

All packaged files live under /usr, with no installation scriptlets or
shell profile modifications, for Fedora CoreOS and rpm-ostree layering.
The launcher disables automatic self-updates; update through the package
manager instead. Google service terms and authentication requirements apply.

%prep
# Each archive contains one top-level executable named antigravity.
%ifarch x86_64
%setup -q -c -n %{name}-%{version} -T -a 0
%endif
%ifarch aarch64
%setup -q -c -n %{name}-%{version} -T -a 1
%endif
cp -p %{SOURCE3} TERMS.html
cp -p %{SOURCE4} README.md

%build
# Prebuilt standalone executable - nothing to compile.

%install
install -Dpm0755 antigravity %{buildroot}%{_libexecdir}/antigravity-cli/agy
install -Dpm0755 %{SOURCE2} %{buildroot}%{_bindir}/agy
ln -s agy %{buildroot}%{_bindir}/antigravity-cli

%check
# Static checks only: do not start an agent, access credentials, or use the
# network while building. The wrapper's absolute path targets the live system.
bash -n %{buildroot}%{_bindir}/agy
test -x %{buildroot}%{_libexecdir}/antigravity-cli/agy
test "$(readlink %{buildroot}%{_bindir}/antigravity-cli)" = agy

%files
%license TERMS.html
%doc README.md
%{_bindir}/agy
%{_bindir}/antigravity-cli
%dir %{_libexecdir}/antigravity-cli
%{_libexecdir}/antigravity-cli/agy

%changelog

* Fri Jan 01 2027 vitrasti <vitrasti@protonmail.com> - 1.6.7-1
- Update to 1.6.7
- conversations clean can filter hidden or named-agent conversations and skips active ones
- /swarm no longer tells members to switch models on their own when quota runs out

* Wed Dec 30 2026 vitrasti <vitrasti@protonmail.com> - 1.6.6-1
- Update to 1.6.6
- Unauthenticated -p runs fail immediately instead of prompting for OAuth
- Default local subagent nesting depth drops from 10 to 5
- Faster Linux startup when a custom status line is set and the sandbox is off

* Tue Dec 22 2026 vitrasti <vitrasti@protonmail.com> - 1.6.2-1
- Update to 1.6.2
- /rewind for remote-agent sessions and a plugin hook review step
- Up to 16 parallel-safe tool calls; larger Gemini media context
- Ask permission rules now win over a saved allow rule

* Sat Dec 19 2026 vitrasti <vitrasti@protonmail.com> - 1.6.1-1
- Update to 1.6.1
- Agent View, shared local CLI server, and --hub Web UI
- Agent Plugins 1.1.0 hooks; tighter MCP and OAuth checks

* Wed Dec 16 2026 vitrasti <vitrasti@protonmail.com> - 1.5.32-1
- Update to 1.5.32

* Wed Dec 09 2026 vitrasti <vitrasti@protonmail.com> - 1.5.27-1
- Update to 1.5.27
- Multimodal audio, video and PDF prompt support in agy acp
- Local security hardening: shell commands and plugin sidecars can no
  longer invoke sign-in, plan/project selection or user-data deletion
  on the CLI's local server
- Faster /plugin, /resume and /diff; fixed long conversations sticking
  with tool-call-not-found errors

* Sun Dec 06 2026 vitrasti <vitrasti@protonmail.com> - 1.5.25-1
- Update to 1.5.25
- Opt-in Kitty graphics passthrough inside tmux
- Editable setup script step for cloud projects in remote-agent sessions
- Many Remote Control connection and rendering fixes

* Thu Dec 03 2026 vitrasti <vitrasti@protonmail.com> - 1.5.22-1
- Update to 1.5.22
- Add agy usage, atomic multi-edit operations, and mouse-enabled diffs
- Fix long-session memory growth, compaction, sandbox startup, and subagent hangs

* Mon Nov 30 2026 vitrasti <vitrasti@protonmail.com> - 1.5.20-1
- Initial package for personal COPR, based on amazingakai/copr
- Install official x86_64 and aarch64 standalone releases under /usr
- Disable automatic self-updates for Fedora CoreOS and rpm-ostree
- Include upstream terms and use non-intrusive static packaging checks
