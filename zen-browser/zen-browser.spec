%global             full_name zen-browser
%global             application_name zen
%global             debug_package %{nil}

Name:               zen-browser
Version:            1.28b
Release:            1%{?dist}
Summary:            Zen Browser

# Install under /usr/lib (not /opt) so the package layers cleanly on
# rpm-ostree/immutable Fedora, where /opt is typically a symlink to /var/opt.
%global instdir %{_prefix}/lib/%{application_name}

# Bundled browser runtime + native libs must not become system Provides/Requires.
%global __provides_exclude_from ^%{instdir}/.*$
%global __requires_exclude_from ^%{instdir}/.*$

License:            MPLv2.0
URL:                https://github.com/zen-browser/desktop

Source0:            https://github.com/zen-browser/desktop/releases/download/%{version}/zen.linux-x86_64.tar.xz
Source1:            %{full_name}.desktop
Source2:            policies.json
Source3:            %{full_name}

ExclusiveArch:      x86_64

BuildRequires:      patchelf

Recommends:         (plasma-browser-integration if plasma-workspace)
Recommends:         (gnome-browser-connector if gnome-shell)

Requires(post):     gtk-update-icon-cache

%description
Zen Browser is a fork of Firefox that aims to improve the browsing experience
by focusing on a simple, performant, private and beautifully designed browser.

%prep
%setup -q -n %{application_name}

%install
%__rm -rf %{buildroot}

%__install -d %{buildroot}{%{instdir},%{_bindir},%{_datadir}/applications,%{_datadir}/icons/hicolor/128x128/apps,%{_datadir}/icons/hicolor/64x64/apps,%{_datadir}/icons/hicolor/48x48/apps,%{_datadir}/icons/hicolor/32x32/apps,%{_datadir}/icons/hicolor/16x16/apps}

%__cp -r * %{buildroot}%{instdir}

%__install -D -m 0644 %{SOURCE1} -t %{buildroot}%{_datadir}/applications
%__install -D -m 0444 %{SOURCE2} -t %{buildroot}%{instdir}/distribution
%__install -D -m 0755 %{SOURCE3} -t %{buildroot}%{_bindir}

patchelf --set-rpath '$ORIGIN' %{buildroot}%{instdir}/libonnxruntime.so

%__ln_s %{instdir}/browser/chrome/icons/default/default128.png %{buildroot}%{_datadir}/icons/hicolor/128x128/apps/%{full_name}.png
%__ln_s %{instdir}/browser/chrome/icons/default/default64.png  %{buildroot}%{_datadir}/icons/hicolor/64x64/apps/%{full_name}.png
%__ln_s %{instdir}/browser/chrome/icons/default/default48.png  %{buildroot}%{_datadir}/icons/hicolor/48x48/apps/%{full_name}.png
%__ln_s %{instdir}/browser/chrome/icons/default/default32.png  %{buildroot}%{_datadir}/icons/hicolor/32x32/apps/%{full_name}.png
%__ln_s %{instdir}/browser/chrome/icons/default/default16.png  %{buildroot}%{_datadir}/icons/hicolor/16x16/apps/%{full_name}.png

%post
gtk-update-icon-cache -f -t %{_datadir}/icons/hicolor

%files
%{_datadir}/applications/%{full_name}.desktop
%{_datadir}/icons/hicolor/*/apps/%{full_name}.png
%{_bindir}/%{full_name}
%{instdir}/

%changelog

* Wed Dec 30 2026 vitrasti <vitrasti@protonmail.com> - 1.28b-1
- Update to 1.28b (Firefox 162.0.2)
- DRM-protected content plays
- Boosts can run local JavaScript; those Boosts cannot be shared or exported

* Sat Dec 19 2026 vitrasti <vitrasti@protonmail.com> - 1.27.1b-1
- Update to 1.27.1b (Firefox 162.0.1, MFSA 2026-142)
- Integrations, address-bar site search, split views in Essentials

* Wed Dec 16 2026 vitrasti <vitrasti@protonmail.com> - 1.26b-1
- Update to 1.26b (Firefox 162.0, MFSA 2026-136)

* Sun Dec 06 2026 vitrasti <vitrasti@protonmail.com> - 1.25.1b-1
- Update to 1.25.1b (Firefox 161.0.1)
- Ctrl+, shortcut to open settings on Windows and Linux
- Fix address bar clipping on Wayland and KDE Plasma memory leak

* Thu Dec 03 2026 vitrasti <vitrasti@protonmail.com> - 1.25b-1
- Update to 1.25b
- Firefox 161.0 and MFSA2026-131
- Little Zen windows, dedicated settings, and Alt-click split views
- Improve session recovery and fix sidebar freezes and memory leaks

* Wed Nov 18 2026 vitrasti <vitrasti@protonmail.com> - 1.24.3b-1
- Update to 1.24.3b
- Firefox 160.0.1 and MFSA2026-130
- Fix boost tinting, window leaks, and split-view tabs being unloaded

* Mon Nov 16 2026 vitrasti <vitrasti@protonmail.com> - 1.24.2b-1
- Update to 1.24.2b
- Firefox 160.0 and MFSA2026-125; PiP playback speed; MKV with FLAC/MP3/PCM

* Tue Nov 10 2026 vitrasti <vitrasti@protonmail.com> - 1.24.1b-1
- Update to 1.24.1b

* Mon Nov 02 2026 vitrasti <vitrasti@protonmail.com> - 1.24b-1
- Update to 1.24b

* Thu Oct 22 2026 vitrasti <vitrasti@protonmail.com> - 1.23.4b-1
- Update to 1.23.4b

* Mon Oct 19 2026 vitrasti <vitrasti@protonmail.com> - 1.23.3b-1
- Update to 1.23.3b

* Sun Oct 11 2026 vitrasti <vitrasti@protonmail.com> - 1.23.2b-1
- Update to 1.23.2b

* Wed Oct 07 2026 vitrasti <vitrasti@protonmail.com> - 1.23.1b-1
- Update to 1.23.1b

* Tue Oct 06 2026 vitrasti <vitrasti@protonmail.com> - 1.23b-1
- Update to 1.23b

* Wed Sep 23 2026 vitrasti <vitrasti@protonmail.com> - 1.22.3b-1
- Update to 1.22.3b

* Sun Sep 07 2026 vitrasti <vitrasti@protonmail.com> - 1.22b-1
- Update to 1.22b

* Sun Aug 16 2026 vitrasti <vitrasti@protonmail.com> - 1.21.14b-1
- Update to 1.21.14b

* Sat Aug 08 2026 vitrasti <vitrasti@protonmail.com> - 1.21.10b-2
- Install browser to /usr/lib/zen instead of /opt for rpm-ostree compatibility

* Mon Aug 03 2026 vitrasti <vitrasti@protonmail.com> - 1.21.10b-1
- Initial x86_64 package
