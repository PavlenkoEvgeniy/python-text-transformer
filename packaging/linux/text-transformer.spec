Name:           text-transformer
Version:        @VERSION@
Release:        1
Summary:        Desktop application for transforming text case
License:        Freeware
URL:            https://github.com/PavlenkoEvgeniy/python-text-transformer
BuildArch:      %{_arch}

# The PyInstaller one-file payload follows the ELF image; stripping it could
# damage the archive, so skip the post-install strip and byte-compile steps.
%global __os_install_post %{nil}

%description
Text Transformer Pro converts text between uppercase, lowercase, capitalize,
and title case. The application is a self-contained PyInstaller build.

%install
install -Dm755 %{_sourcedir}/TextTransformer %{buildroot}%{_bindir}/text-transformer
install -Dm644 %{_sourcedir}/text-transformer.desktop %{buildroot}%{_datadir}/applications/text-transformer.desktop
install -Dm644 %{_sourcedir}/text-transformer.png %{buildroot}%{_datadir}/icons/hicolor/256x256/apps/text-transformer.png

%files
%{_bindir}/text-transformer
%{_datadir}/applications/text-transformer.desktop
%{_datadir}/icons/hicolor/256x256/apps/text-transformer.png
