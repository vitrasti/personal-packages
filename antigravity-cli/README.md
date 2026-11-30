# Antigravity CLI

RPM packaging based on [amazingakai/copr](https://copr.fedorainfracloud.org/coprs/amazingakai/copr/)'s
`antigravity-cli` package by Azhar Momin, adapted to this repository's standalone
binary packaging pattern. The primary target is Fedora CoreOS; ordinary Fedora
is also supported.

## Layout and updates

- Official upstream glibc binaries for x86_64 and aarch64; no Node.js dependency.
- Executable: `/usr/libexec/antigravity-cli/agy`.
- Launcher: `/usr/bin/agy`; `/usr/bin/antigravity-cli` is an alias.
- The launcher sets `AGY_CLI_DISABLE_AUTO_UPDATE=true`, as in the base COPR
  package. Use RPM/package-manager updates, not upstream install/update commands.
- No `/opt` or `/usr/local` payload, installation scriptlets, shell profile
  changes, or system services. User state and authentication remain managed by
  upstream in the user's writable home directory.

On Fedora CoreOS, after configuring your COPR repository in `/etc/yum.repos.d/`,
layer with `sudo rpm-ostree install antigravity-cli`, then reboot into the new
deployment. Update with `sudo rpm-ostree upgrade` and reboot. The package does
not require enabling the original amazingakai COPR.

Run `agy` to authenticate. Upstream documents browser sign-in locally and an
authorization URL for remote/SSH use; a desktop session is not required on the
CoreOS host. Optional agent tools/runtimes depend on your workload and are not
installed automatically by this package.

## Sources and verification

Both architecture archives are declared in the spec so one SRPM supports
multi-architecture COPR builds. Keep `agy.sh` and this README beside the spec
when submitting a COPR SCM build.

For 1.5.20, the archives in the base COPR SRPM matched the SHA-256 digests
published by the upstream GitHub release API:

```text
7a29d559fed896471a846e067023eee84e4bed60654f1dd0c9e00f70671565eb  agy_cli_linux_x64.tar.gz
561694715657ff8d3e790fd723de0a5e8be624e95f8b839f171cbafdf334ab9b  agy_cli_linux_arm64.tar.gz
```

The spec's `%check` performs static packaging checks only. It does not launch
the agent, authenticate, modify host state, or make network requests. These
checks do not establish runtime compatibility; validate that separately in an
isolated environment before publishing.

## Upstream terms and privacy

This is proprietary Google software, not an open-source rebuild. Upstream's
archives do not include a separate license file; the spec fetches the published
[Antigravity terms](https://antigravity.google/terms/) and installs that page as
license documentation. The website terms are not version-pinned and may change.

Review the terms and [privacy policy](https://policies.google.com/privacy)
before use. Upstream's README states that interactions data is collected for
product improvement by default, with an opt-out in settings. This package does
not change those settings or bypass Google's authentication/onboarding.

- [Official repository and releases](https://github.com/google-antigravity/antigravity-cli)
- [CLI documentation](https://antigravity.google/docs/cli/overview)
