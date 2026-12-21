%global debug_package %{nil}
%undefine _package_note_file

Name: starship
Version: 1.28.1
Release: 1%{?dist}
Summary: Minimal, blazing-fast, and infinitely customizable prompt for any shell!

License: ISC
URL: https://github.com/starship/starship
Source0: %{url}/archive/v%{version}/%{name}-%{version}.tar.gz

BuildRequires: cargo >= 1.74
# cmake4 is only available on Fedora 44+ (cmake 4.x); F43 ships cmake 3.x
%if 0%{?fedora} >= 44
BuildRequires: cmake4
%else
BuildRequires: cmake
%endif
BuildRequires: gcc
BuildRequires: rust >= 1.74
BuildRequires: pkgconfig(openssl)
BuildRequires: pkgconfig(zlib)

%description
Minimal, blazing-fast, and infinitely customizable prompt for any shell!

%prep
%autosetup

%install
export CARGO_PROFILE_RELEASE_BUILD_OVERRIDE_OPT_LEVEL=3
%if 0%{?fedora} >= 44
export CMAKE=cmake4
%else
export CMAKE=cmake
%endif
RUSTFLAGS='-C strip=symbols' cargo install --root=%{buildroot}%{_prefix} --path=.
rm -f %{buildroot}%{_prefix}/.crates.toml \
    %{buildroot}%{_prefix}/.crates2.json

%files
%license LICENSE
%doc README.md CONTRIBUTING.md
%{_bindir}/%{name}

%changelog
* Mon Dec 21 2026 vitrasti <vitrasti@protonmail.com> - 1.28.1-1
- Update to 1.28.1
- SECURITY: fixes for GHSA-m9f3-8c77-j6v5 and GHSA-2jjw-h2m9-gg6v;
  isolate erlang/elixir probes, harden nimble parsing
- Replace yaml-rust2 with serde-saphyr; status and hostname conditional
  groups treat $symbol/$ssh_symbol as content

* Wed Dec 09 2026 vitrasti <vitrasti@protonmail.com> - 1.28.0
- Update to 1.28.0
- SECURITY: fixes for GHSA-pm3v-fg6w-qmc6, GHSA-r2hw-7cvg-2mf3 and
  GHSA-xx2g-fvcw-25r5
- Scaleway support; aws module shows when a credential server is in
  use; battery paused_symbol

* Mon Oct 19 2026 vitrasti <vitrasti@protonmail.com> - 1.27.0
- Update to 1.27.0

* Sun Aug 09 2026 vitrasti <vitrasti@protonmail.com> - 1.26.0
- Initial release for personal copr repo.
