#!/bin/sh
# Record a static, read-only inventory of a supplied APK. Never installs or
# launches it. Usage: apk_inventory.sh TARGET.apk OUTDIR
set -eu
if [ "$#" -ne 2 ]; then
  echo "usage: $0 TARGET.apk OUTDIR" >&2
  exit 2
fi
apk=$1
out=$2
[ -f "$apk" ] || { echo "not a file: $apk" >&2; exit 2; }
mkdir -p "$out"
sha256sum "$apk" > "$out/sha256.txt" 2>/dev/null || shasum -a 256 "$apk" > "$out/sha256.txt"
unzip -l "$apk" > "$out/zip-list.txt"
if command -v apkanalyzer >/dev/null 2>&1; then
  apkanalyzer apk summary "$apk" > "$out/apk-summary.txt" 2>&1 || true
  apkanalyzer manifest print "$apk" > "$out/manifest.xml" 2>&1 || true
fi
if command -v aapt2 >/dev/null 2>&1; then
  aapt2 dump badging "$apk" > "$out/badging.txt" 2>&1 || true
fi
# Search member names only; do not extract or print binary payloads.
grep -Ei 'fileprovider|\.pkpass|passkit|wallet|barcode|qr|pdf|print|share|export|deep|intent' \
  "$out/zip-list.txt" > "$out/interesting-members.txt" 2>/dev/null || true
if command -v jadx >/dev/null 2>&1; then
  mkdir -p "$out/jadx"
  jadx --quiet --no-res --output-dir "$out/jadx" "$apk" >/dev/null 2>&1 || true
  # Redact likely secrets before a human reads the source tree.
  grep -RIlE 'BEGIN (RSA|EC|OPENSSH) PRIVATE KEY|client_secret|access_token|bearer ' \
    "$out/jadx" 2>/dev/null | sed 's#^#NEEDS_REDACTION #' > "$out/redaction-candidates.txt" || true
fi
echo "inventory written to $out"
echo "Review redaction-candidates.txt before sharing any source excerpt."
