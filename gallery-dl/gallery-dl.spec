Name:           gallery-dl
Version:        1.32.23
Release:        1%{?dist}
License:        GPL-2.0-or-later
Summary:        Command-line program to download image galleries and collections
Url:            https://codeberg.org/mikf/gallery-dl
Source:         https://codeberg.org/mikf/%{name}/releases/download/v%{version}/gallery_dl-%{version}.tar.gz
BuildRequires:  pkgconfig(python3)
BuildRequires:  python3dist(pip)
BuildArch:      noarch
#To download videos
Recommends:     yt-dlp
#To convert videos. Not avaliabe for Fedora 35
%if 0%{?fedora} >= 36
Recommends:     ffmpeg
%endif

%description
gallery-dl is a command-line program to download image galleries and collections from several image hosting sites. It is a cross-platform tool with many configuration options and powerful filenaming capabilities.

%package        bash-completion
Summary:        Bash completion for %{name}
Group:          System/Shells
Requires:       bash-completion
Supplements:    packageand(%{name}:bash)
BuildArch:      noarch

%description    bash-completion
Bash command line completion support for %{name}.

%package        zsh-completion
Summary:        Zsh Completion for %{name}
Group:          System/Shells
Requires:       zsh
BuildRequires:  zsh
Supplements:    packageand(%{name}:zsh)
BuildArch:      noarch

%description zsh-completion
ZSH command line completion support for %{name}.

%package        fish-completion
Summary:        fish Completion for %{name}
Group:          System/Shells
Requires:       fish
BuildRequires:  fish
Supplements:    packageand(%{name}:fish)
BuildArch:      noarch

%description fish-completion
fish command line completion support for %{name}.

%prep
%autosetup -p1 -n gallery_dl-%{version}
%generate_buildrequires
%pyproject_buildrequires -r

%build
%pyproject_wheel

%install
%pyproject_install

%files
%doc README.rst CHANGELOG.md
%license LICENSE

%{_bindir}/%{name}
%{python3_sitelib}/gallery_dl/
%{python3_sitelib}/gallery_dl-%{version}.dist-info/
%{_mandir}/man1/%{name}.*
%{_mandir}/man5/%{name}.*
%files bash-completion
%{_datadir}/bash-completion/completions/%{name}

%files zsh-completion
%{_datadir}/zsh/site-functions/_%{name}

%files fish-completion
%{_datadir}/fish/vendor_completions.d/%{name}.fish


%changelog

* Tue Dec 22 2026 vitrasti <vitrasti@protonmail.com> - 1.32.23-1
- Update to 1.32.23
- New extractors: asurascans, eshuushuu, hentaidad, thehentai, xenforo xamvn.help
- Fixes for arena, civitai, flickr, instagram, and IMHentai

* Sun Dec 06 2026 vitrasti <vitrasti@protonmail.com> - 1.32.22-1
- Update to 1.32.22 (upstream development moved to Codeberg)
- Twitter bookmark folders, /USER/all results and search-threshold option
- New extractors: cgcosplay, porngifpic; path-subl path option

* Mon Nov 23 2026 vitrasti <vitrasti@protonmail.com> - 1.32.21-1
- Update to 1.32.21
- New extractors: fastpic, topfaps, picazor.one
- e621 new API layout, tiktok pagination, twitter retweet metadata fixes

* Mon Nov 16 2026 vitrasti <vitrasti@protonmail.com> - 1.32.20-1
- Update to 1.32.20
- New extractors: tw6, tistory, Twitter reposts/articles, onlyhaven DMs
- E621 mirrors: blep.art, hmofa.gallery, floofgens.net

* Mon Nov 02 2026 vitrasti <vitrasti@protonmail.com> - 1.32.19-1
- Update to 1.32.19

* Sun Oct 25 2026 vitrasti <vitrasti@protonmail.com> - 1.32.18-1
- Update to 1.32.18

* Mon Oct 19 2026 vitrasti <vitrasti@protonmail.com> - 1.32.17-1
- Update to 1.32.17

* Sun Oct 11 2026 vitrasti <vitrasti@protonmail.com> - 1.32.16-1
- Update to 1.32.16

* Sun Oct 04 2026 vitrasti <vitrasti@protonmail.com> - 1.32.15-1
- Update to 1.32.15

* Wed Sep 30 2026 vitrasti <vitrasti@protonmail.com> - 1.32.14-1
- Update to 1.32.14

* Wed Sep 23 2026 vitrasti <vitrasti@protonmail.com> - 1.32.13-1
- Update to 1.32.13

* Sun Sep 07 2026 vitrasti <vitrasti@protonmail.com> - 1.32.11-1
- Update to 1.32.11

* Mon Aug 17 2026 vitrasti <vitrasti@protonmail.com> - 1.32.9-1
- Initial release for personal copr repo.
