#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
root=$PWD
v=$(cat VERSION)
[[ $v =~ ^[0-9]+\.[0-9]+\.[0-9]+$ ]] || exit 2
if [[ -n ${RELEASE_TAG:-} && $RELEASE_TAG != "v$v" ]]; then
  echo "Tag does not match VERSION" >&2
  exit 1
fi
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
cp installer/* LICENSE LICENSE-MFG NOTICE.md "$tmp/"
cd "$tmp"
CC=${CC:-x86_64-w64-mingw32-gcc-posix} sh build-helper.sh
digest=$(sha256sum TRS22Owner.dll | cut -d' ' -f1)
echo "TRS22Owner.dll $digest"
sed -i "s/@HELPER@/$digest/" Trainz.py
sed -i "s/@VERSION@/$v/" BACA-DULU.txt
python3 -m py_compile Trainz.py manage.py
makensis -V2 "-DVERSION=$v" setup.nsi
exe="Trainz22-DLSS-FG-Enabler-v$v.exe"
"${SEVENZIP:-7z}" x -y -otest "$exe" >/dev/null
for f in Trainz.py manage.py TRS22Owner.dll TRS22Owner.c Jalankan.cmd BACA-DULU.txt LICENSE LICENSE-MFG NOTICE.md; do
  cmp "$f" "test/\$PLUGINSDIR/$f"
done
if [[ -n ${MFG_ARCHIVE:-} ]]; then
  cp "$MFG_ARCHIVE" mfg.zip
else
  curl --fail --location --retry 3 --proto '=https' --max-time 180 -o mfg.zip https://github.com/dashdogy/MFG-Unlocker/releases/download/v1.8.2/MFGUnlocker-v1.8.2.zip
fi
python3 "$root/tests/smoke.py" 'test/$PLUGINSDIR' mfg.zip
mkdir -p "$root/dist"
cp "$exe" "$root/dist/"
cd "$root/dist"
sha256sum "$exe" > SHA256SUMS.txt
sha256sum -c SHA256SUMS.txt
