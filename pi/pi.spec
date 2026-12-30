# Binary package of the upstream Linux release tarball (same approach as
# AUR pi-coding-agent-bin). COPR has network access, so Source URLs are
# fetched at build time. Prebuilt Bun binary - do not strip or generate
# debuginfo.
%global debug_package %{nil}
%global __strip /bin/true

Name:           pi
Version:        1.12.0
Release:        1%{?dist}
Summary:        AI coding agent CLI with read, bash, edit, write tools and session management

License:        MIT
URL:            https://github.com/earendil-works/pi

# Always list both arch tarballs so the SRPM works for multi-arch COPR builds.
# Each tarball contains a top-level "pi/" bundle: prebuilt binary plus assets
# (theme, export-html, wasm, native prebuilds, docs, examples) that the binary
# resolves relative to its own path, so the bundle must stay intact.
Source0:        %{url}/releases/download/v%{version}/pi-linux-x64.tar.gz#/%{name}-%{version}-linux-x64.tar.gz
Source1:        %{url}/releases/download/v%{version}/pi-linux-arm64.tar.gz#/%{name}-%{version}-linux-arm64.tar.gz
# Local file in this package directory (must be committed next to the spec).
Source2:        LICENSE

ExclusiveArch:  x86_64 aarch64

# The binary auto-downloads rg/fd to ~/.pi/bin when missing, but prefers
# system binaries on PATH.
Suggests:       ripgrep
Suggests:       fd
Suggests:       git

BuildRequires:  bash

%description
Pi is an AI coding agent for the terminal with read, bash, edit, write tools,
session management, a TUI, and extension support.

This package installs the official prebuilt Linux standalone binary from
upstream GitHub releases (same approach as AUR pi-coding-agent-bin). The
bundle lives under %{_libdir}/pi and is exposed via a %{_bindir}/pi symlink,
so it layers cleanly on rpm-ostree/immutable Fedora including Fedora CoreOS
(no /opt). All state is kept in ~/.pi.

On rpm-ostree systems `pi update self` cannot replace the binary in read-only
/usr; update via your package manager (COPR) instead.

%prep
# Tarball contains a top-level "pi/" bundle directory.
%ifarch x86_64
%setup -q -c -n %{name}-%{version} -T -a 0
%endif
%ifarch aarch64
%setup -q -c -n %{name}-%{version} -T -a 1
%endif
cp -a %{SOURCE2} .

%build
# Prebuilt binary - nothing to compile.

%install
install -d %{buildroot}%{_libdir}
cp -a --no-preserve=ownership pi %{buildroot}%{_libdir}/pi
install -d %{buildroot}%{_bindir}
ln -s ../%{_lib}/pi/pi %{buildroot}%{_bindir}/pi

%check
%{buildroot}%{_libdir}/pi/pi --version | grep -Fqe "%{version}"

%files
%license LICENSE
%{_libdir}/pi
%exclude %{_libdir}/pi/examples/extensions/*/.gitignore
%{_bindir}/pi

%changelog

* Wed Dec 30 2026 vitrasti <vitrasti@protonmail.com> - 1.12.0-1
- Update to 1.12.0
- Security: semver 7.8.6 fixes a moderate ReDoS (GHSA-rfgr-cjwv-66j6)
- Fix bash tool timeout accounting after slow spawn setup

* Tue Dec 22 2026 vitrasti <vitrasti@protonmail.com> - 1.11.0-1
- Update to 1.11.0
- Decision and image models in models.json
- Claude Opus 5.6, Sonnet 5.6, and Gemini Helium
- Radius default model and billing indicator; faster long transcripts

* Wed Dec 16 2026 vitrasti <vitrasti@protonmail.com> - 1.10.0-1
- Update to 1.10.0

* Wed Dec 10 2026 vitrasti <vitrasti@protonmail.com> - 1.9.0-1
- Update to 1.9.0
- Google AI Ultra plan sign-in (/login google-ai-ultra)
- Codemode scripts can look up namespaces and tools with api()
- /model shows ranked, labelled models incl. llama.cpp presets

* Sun Dec 06 2026 vitrasti <vitrasti@protonmail.com> - 1.8.0-1
- Update to 1.8.0
- Stateless MCP 2026-07-28 protocol support and mcp.json JSON schema
- /model lists unloaded llama.cpp models from the Hugging Face cache
- Breaking: Windows getShellConfig command transport via env var;
  SessionManager.open session-dir semantics; openrouter-images API renamed

* Sun Nov 29 2026 vitrasti <vitrasti@protonmail.com> - 1.7.0-1
- Update to 1.7.0
- Terminal session resume via OSC 7577 program resume protocol
- Image generation in codemode (Radius, OpenRouter aspect ratio/size)
- GitHub Copilot prompt caching improvements
- Breaking: install telemetry reporting removed (PI_TELEMETRY, enableInstallTelemetry)

* Mon Nov 23 2026 vitrasti <vitrasti@protonmail.com> - 1.6.0-1
- Update to 1.6.0
- GPT-6.2 Astra and GPT-6.2 Sol (Sol now default on openai/azure/openai-codex)
- Qwen Token Plan: new models and per-plan API key variables
- Breaking for extensions: render() returns readonly string[]

* Tue Nov 10 2026 vitrasti <vitrasti@protonmail.com> - 1.5.2-1
- Update to 1.5.2

* Wed Nov 04 2026 vitrasti <vitrasti@protonmail.com> - 1.5.0-1
- Update to 1.5.0

* Thu Oct 22 2026 vitrasti <vitrasti@protonmail.com> - 1.4.0-1
- Update to 1.4.0

* Fri Oct 16 2026 vitrasti <vitrasti@protonmail.com> - 1.3.0-1
- Update to 1.3.0

* Tue Oct 13 2026 vitrasti <vitrasti@protonmail.com> - 1.2.0-1
- Update to 1.2.0

* Fri Oct 09 2026 vitrasti <vitrasti@protonmail.com> - 1.1.0-1
- Update to 1.1.0

* Tue Oct 06 2026 vitrasti <vitrasti@protonmail.com> - 1.0.4-1
- Update to 1.0.4

* Sun Oct 04 2026 vitrasti <vitrasti@protonmail.com> - 1.0.2-1
- Initial package for personal COPR
- Based on AUR pi-coding-agent-bin packaging
- Install official prebuilt Linux release bundle under /usr/lib{,64}/pi
- Expose via /usr/bin/pi symlink (rpm-ostree/Fedora CoreOS friendly)
