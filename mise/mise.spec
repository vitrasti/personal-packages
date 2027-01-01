%global debug_package %{nil}
%undefine _package_note_file

Name:           mise
Version:        2026.12.23
Release:        1%{?dist}
Summary:        Dev tools, env vars, and tasks in one CLI

License:        MIT
URL:            https://github.com/jdx/mise
Source0:        %{url}/archive/v%{version}/%{name}-%{version}.tar.gz

BuildRequires:  cargo >= 1.97
BuildRequires:  rust >= 1.97
BuildRequires:  gcc
BuildRequires:  cmake
BuildRequires:  git
BuildRequires:  pkgconfig(openssl)
BuildRequires:  pkgconfig(zlib)

%description
mise prepares your development environment before each command runs. It installs
and switches between project tools, loads environment variables, and runs tasks
from the same configuration.

%prep
%autosetup

%install
# Retain the workaround for older aws-lc-sys/cc combinations that let
# mock's -O2 CFLAGS override jitterentropy-base.c's required -O0. The
# current aws-lc-sys still supports this switch. On Linux AWS-LC seeds
# its CSPRNG from getrandom(2) without the optional CPU jitter source.
export AWS_LC_SYS_NO_JITTER_ENTROPY=1
export CARGO_PROFILE_RELEASE_BUILD_OVERRIDE_OPT_LEVEL=3
# Drop self_update so package/rpm-ostree owns upgrades (required on immutable
# Fedora CoreOS where /usr cannot be rewritten in place). Keep the rest of the
# upstream default feature set: native-tls + vendored lua for vfox.
RUSTFLAGS='-C strip=symbols' \
    cargo install \
        --root=%{buildroot}%{_prefix} \
        --path=. \
        --locked \
        --no-default-features \
        --features native-tls,vfox/vendored-lua
rm -f %{buildroot}%{_prefix}/.crates.toml \
    %{buildroot}%{_prefix}/.crates2.json

install -Dpm0644 man/man1/mise.1 %{buildroot}%{_mandir}/man1/mise.1

install -Dpm0644 completions/mise.bash \
    %{buildroot}%{_datadir}/bash-completion/completions/mise
install -Dpm0644 completions/_mise \
    %{buildroot}%{_datadir}/zsh/site-functions/_mise
install -Dpm0644 completions/mise.fish \
    %{buildroot}%{_datadir}/fish/vendor_completions.d/mise.fish

# Install under /usr/lib (not /opt) so the package layers cleanly on
# rpm-ostree/immutable Fedora, where /opt is typically a symlink to /var/opt.
# mise looks for this file relative to the install prefix (lib/mise/...).
mkdir -p %{buildroot}%{_prefix}/lib/mise
cat > %{buildroot}%{_prefix}/lib/mise/mise-self-update-instructions.toml <<'TOML'
message = "To update mise, run:\n\n  sudo dnf upgrade mise\n\nOn Fedora CoreOS / rpm-ostree:\n\n  sudo rpm-ostree upgrade\n"
TOML

%check
%{buildroot}%{_bindir}/mise --version | grep -Fqe "%{version}"

%files
%license LICENSE
%doc README.md
%{_bindir}/mise
%{_mandir}/man1/mise.1*
%{_datadir}/bash-completion/completions/mise
%{_datadir}/zsh/site-functions/_mise
%{_datadir}/fish/vendor_completions.d/mise.fish
%dir %{_prefix}/lib/mise
%{_prefix}/lib/mise/mise-self-update-instructions.toml

%changelog

* Fri Jan 01 2027 vitrasti <vitrasti@protonmail.com> - 2026.12.23-1
- Update to 2026.12.23
- Fix commands that exited 0 with no output when a connection broke
- Update pull requests can follow a schedule and hold breaking updates
- Breaking: --pr-security is removed; automerge skips known-breaking updates

* Wed Dec 30 2026 vitrasti <vitrasti@protonmail.com> - 2026.12.22-1
- Update to 2026.12.22
- Experimental dependency updates for Terraform, Helm, Maven, Gradle, Poetry and more
- Static shims; locked mode fails instead of falling through to PATH

* Tue Dec 22 2026 vitrasti <vitrasti@protonmail.com> - 2026.12.15-1
- Update to 2026.12.15
- Experimental native Nix backend and mise nix, with no system Nix install
- Bootstrap can hand a root-only host to its maintenance user, set host
  settings, and remove apt packages
- Upgrade pull requests can auto-merge and keep CI fixup commits

* Mon Dec 21 2026 vitrasti <vitrasti@protonmail.com> - 2026.12.14-1
- Update to 2026.12.14
- Per-host http.credentials for private mirrors and PyPI indexes (command
  or git credential helper; login passed to uv, never written to disk)
- -g shorthand for --global on upgrade, outdated and run; upgrade_prs
  grouping improvements
- Bug fixes: credential-helper deadlock, unreadable files from HFS+ DMGs,
  pruning after mise upgrade

* Sat Dec 19 2026 vitrasti <vitrasti@protonmail.com> - 2026.12.13-1
- Update to 2026.12.13
- Experimental grouped upgrade pull requests, install verification, mise status

* Wed Dec 16 2026 vitrasti <vitrasti@protonmail.com> - 2026.12.10-1
- Update to 2026.12.10 (security fixes for extract_max_ratio and GitHub OAuth token scoping)

* Wed Dec 10 2026 vitrasti <vitrasti@protonmail.com> - 2026.12.6-1
- Update to 2026.12.6
- Install tools from Windows Installer (.msi) packages like archives
- aqua rename_exe, trusted_root for private Sigstore, task freshness
  across separate mise run invocations

* Wed Dec 09 2026 vitrasti <vitrasti@protonmail.com> - 2026.12.5-1
- Update to 2026.12.5
- Warn when a file task has #USAGE lines that are ignored
- Registry adds microsoft/tgrep (trigram-indexed grep)

* Sun Dec 06 2026 vitrasti <vitrasti@protonmail.com> - 2026.12.3-1
- Update to 2026.12.3
- Experimental [skills] declarations from GitHub, pinned in mise.lock
- pre/postuninstall hooks and per-tool cargo registry option
- mise audit --monorepo and attestations_since for github: tools

* Thu Dec 03 2026 vitrasti <vitrasti@protonmail.com> - 2026.12.1-1
- Update to 2026.12.1
- Require Rust/Cargo 1.97 and honor upstream rust-version checks
- Keep self-update disabled and native TLS plus vendored Lua enabled
- Security hardening, parallel task scripts, smarter monorepo affected selection
- Breaking: ubi backend and deprecated config forms removed; new lockfiles use v5

* Tue Nov 24 2026 vitrasti <vitrasti@protonmail.com> - 2026.11.14-1
- Update to 2026.11.14

* Mon Nov 23 2026 vitrasti <vitrasti@protonmail.com> - 2026.11.12-1
- Update to 2026.11.12
- mise audit and mise upgrade --vulnerable (OSV.dev advisory checks)
- mise prune --system, per-tool bump = false, more flexible dotfile groups

* Wed Nov 18 2026 vitrasti <vitrasti@protonmail.com> - 2026.11.10-1
- Update to 2026.11.10
- mise lock --check for CI, enable_backends allowlist, per-tool musl/glibc builds

* Mon Nov 16 2026 vitrasti <vitrasti@protonmail.com> - 2026.11.9-1
- Update to 2026.11.9
- Task lock pools and tag-based task dependencies, Unix socket sandboxing
- Bootstrap settings plugins and argv in command wrappers (2026.11.8)

* Thu Nov 12 2026 vitrasti <vitrasti@protonmail.com> - 2026.11.7-1
- Update to 2026.11.7
- mise run --multi checklist picker, shims.fallback_to_installed,
  task run history in tasks info/ls --json

* Tue Nov 10 2026 vitrasti <vitrasti@protonmail.com> - 2026.11.5-1
- Update to 2026.11.5

* Fri Nov 06 2026 vitrasti <vitrasti@protonmail.com> - 2026.11.2-1
- Update to 2026.11.2

* Wed Nov 04 2026 vitrasti <vitrasti@protonmail.com> - 2026.11.0-1
- Update to 2026.11.0

* Mon Nov 02 2026 vitrasti <vitrasti@protonmail.com> - 2026.10.25-1
- Update to 2026.10.25

* Tue Oct 27 2026 vitrasti <vitrasti@protonmail.com> - 2026.10.21-1
- Update to 2026.10.21

* Sat Oct 24 2026 vitrasti <vitrasti@protonmail.com> - 2026.10.19-1
- Update to 2026.10.19

* Thu Oct 22 2026 vitrasti <vitrasti@protonmail.com> - 2026.10.17-1
- Update to 2026.10.17

* Mon Oct 19 2026 vitrasti <vitrasti@protonmail.com> - 2026.10.14-1
- Update to 2026.10.14

* Fri Oct 16 2026 vitrasti <vitrasti@protonmail.com> - 2026.10.11-1
- Update to 2026.10.11

* Sun Oct 11 2026 vitrasti <vitrasti@protonmail.com> - 2026.10.8-1
- Update to 2026.10.8

* Fri Oct 09 2026 vitrasti <vitrasti@protonmail.com> - 2026.10.5-1
- Update to 2026.10.5

* Wed Oct 07 2026 vitrasti <vitrasti@protonmail.com> - 2026.10.4-2
- Disable CPU jitter entropy (AWS_LC_SYS_NO_JITTER_ENTROPY=1): the
  aws-lc-sys 0.45.0 -O0 guard is broken under cc 1.6.0, which broke the
  build with mock's -O2 CFLAGS. Linux seeds from getrandom(2) instead.

* Wed Oct 07 2026 vitrasti <vitrasti@protonmail.com> - 2026.10.4-1
- Update to 2026.10.4

* Tue Oct 06 2026 vitrasti <vitrasti@protonmail.com> - 2026.10.3-1
- Update to 2026.10.3

* Sun Oct 04 2026 vitrasti <vitrasti@protonmail.com> - 2026.10.2-1
- Update to 2026.10.2

* Wed Sep 30 2026 vitrasti <vitrasti@protonmail.com> - 2026.9.18-1
- Update to 2026.9.18

* Wed Sep 23 2026 vitrasti <vitrasti@protonmail.com> - 2026.9.12-1
- Update to 2026.9.12

* Sun Sep 07 2026 vitrasti <vitrasti@protonmail.com> - 2026.9.1-1
- Update to 2026.9.1

* Mon Aug 24 2026 vitrasti <vitrasti@protonmail.com> - 2026.8.12-1
- Initial release for personal copr repo.
- Build without self_update for package/rpm-ostree managed upgrades
- Install update instructions under /usr/lib/mise for Fedora CoreOS
