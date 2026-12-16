#!/usr/bin/env bash
# Build Debian and RPM installers from a PyInstaller one-file binary.
#
# Usage: build_packages.sh <version> <pyinstaller-binary> <output-dir>
#
# Set SKIP_RPM=1 to build only the .deb (useful on machines without rpmbuild).
set -euo pipefail

if [ "$#" -ne 3 ]; then
  echo "usage: $0 <version> <pyinstaller-binary> <output-dir>" >&2
  exit 2
fi

version=$1
binary=$2
outdir=$3
repo_root=$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)
workdir=$(mktemp -d)
trap 'rm -rf "$workdir"' EXIT

mkdir -p "$outdir"
architecture=$(dpkg --print-architecture)

# --- Debian package ---------------------------------------------------------
debroot="$workdir/deb"
install -Dm755 "$binary" "$debroot/usr/bin/text-transformer"
install -Dm644 "$repo_root/packaging/linux/text-transformer.desktop" \
  "$debroot/usr/share/applications/text-transformer.desktop"
install -Dm644 "$repo_root/packaging/linux/text-transformer.png" \
  "$debroot/usr/share/icons/hicolor/256x256/apps/text-transformer.png"

mkdir -p "$debroot/DEBIAN"
installed_size=$(du -sk "$debroot" | cut -f1)
cat > "$debroot/DEBIAN/control" <<EOF
Package: text-transformer
Version: $version
Section: utils
Priority: optional
Architecture: $architecture
Maintainer: Pavlenko Evgeniy <pavlenkoevgeniy85@gmail.com>
Installed-Size: $installed_size
Depends: libc6
Description: Desktop application for transforming text case
 Text Transformer Pro converts text between uppercase, lowercase,
 capitalize, and title case. It is a self-contained PyInstaller build.
EOF
chmod 0644 "$debroot/DEBIAN/control"
dpkg-deb --build --root-owner-group "$debroot" \
  "$outdir/TextTransformer-$version-linux-$architecture.deb"

if [ "${SKIP_RPM:-0}" = "1" ]; then
  echo "SKIP_RPM=1: not building the RPM package."
  ls -1 "$outdir"
  exit 0
fi

# --- RPM package ------------------------------------------------------------
topdir="$workdir/rpm"
mkdir -p "$topdir/BUILD" "$topdir/RPMS" "$topdir/SOURCES" \
  "$topdir/SPECS" "$topdir/SRPMS"
cp "$binary" "$topdir/SOURCES/TextTransformer"
cp "$repo_root/packaging/linux/text-transformer.desktop" "$topdir/SOURCES/"
cp "$repo_root/packaging/linux/text-transformer.png" "$topdir/SOURCES/"
sed "s/@VERSION@/$version/g" "$repo_root/packaging/linux/text-transformer.spec" \
  > "$topdir/SPECS/text-transformer.spec"
rpmbuild --define "_topdir $topdir" -bb "$topdir/SPECS/text-transformer.spec"

rpm_path=$(find "$topdir/RPMS" -name '*.rpm' -print -quit)
cp "$rpm_path" "$outdir/TextTransformer-$version-linux-$(uname -m).rpm"

echo "Packages written to $outdir:"
ls -1 "$outdir"
