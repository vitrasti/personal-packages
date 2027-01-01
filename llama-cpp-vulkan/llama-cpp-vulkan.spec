# Personal COPR package. Builders allow 2048 MiB, which is not enough for the
# 0.8.0 Web UI vite build. Embed the official UI asset from the matching
# llama.cpp release. npm ci still runs so locked dependency license notices are
# collected; enable buildroot networking for that.
# References: sneed/llama-cpp-vulkan and lacamar/arm64-misc on COPR.
%global upstream_tag v%{version}
%global llama_build_number 13865
%global llama_build_commit f1abd29bce8675f9c57a8d970e8a520b37f87b2a
# sha256 of the official llama-bN-ui.tar.gz asset for llama_build_number.
# Update this whenever llama_build_number changes.
%global ui_sha256 c0f4ced4686e6896970fcdca937b516fe3a3ec07e55ca2903743df84e74bd432
%global privlibdir %{_libdir}/%{name}
# Keep bundled ggml/llama libraries private to this application. Their internal
# dependencies are satisfied by this RPM, not by another ggml consumer.
%global __provides_exclude_from ^%{privlibdir}/.*$
%global __requires_exclude ^lib(ggml[^ ]*|llama[^ ]*|mtmd)[.]so.*$

Name:           llama-cpp-vulkan
Version:        1.3.0
Release:        1%{?dist}
Summary:        Local LLM inference tools and HTTP server with Vulkan acceleration
# Includes bundled C/C++ code and the compiled, locked upstream Web UI.
License:        MIT AND Apache-2.0 AND BSD-2-Clause AND BSD-3-Clause AND ISC AND 0BSD AND Zlib AND CC0-1.0 AND Unlicense AND OFL-1.1 AND BlueOak-1.0.0 AND MPL-2.0 AND LGPL-3.0-or-later AND Python-2.0 AND CC-BY-4.0
URL:            https://github.com/ggml-org/llama.cpp
Source0:        %{url}/archive/refs/tags/%{upstream_tag}.tar.gz#/llama.cpp-%{version}.tar.gz
Source1:        %{url}/releases/download/b%{llama_build_number}/llama-b%{llama_build_number}-ui.tar.gz

ExclusiveArch:  x86_64
BuildRequires:  cmake >= 3.19
BuildRequires:  gcc-c++
BuildRequires:  ninja-build
BuildRequires:  vulkan-loader-devel
BuildRequires:  vulkan-headers
BuildRequires:  glslc
BuildRequires:  spirv-headers-devel
BuildRequires:  openssl-devel
BuildRequires:  nodejs >= 1:22.12.0
BuildRequires:  npm
BuildRequires:  python3
BuildRequires:  binutils
Requires:       vulkan-loader%{?_isa}
# Intel's Vulkan ICD is in Mesa. Make it a hard dependency so image builds
# work even when weak dependencies are disabled (common on CoreOS/bootc).
Requires:       mesa-vulkan-drivers%{?_isa}
Requires:       ca-certificates
# These packages own the same upstream command names.
Conflicts:      llama-cpp

%description
llama.cpp runs local language models in GGUF format. This package builds the
Vulkan backend for GPU acceleration, including Intel GPUs using Fedora's Mesa
drivers, plus portable runtime-selected CPU backends for CPU fallback.

Includes llama, llama-cli, llama-server (HTTP/OpenAI-compatible API and embedded
Web UI), llama-quantize, llama-bench, llama-gguf-split and other upstream tools.

Suitable for Fedora CoreOS, rpm-ostree and bootc image builds: all application
files live in /usr. Store models in a writable directory such as
/var/lib/llama-cpp or your home directory; the user cache stays outside /usr.
The runtime user needs access to the GPU's /dev/dri/renderD* device. For an
application container, pass /dev/dri through to the container as well.

%prep
%autosetup -n llama.cpp-%{version}
# Official UI for this release. vite's production build exceeds COPR's 2048 MiB
# limit (JavaScript heap out of memory). CMake embeds ui/apps/chat/dist when
# index.html is already present and does not download a newer UI.
# (Since 1.1.0 the Web UI moved from tools/ui to ui/apps/chat.)
echo "%{ui_sha256}  %{SOURCE1}" | sha256sum -c -
mkdir -p ui/apps/chat/dist
tar -xzf %{SOURCE1} -C ui/apps/chat/dist --strip-components=1
test -s ui/apps/chat/dist/index.html
grep -q '"version":"b%{llama_build_number}"' ui/apps/chat/dist/build.json

%build
# Do not let CMake fetch a newer UI from Hugging Face or silently produce a
# server without its embedded Web UI. The matching release asset is unpacked
# in %%prep. npm ci only collects license notices from the locked tree.
export npm_config_cache="$PWD/.npm-cache"
export PLAYWRIGHT_SKIP_BROWSER_DOWNLOAD=1
pushd ui/apps/chat
# --legacy-peer-deps: the 1.1.0 lock file is only in sync for npm >= 11
# (upstream CI uses Node 24); Fedora's npm 10 otherwise re-resolves the
# optional @sveltejs/kit peer of runed and fails the npm ci sync check.
# With it, both npm 10 and 11 install the locked tree exactly.
npm ci --no-audit --no-fund --legacy-peer-deps
test -s dist/index.html
popd

# Preserve notices for bundled native code and Web UI dependencies.
%{python3} - <<'PY'
import json
from pathlib import Path
import shutil

notices = Path('LICENSES.bundled')
notices.mkdir(exist_ok=True)
for root in (Path('vendor'), Path('ggml'), Path('ui/apps/chat/node_modules')):
    for path in sorted(root.rglob('*')):
        if path.is_file() and path.name.lower().startswith(('license', 'copying', 'notice')):
            dest = notices / path
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(path, dest)
inventory = []
for path in sorted(Path('ui/apps/chat/node_modules').rglob('package.json')):
    package = json.loads(path.read_text())
    if package.get('name') and package.get('version'):
        inventory.append({key: package.get(key) for key in ('name', 'version', 'license')})
Path('BUNDLED-UI-PACKAGES.json').write_text(json.dumps(inventory, indent=2) + '\n')
PY

%cmake -G Ninja \
    -DBUILD_SHARED_LIBS=ON \
    -DCMAKE_INSTALL_LIBDIR=%{privlibdir} \
    -DCMAKE_INSTALL_RPATH=%{privlibdir} \
    -DGGML_BACKEND_DIR=%{privlibdir} \
    -DGGML_NATIVE=OFF \
    -DGGML_BACKEND_DL=ON \
    -DGGML_CPU_ALL_VARIANTS=ON \
    -DGGML_VULKAN=ON \
    -DGGML_CCACHE=OFF \
    -DLLAMA_BUILD_IS_DEV=OFF \
    -DLLAMA_BUILD_NUMBER=%{llama_build_number} \
    -DLLAMA_BUILD_COMMIT=%{llama_build_commit} \
    -DLLAMA_BUILD_COMMON=ON \
    -DLLAMA_BUILD_TOOLS=ON \
    -DLLAMA_BUILD_SERVER=ON \
    -DLLAMA_BUILD_APP=ON \
    -DLLAMA_BUILD_EXAMPLES=OFF \
    -DLLAMA_BUILD_TESTS=OFF \
    -DLLAMA_TESTS_INSTALL=OFF \
    -DLLAMA_BUILD_UI=OFF \
    -DLLAMA_USE_PREBUILT_UI=OFF \
    -DLLAMA_OPENSSL=ON
%cmake_build

%install
%cmake_install
# This is an application package, not a public ggml/llama development SDK.
rm -rf %{buildroot}%{_includedir} \
       %{buildroot}%{privlibdir}/cmake \
       %{buildroot}%{privlibdir}/pkgconfig
# Real unversioned libraries (libllama-*-impl.so, backend modules, etc.) are
# runtime files; remove only development symlinks and static archives.
find %{buildroot}%{privlibdir} -type l -name '*.so' -delete
find %{buildroot}%{privlibdir} -type f -name '*.a' -delete

%check
# No GPU or model download is needed on COPR builders. Check the installed
# launchers and all ELF dependencies against the staged private libraries.
export LD_LIBRARY_PATH=%{buildroot}%{privlibdir}
%{buildroot}%{_bindir}/llama-cli --version
%{buildroot}%{_bindir}/llama-server --version
%{buildroot}%{_bindir}/llama-server --help > /dev/null
test -s %{buildroot}%{privlibdir}/libggml-vulkan.so
%{python3} - %{buildroot} %{privlibdir} <<'PY'
from pathlib import Path
import subprocess
import sys

root = Path(sys.argv[1])
for directory in (root / 'usr/bin', root / sys.argv[2].lstrip('/')):
    for path in sorted(directory.iterdir()):
        if not path.is_file() or path.is_symlink():
            continue
        with path.open('rb') as file:
            if file.read(4) != b'\x7fELF':
                continue
        result = subprocess.run(['ldd', str(path)], capture_output=True, text=True, check=True)
        if 'not found' in result.stdout:
            raise RuntimeError(f'{path}:\n{result.stdout}')
print('Passed: installed launchers, Vulkan module and shared library dependencies')
PY

%files
%license LICENSE LICENSES.bundled BUNDLED-UI-PACKAGES.json
%doc README.md
%{_bindir}/llama
%{_bindir}/llama-*
%dir %{privlibdir}
%{privlibdir}/lib*.so*

%changelog

* Fri Jan 01 2027 vitrasti <vitrasti@protonmail.com> - 1.3.0-1
- Update to 1.3.0 (b13865, ggml v1.4.0)
- New models include Aion Instruct, Quark, NemoChonk, GLM-5.4, and MiniCPM-o 5.5
- Disk-backed MoE cache, service-backed llama serve, dedicated BPE pre-tokenizer
- Update pinned UI asset sha256 checksum

* Wed Dec 16 2026 vitrasti <vitrasti@protonmail.com> - 1.2.0-1
- Update to 1.2.0 (b13368, ggml v1.3.0)
- Update pinned UI asset sha256 checksum

* Sun Dec 06 2026 vitrasti <vitrasti@protonmail.com> - 1.1.1-1
- Update to 1.1.1
- New models: Qwen4-35B-A3B, Amazon Ergo 1.1T MoE, MiniCPM5, Apertus v1.5
- Background tasks for the shell tool in llama-server; ggml v1.2.0
- Update build number and commit to match upstream release tag b12977
- Update the matching b12977 Web UI asset and pinned sha256 checksum

* Mon Nov 30 2026 vitrasti <vitrasti@protonmail.com> - 1.1.0-3
- npm ci: use --legacy-peer-deps; the 1.1.0 lock file fails npm 10's
  sync check (optional @sveltejs/kit peer of runed re-resolves to 2.70.4)

* Mon Nov 30 2026 vitrasti <vitrasti@protonmail.com> - 1.1.0-2
- The Web UI moved from tools/ui to ui/apps/chat in 1.1.0; embed the
  official UI asset and collect license notices from the new location

* Sun Nov 29 2026 vitrasti <vitrasti@protonmail.com> - 1.1.0-1
- Update to 1.1.0
- Update build number and commit to match upstream release tag b12774
- Update the matching b12774 Web UI asset and pinned sha256 checksum

* Mon Nov 16 2026 vitrasti <vitrasti@protonmail.com> - 1.0.0-1
- Update to 1.0.0
- Update build number and commit to match upstream release tag b12359
- Update the matching b12359 Web UI asset and pinned sha256 checksum
- Redesigned server UI, /v1/audio/speech, OCP FP8 KV cache, llama.h cleanup

* Fri Nov 06 2026 vitrasti <vitrasti@protonmail.com> - 0.9.0-1
- Update to 0.9.0
- Update build number and commit to match upstream release tag
- Update the matching b12110 Web UI asset and pinned sha256 checksum

* Wed Oct 28 2026 vitrasti <vitrasti@protonmail.com> - 0.8.0-2
- Embed the official b11960 Web UI instead of running vite on COPR
- The vite client build exceeds the 2048 MiB builder limit

* Wed Oct 28 2026 vitrasti <vitrasti@protonmail.com> - 0.8.0-1
- Update to 0.8.0
- Update build number and commit to match upstream release tag

* Fri Oct 16 2026 vitrasti <vitrasti@protonmail.com> - 0.7.0-1
- Update to 0.7.0
- Update build number and commit to match upstream release tag

* Tue Oct 06 2026 vitrasti <vitrasti@protonmail.com> - 0.6.0-2
- Use CI mode to avoid the Web UI asset generator crash in COPR builds

* Tue Oct 06 2026 vitrasti <vitrasti@protonmail.com> - 0.6.0-1
- Initial source build with Vulkan, Intel Mesa drivers and portable CPU backends
- Include llama-server with the embedded Web UI from locked upstream sources
- Install private runtime libraries under /usr for Fedora CoreOS and bootc
