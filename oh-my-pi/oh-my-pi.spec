# Package the official standalone Bun executable without modifying its payload.
%global debug_package %{nil}
%global __strip /bin/true

Name:           oh-my-pi
Version:        19.9.1
Release:        1%{?dist}
Summary:        Terminal coding agent with code intelligence and native tools

# First-party MIT plus bundled code/data licenses listed in upstream notices.
License:        MIT AND Apache-2.0 AND ISC AND BSD-2-Clause AND BSD-3-Clause AND 0BSD AND BSL-1.0 AND CC0-1.0 AND CC-BY-4.0 AND CDDL-1.0 AND Unicode-3.0 AND WTFPL AND Zlib
URL:            https://github.com/can1357/oh-my-pi

# Include both architectures in the SRPM for multi-arch COPR builds.
Source0:        %{url}/releases/download/v%{version}/omp-linux-x64#/%{name}-%{version}-linux-x64
Source1:        %{url}/releases/download/v%{version}/omp-linux-arm64#/%{name}-%{version}-linux-arm64
Source2:        LICENSE
Source3:        %{url}/raw/v%{version}/packages/coding-agent/THIRD-PARTY-NOTICES.txt#/%{name}-%{version}-CLI-THIRD-PARTY-NOTICES.txt
Source4:        %{url}/raw/v%{version}/README.md#/%{name}-%{version}-README.md
Source5:        %{url}/raw/v%{version}/packages/natives/THIRD-PARTY-NOTICES.txt#/%{name}-%{version}-NATIVES-THIRD-PARTY-NOTICES.txt

ExclusiveArch:  x86_64 aarch64

# Embedded native addons are extracted and loaded by Bun at runtime, so RPM
# cannot discover their ELF requirements by scanning the installed executable.
Requires:       libutil.so.1()(64bit)
Suggests:       git

BuildRequires:  bash

%description
Oh My Pi is a terminal coding agent based on Pi, with language server
integration, session management, extensions, and built-in native tools.

This package installs the upstream standalone executable as omp. Runtime
assets are embedded; no separate Bun or Node.js installation is needed for
the core CLI. Optional feature runtimes are managed by upstream setup commands.

On Fedora CoreOS and other rpm-ostree systems, update this package through
the package manager instead of using omp update to replace files in /usr.

%prep
%setup -q -c -n %{name}-%{version} -T
cp -p %{SOURCE2} LICENSE
# Upstream keeps CLI and native addon notices in separate source files.
cat %{SOURCE3} %{SOURCE5} > THIRD-PARTY-NOTICES.txt
cp -p %{SOURCE4} README.md

%build
# Standalone executable - nothing to compile.

%install
%ifarch x86_64
install -Dpm0755 %{SOURCE0} %{buildroot}%{_bindir}/omp
%endif
%ifarch aarch64
install -Dpm0755 %{SOURCE1} %{buildroot}%{_bindir}/omp
%endif

# Generate completions from the packaged CLI metadata.
install -dm0755 %{buildroot}%{_datadir}/bash-completion/completions
install -dm0755 %{buildroot}%{_datadir}/zsh/site-functions
install -dm0755 %{buildroot}%{_datadir}/fish/vendor_completions.d
%{buildroot}%{_bindir}/omp completions bash > %{buildroot}%{_datadir}/bash-completion/completions/omp
%{buildroot}%{_bindir}/omp completions zsh > %{buildroot}%{_datadir}/zsh/site-functions/_omp
%{buildroot}%{_bindir}/omp completions fish > %{buildroot}%{_datadir}/fish/vendor_completions.d/omp.fish

%check
version=$(%{buildroot}%{_bindir}/omp --version)
test "$version" = "omp/%{version}"
test -s %{buildroot}%{_datadir}/bash-completion/completions/omp
test -s %{buildroot}%{_datadir}/zsh/site-functions/_omp
test -s %{buildroot}%{_datadir}/fish/vendor_completions.d/omp.fish

%files
%license LICENSE THIRD-PARTY-NOTICES.txt
%doc README.md
%{_bindir}/omp
%{_datadir}/bash-completion/completions/omp
%{_datadir}/zsh/site-functions/_omp
%{_datadir}/fish/vendor_completions.d/omp.fish

%changelog

* Fri Jan 01 2027 vitrasti <vitrasti@protonmail.com> - 19.9.1-1
- Update to 19.9.1
- Anthropic usage reports the served tier when a Fast turn is downgraded
- Remote compaction no longer splits an emoji and fails later requests

* Wed Dec 30 2026 vitrasti <vitrasti@protonmail.com> - 19.9.0-1
- Update to 19.9.0
- Breaking: generate_image and tts are now media.image.* and media.speech.speak
- Includes fixes from 19.8.10 through 19.8.16

* Tue Dec 22 2026 vitrasti <vitrasti@protonmail.com> - 19.8.9-1
- Update to 19.8.9
- Claude thinking titles; Grok image generation and editing in Stencil
- Opus 5.6 and Sonnet 5.6 compaction, timeout, and schema-enforcement fixes
- Antigravity CLI no longer replays the transcript after compacting tool results

* Mon Dec 21 2026 vitrasti <vitrasti@protonmail.com> - 19.8.6-1
- Update to 19.8.6
- GPT-5.6+ prompt-cache head shared across sessions; subagent thinking
  capped by the spawning agent; /live idle-stop after 10 minutes
- Bug fixes: relay and stream-truncation errors auto-retry, DeepSeek V4
  effort mapping, SQLite integers above 2^53, stale LSP rename writes

* Sat Dec 19 2026 vitrasti <vitrasti@protonmail.com> - 19.8.4-1
- Update to 19.8.4
- Stencil omp-pass provider; quoted tool-call text is no longer executed

* Wed Dec 16 2026 vitrasti <vitrasti@protonmail.com> - 19.7.0-1
- Update to 19.7.0

* Wed Dec 10 2026 vitrasti <vitrasti@protonmail.com> - 19.4.10-1
- Update to 19.4.10
- Sign in with Google (AI Ultra) for plan-based Gemini access
- Image generation/editing via Antigravity CLI login
- ShakeConfig.thinkingSavings to drop whole thinking blocks

* Wed Dec 09 2026 vitrasti <vitrasti@protonmail.com> - 19.4.9-1
- Update to 19.4.9
- Fix lost background-job completions when a queued follow-up fails
- V2 remote compaction reuses the prompt cache for GPT-6.2 Sol and
  Azure OpenAI
- Provider fixes: cleaner Google/OpenAI/Anthropic HTTP errors, Google
  stream retries for transient Cloudflare 520-524, GLM-style tool-call
  argument merging

* Sun Dec 06 2026 vitrasti <vitrasti@protonmail.com> - 19.4.5-1
- Update to 19.4.5
- /tree branches graph and folded /resume branch rows
- usage.refreshInterval setting and auth-broker version exchange

* Thu Dec 03 2026 vitrasti <vitrasti@protonmail.com> - 19.4.1-1
- Update to 19.4.1
- Scheduled prompts, runtime MCP management, and optional credential encryption
- Improve token counts, compaction, prompt caching, and provider failover
- Breaking: Jinja-style templates; nested subagents disabled by default
- x64 native addons now require x86-64-v2; remove the separate AVX2 variant

* Sun Nov 29 2026 vitrasti <vitrasti@protonmail.com> - 19.3.0-1
- Update to 19.3.0
- Compaction output token budget; default reserve compaction threshold capped at 690k tokens
- Forked agents can reuse parent prompt cache when tool wording differs
- Fixed DeepSeek DSML markup leaking into tool-call arguments and history
- Fixed unmet soft tool requirements leaving tool calls unanswered on retry

* Mon Nov 23 2026 vitrasti <vitrasti@protonmail.com> - 19.1.1-1
- Update to 19.1.1
- Guard oversized handoffs against the model context window
- Fix speculative tool calls hanging when discarded or aborted
- Devin: quota-aware account selection, billing failures treated as usage limits

* Wed Nov 18 2026 vitrasti <vitrasti@protonmail.com> - 18.22.2-1
- Update to 18.22.2
- Native Kiro provider; Tern plan review editing and comments
- Disassembler tools moved to the dsm namespace (ida/ghidra settings renamed)

* Mon Nov 16 2026 vitrasti <vitrasti@protonmail.com> - 18.21.0-1
- Update to 18.21.0
- Automatic reasoning detection for unknown models; Modal inference provider
- Antigravity CLI provider, inline image and web-page embeds
- AgentSession run lifecycle API change (agent_end / agent_pause)

* Thu Nov 12 2026 vitrasti <vitrasti@protonmail.com> - 18.19.0-1
- Update to 18.19.0
- Add Liquid AI provider and judge models (d1.1, d1-ultra)
- Fix Gemini CLI/Antigravity thought-signature and quota-bucket handling

* Tue Nov 10 2026 vitrasti <vitrasti@protonmail.com> - 18.18.6-1
- Update to 18.18.6

* Fri Nov 06 2026 vitrasti <vitrasti@protonmail.com> - 18.17.0-1
- Update to 18.17.0

* Wed Nov 04 2026 vitrasti <vitrasti@protonmail.com> - 18.16.0-1
- Update to 18.16.0

* Mon Nov 02 2026 vitrasti <vitrasti@protonmail.com> - 18.15.0-2
- Fetch CLI and native addon notices from the versioned source tree

* Mon Nov 02 2026 vitrasti <vitrasti@protonmail.com> - 18.15.0-1
- Update to 18.15.0

* Wed Oct 28 2026 vitrasti <vitrasti@protonmail.com> - 18.13.3-1
- Update to 18.13.3

* Tue Oct 27 2026 vitrasti <vitrasti@protonmail.com> - 18.13.2-1
- Update to 18.13.2

* Thu Oct 22 2026 vitrasti <vitrasti@protonmail.com> - 18.12.6-1
- Update to 18.12.6

* Mon Oct 19 2026 vitrasti <vitrasti@protonmail.com> - 18.12.2-1
- Update to 18.12.2

* Fri Oct 16 2026 vitrasti <vitrasti@protonmail.com> - 18.11.1-1
- Update to 18.11.1

* Tue Oct 13 2026 vitrasti <vitrasti@protonmail.com> - 18.10.3-1
- Update to 18.10.3

* Mon Oct 12 2026 vitrasti <vitrasti@protonmail.com> - 18.10.2-1
- Update to 18.10.2

* Sun Oct 11 2026 vitrasti <vitrasti@protonmail.com> - 18.9.1-1
- Update to 18.9.1

* Fri Oct 09 2026 vitrasti <vitrasti@protonmail.com> - 18.8.6-1
- Update to 18.8.6

* Wed Oct 07 2026 vitrasti <vitrasti@protonmail.com> - 18.8.2-1
- Update to 18.8.2

* Tue Oct 06 2026 vitrasti <vitrasti@protonmail.com> - 18.6.3-1
- Update to 18.6.3

* Sun Oct 04 2026 vitrasti <vitrasti@protonmail.com> - 18.6.1-1
- Initial package for personal COPR
- Install the official standalone executable and shell completions
- Include upstream license and third-party notices
