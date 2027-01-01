# Personal COPR package. Version is bumped by hand.
# Upstream GitHub tag is v plus the package version.

Name:           hermes-agent
Version:        1.1.3
Release:        1%{?dist}
Summary:        The self-improving AI agent — creates skills from experience, improves them during use, and runs anywhere

License:        MIT
URL:            https://github.com/NousResearch/hermes-agent
Source0:        %{url}/archive/refs/tags/v%{version}.tar.gz#/%{name}-%{version}.tar.gz
Source1:        hermes.sh
# Relax exact PyPI pins so Fedora can satisfy %%pyproject_buildrequires.
# Drop core deps that are not in Fedora.
Patch0:         relax-deps.patch
# Teach upstream's install-method detector about RPM/ostree and refuse
# in-place `hermes update` / `hermes uninstall`.
Patch1:         managed-update.patch
# Always include this patch in the SRPM; COPR creates the SRPM without a
# Fedora-specific macro before building it in individual chroots.
Patch2:         python315-compat.patch
# Make the RPM-built Electron artifact use external package updates.
Patch3:         rpm-desktop-update.patch
# Upstream requires Node >=26, but Fedora 43-45 ship Node 22/24.
# Restore the previously supported range so the RPM builds with distro Node.
Patch4:         node22-engines.patch

ExclusiveArch:  x86_64
BuildRequires:  python3-devel
BuildRequires:  python3dist(wheel)
%if 0%{?fedora} >= 44
BuildRequires:  nodejs22-bin >= 1:22.22.0
# Full ICU data is only a weak dep; without it Intl.Segmenter segfaults
# (Rolldown calls it) in mock, which skips weak deps.
BuildRequires:  nodejs22-full-i18n
%else
# F43 ships Node 22 as the mainline nodejs package.
BuildRequires:  nodejs >= 1:22.22.0
BuildRequires:  nodejs-full-i18n
%endif
BuildRequires:  curl
BuildRequires:  gcc-c++
BuildRequires:  make
BuildRequires:  libX11-devel
BuildRequires:  libXi-devel

# The Electron runtime is prebuilt and retains native libraries inside its
# private tree; do not split its symbols into a separate debuginfo RPM.
%global debug_package %{nil}

# Skill helper scripts may have Node shebangs. Node is optional at runtime.
%global __brp_mangle_shebangs_exclude_from %{_datadir}/hermes-agent/.*
%global __requires_exclude %{?__requires_exclude:%{__requires_exclude}|}^/usr/bin/node$

# Core pyproject.toml dependencies. Versions are unpinned so Fedora's
# python3dist packages can satisfy them. Automatic Requires generation
# cannot see .dist-info because the payload is installed outside sitelib.
Requires:       python3dist(openai)
Requires:       python3dist(certifi)
Requires:       python3dist(truststore)
Requires:       python3dist(python-dotenv)
Requires:       python3dist(fire)
Requires:       python3dist(httpx)
# httpx[socks] extra; Fedora's python3-httpx does not Provide the extra.
Requires:       python3dist(socksio)
Requires:       python3dist(rich)
Requires:       python3dist(tomli-w)
Requires:       python3dist(ruamel-yaml)
Requires:       python3dist(requests)
Requires:       python3dist(jinja2)
Requires:       python3dist(pydantic)
Requires:       python3dist(prompt-toolkit)
Requires:       python3dist(croniter)
Requires:       python3dist(snowballstemmer)
Requires:       python3dist(packaging)
Requires:       python3dist(defusedxml)
Requires:       python3dist(markdown)
Requires:       python3dist(pyjwt)
Requires:       python3dist(cryptography)
Requires:       python3dist(aiohttp)
Requires:       python3dist(qrcode)
Requires:       python3dist(urllib3)
Requires:       python3dist(psutil)
Requires:       python3dist(websockets)
Requires:       python3dist(pathspec)
Requires:       python3dist(fastapi)
Requires:       python3dist(uvicorn)
Requires:       python3dist(httptools)
Requires:       python3dist(watchfiles)
Requires:       python3dist(python-multipart)
Requires:       python3dist(ptyprocess)
Requires:       python3dist(pillow)

# Optional extras. Suggests (not Recommends): rpm-ostree installs weak
# deps by default; Electron already ships Chromium in the RPM.
Suggests:       nodejs
Suggests:       ripgrep
Suggests:       ffmpeg-free
Suggests:       chromium

%description
The self-improving AI agent built by Nous Research. It creates skills from
experience, improves them during use, and can run on a laptop, VPS, or an
immutable Fedora CoreOS / Kinoite / bootc image.

This RPM installs the agent under %{_datadir}/hermes-agent (upstream is not
src-layout and would pollute system site-packages with top-level modules).
Runtime state lives in $HERMES_HOME (default ~/.hermes). Lazy PyPI installs
are disabled so the package does not write under /usr at runtime.
`hermes update` / `hermes uninstall` are refused; upgrade via rpm-ostree or
a bootc image rebuild.
The x86_64 package also contains a prebuilt Electron desktop app. Run
`hermes desktop` or `hermes gui` to launch it with this RPM's agent backend.

%prep
%autosetup -N -p1 -n hermes-agent-%{version}
%autopatch -p1 -m 0 -M 1
# Fedora 45+ defaults to Python 3.15; its packaged dependencies use 3.15.
%if 0%{?fedora} >= 45
%patch -P 2 -p1
%endif
%patch -P 3 -p1
%patch -P 4 -p1

%generate_buildrequires
%pyproject_buildrequires

%build
export HERMES_RPM_BUILD=1
%pyproject_wheel
# COPR networking is enabled for this personal project. Lockfile-controlled
# downloads, native bindings and Electron packaging happen only in the build.
node --version
# pnpm 12 is a standalone executable, pinned with its digest in upstream's
# PM lock. Keep it and all download/cache state inside the build tree.
export TMPDIR="$PWD/.rpm-tmp"
export XDG_CACHE_HOME="$PWD/.rpm-cache"
export XDG_DATA_HOME="$PWD/.rpm-data"
mkdir -p "$TMPDIR" "$XDG_CACHE_HOME" "$XDG_DATA_HOME" .rpm-tools/pnpm
read -r PNPM_URL PNPM_SHA256 < <(%{python3} -c 'import json; p = json.load(open("pm/lock.json"))["packages"]["pnpm"]["artifacts"]["linux-x64"][0]; print(p["url"], p["sha256"])')
curl -fL --retry 3 "$PNPM_URL" -o .rpm-tools/pnpm.tgz
printf '%s  %s\n' "$PNPM_SHA256" .rpm-tools/pnpm.tgz | sha256sum -c -
tar -xzf .rpm-tools/pnpm.tgz -C .rpm-tools/pnpm --strip-components=1
export PATH="$PWD/.rpm-tools/pnpm:$PATH"
pnpm --version
# This also prepares the locked Electron runtime; pnpm itself skips its
# acquisition script. The helper enforces the pin and frozen lockfile.
node scripts/build/node-deps.mjs --source "$PWD" --workspace apps/desktop
node apps/desktop/scripts/stage-native-deps.mjs --source "$PWD" --out "$PWD/apps/desktop/build/native-deps"
export HERMES_PAYLOAD_VERSION=%{version}
pnpm --dir apps/desktop run build
pnpm --dir apps/desktop run builder --native-deps "$PWD/apps/desktop/build/native-deps" --linux --x64 --dir
test -x apps/desktop/release/linux-unpacked/Hermes
test -f apps/desktop/release/linux-unpacked/resources/app.asar

%install
export HERMES_RPM_BUILD=1
%pyproject_install

install -d -m0755 %{buildroot}%{_libexecdir}/hermes-agent/desktop
cp -a apps/desktop/release/linux-unpacked/. %{buildroot}%{_libexecdir}/hermes-agent/desktop/
# Chromium requires a root-owned setuid helper when unprivileged user
# namespaces are disabled. RPM installs the buildroot payload as root.
chmod 4755 %{buildroot}%{_libexecdir}/hermes-agent/desktop/chrome-sandbox

# Keep the setuptools entry point, and put the RPM wrapper on /usr/bin/hermes.
mv %{buildroot}%{_bindir}/hermes %{buildroot}%{_bindir}/hermes-cli
install -Dpm0755 %{SOURCE1} %{buildroot}%{_bindir}/hermes

# Private payload dir: upstream ships top-level modules (cli.py, utils.py)
# that must not land in %%{python3_sitelib}.
install -d -m0755 %{buildroot}%{_datadir}/hermes-agent
find %{buildroot}%{python3_sitelib} -mindepth 1 -maxdepth 1 \
    -exec mv {} %{buildroot}%{_datadir}/hermes-agent/ \;

# Bundled skills / optional assets / locales are data, not importable packages.
cp -a skills optional-skills %{buildroot}%{_datadir}/hermes-agent/
if [ -d optional-mcps ]; then
    cp -a optional-mcps %{buildroot}%{_datadir}/hermes-agent/
fi
if [ -d locales ]; then
    cp -a locales %{buildroot}%{_datadir}/hermes-agent/
fi

# Upstream install-method stamp (next to the code tree, not $HERMES_HOME).
printf 'rpm\n' > %{buildroot}%{_datadir}/hermes-agent/.install_method

# Keep imports working for hermes-cli / hermes-acp / hermes-agent.
install -d -m0755 %{buildroot}%{python3_sitelib}
printf '%s\n' '%{_datadir}/hermes-agent' \
    > %{buildroot}%{python3_sitelib}/hermes-agent.pth

# Byte-compile modules outside sitelib (Python packaging guidelines).
%py_byte_compile %{python3} %{buildroot}%{_datadir}/hermes-agent/

%check
export PYTHONPATH=%{buildroot}%{_datadir}/hermes-agent
export HERMES_DISABLE_LAZY_INSTALLS=1
export PYTHONDONTWRITEBYTECODE=1
export HERMES_BUNDLED_SKILLS=%{buildroot}%{_datadir}/hermes-agent/skills
export HERMES_OPTIONAL_SKILLS=%{buildroot}%{_datadir}/hermes-agent/optional-skills
%{buildroot}%{_bindir}/hermes-cli --help >/dev/null
%{buildroot}%{_bindir}/hermes-cli update 2>&1 | grep -E "managed by RPM|rpm-ostree|bootc"

%files
%doc README.md
%license LICENSE
%{_bindir}/hermes
%{_bindir}/hermes-cli
%{_bindir}/hermes-acp
%{_bindir}/hermes-agent
%{python3_sitelib}/hermes-agent.pth
%{_datadir}/hermes-agent/
%{_libexecdir}/hermes-agent/desktop/

%changelog
* Fri Jan 01 2027 vitrasti <vitrasti@protonmail.com> - 1.1.3-1
- Update to 1.1.3
- Patch rollup of 1,691 PRs since 1.1.2; curated notes ship with 1.2.0
- Marketplace Agents, local TinyASR, typed routines, and Library
- In-app browser popup sign-in and new tabs
- Refresh relax-deps.patch for comment and python-multipart bound drift
- The other four patches still apply

* Wed Dec 30 2026 vitrasti <vitrasti@protonmail.com> - 1.1.2-1
- Update to 1.1.2
- Directed video, Python plugin SDK beta, and multi-step computer use (1.1.0)
- Mobile gateway sign-in fix (1.1.1)
- Refresh relax-deps.patch; drop quickjs-ng, which Fedora does not ship

* Tue Dec 22 2026 vitrasti <vitrasti@protonmail.com> - 1.0.8-1
- Update to 1.0.8
- Share projects across agents, staggered cron starts, webhook event queue
- Faster CLI streaming, session search, and compressed-session resume
- Curated notes still deferred to 1.1.0
- Refresh relax-deps.patch for moved pins; the other four patches still apply

* Sat Dec 19 2026 vitrasti <vitrasti@protonmail.com> - 1.0.7-1
- Update to 1.0.7
- Curated notes ship with 1.1.0; all five patches still apply

* Wed Dec 16 2026 vitrasti <vitrasti@protonmail.com> - 1.0.5-1
- Update to 1.0.5
- Refresh managed-update.patch for 1.0.5 (uninstall handler moved to uninstall.py,
  updated update_contract.py context)

* Wed Dec 09 2026 vitrasti <vitrasti@protonmail.com> - 1.0.0-1
- Update to 1.0.0 ("Olympus" milestone release)
- Refresh relax-deps.patch for 1.0.0; add defusedxml core dependency
  (hardened XML parsing) and its python3dist requirement
- Refresh node22-engines.patch context for upstream devDependencies
  reshuffle so it applies cleanly with strict --fuzz=0
- optional-mcps directory is gone upstream; the install guard already
  handles it

* Thu Dec 03 2026 vitrasti <vitrasti@protonmail.com> - 0.23.6-1
- Update to 0.23.6
- Refresh dependency and desktop-update patches for the new source
- Add aiohttp and qrcode dependencies for default messaging plugins
- Upstream moves messaging integrations to plugins and removes ByteRover/RetainDB

* Tue Nov 24 2026 vitrasti <vitrasti@protonmail.com> - 0.23.4-1
- Update to 0.23.4

* Mon Nov 23 2026 vitrasti <vitrasti@protonmail.com> - 0.23.3-1
- Update to 0.23.3
- Upstream calls this a patch rollup (~370 PRs since 0.23.2); curated notes ship with 0.24.0
- All four patches verified to apply against v0.23.3

* Wed Nov 18 2026 vitrasti <vitrasti@protonmail.com> - 0.23.2-1
- Update to 0.23.2
- Refresh relax-deps.patch for the truststore comment and pinned wheel
- Upstream calls this a patch rollup; curated notes ship with 0.24.0
- Includes durable subagents, hermes fallback check, and Gemini Interactions API

* Thu Nov 12 2026 vitrasti <vitrasti@protonmail.com> - 0.23.1-2
- Refresh dependency patch after upstream removed tenacity
- Refresh Node engines patch for upstream's pnpm migration
- Build desktop with checksum-verified PM-pinned pnpm and frozen lockfile

* Thu Nov 12 2026 vitrasti <vitrasti@protonmail.com> - 0.23.1-1
- Update to 0.23.1
- Raise plugin catalog size cap 2 MiB -> 16 MiB so the live catalog is used
  again instead of silently falling back to the shipped one

* Fri Nov 06 2026 vitrasti <vitrasti@protonmail.com> - 0.23.0-1
- Update to 0.23.0
- Refresh relax-deps.patch for upstream setuptools 84.1.0 build requirement

* Wed Nov 04 2026 vitrasti <vitrasti@protonmail.com> - 0.22.7-2
- Restore the previous Node engines range (^22.22.0 || ^24.11.0 || >=26.0.0)
  so npm ci works with Fedora's Node 22; 0.22.7 raised it to >=26

* Wed Nov 04 2026 vitrasti <vitrasti@protonmail.com> - 0.22.7-1
- Update to 0.22.7
- Refresh relax-deps.patch for upstream dependency bumps (openai 2.54.0,
  pydantic 2.14.1, requests 2.34.2, cryptography 50.0.2, resvg-py 0.5.0,
  nemo-relay 0.11)

* Fri Oct 23 2026 vitrasti <vitrasti@protonmail.com> - 0.22.5-1
- Update to 0.22.5
- Refresh relax-deps.patch for upstream dependency bumps (certifi
  2026.10.19, Pillow 13.0.0)

* Thu Oct 22 2026 vitrasti <vitrasti@protonmail.com> - 0.22.4-1
- Update to 0.22.4
- Refresh relax-deps.patch for upstream dependency changes (PyJWT 2.15.1,
  urllib3 2.8.0, new ruamel.yaml.clib pin)

* Fri Oct 16 2026 vitrasti <vitrasti@protonmail.com> - 0.22.2-1
- Update to 0.22.2

* Mon Oct 12 2026 vitrasti <vitrasti@protonmail.com> - 0.21.7-1
- Update to 0.21.7
- Refresh relax-deps.patch: upstream nemo-relay pin moved to 0.10

* Mon Oct 12 2026 vitrasti <vitrasti@protonmail.com> - 0.21.6-7
- Fix nodejs22-npm BuildRequires epoch for Fedora 45 and rawhide (npm epoch 2)

* Mon Oct 12 2026 vitrasti <vitrasti@protonmail.com> - 0.21.6-6
- BuildRequire full Node ICU data; Intl.Segmenter crashed Vite without it
- Drop the desktop build memory tweaks; memory was not the cause

* Mon Oct 12 2026 vitrasti <vitrasti@protonmail.com> - 0.21.6-5
- Use mainline nodejs and nodejs-npm on Fedora 43
- Reduce desktop renderer build memory for 2 GiB COPR builders

* Sun Oct 11 2026 vitrasti <vitrasti@protonmail.com> - 0.21.6-4
- Build and ship the x86_64 Electron desktop app with the RPM backend

* Sun Oct 11 2026 vitrasti <vitrasti@protonmail.com> - 0.21.6-3
- Allow Python 3.15 when building on Fedora 45 and newer

* Sun Oct 11 2026 vitrasti <vitrasti@protonmail.com> - 0.21.6-2
- Keep the dependency array closed after removing nemo-relay

* Sun Oct 11 2026 vitrasti <vitrasti@protonmail.com> - 0.21.6-1
- Update to 0.21.6
- Refresh relax-deps.patch for upstream dependency markers
- Refresh managed-update.patch for the uninstall command

* Wed Sep 30 2026 vitrasti <vitrasti@protonmail.com> - 0.21.5-1
- Update to 0.21.5

* Wed Sep 23 2026 vitrasti <vitrasti@protonmail.com> - 0.21.4-1
- Initial release for personal copr repo.
