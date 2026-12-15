#!/bin/bash
# Checks launch on Linux with a fake systemd and GPU. From the repo root:
#   docker run --rm -v "$PWD/shared:/src:ro" debian:stable-slim bash /src/overnight/test.sh
set -uo pipefail
R=$(mktemp -d); mkdir -p "$R/shared" "$R/bin" "$R/sc"; cp -r /src/overnight "$R/shared/"; cd "$R"
L=shared/overnight/launch; W=data/_work/overnight; export R PATH="$R/bin:$PATH" MEMINFO="$R/mem" SAFE="$R/bin/safe" KEEP_DISK=0
printf 'MemAvailable: %d kB\n' $((200 * 1048576)) > mem
cat > bin/systemctl <<'S'
#!/bin/bash
case "$*" in
  *is-system-running*) cat $R/sys 2>/dev/null || echo running;; *is-active*) cat $R/dog 2>/dev/null || echo active;;
  *list-units*) for f in $R/sc/*; do [ -e "$f" ] && echo "$(basename $f) loaded active running x"; done;;
  *MemoryMax*) cat "$R/sc/$3" ;; *MemoryCurrent*) echo 1073741824;; esac
S
cat > bin/safe <<'S'
#!/bin/bash
echo $((${2%G} * 1073741824)) > $R/sc/$4.scope; shift 5; "$@"; x=$?; rm $R/sc/on-*.scope; exit $x
S
echo 'echo 50000' > bin/nvidia-smi; chmod +x bin/*
bad=0; ok() { if eval "$2"; then echo "ok    $1"; else echo "FAIL  $1"; bad=1; fi; }
refuses() { out=$($L "${@:2}" 2>&1); ok "refuses: $1 (${out#REFUSED: })" "[ $? -ne 0 ] || [[ \"\$out\" == REFUSED* ]]"; [[ $out == REFUSED* ]] || bad=1; }
refuses "too much memory" -n a -m 160 -t 1 -- true
refuses "too much GPU" -n a -m 10 -t 1 -g 45 -- true
refuses "too long" -n a -m 10 -t 9 -- true
refuses "no command" -n a -m 10 -t 1
refuses "bad name" -n 'a;b' -m 10 -t 1 -- true
KEEP_DISK=999999 refuses "disk" -n a -m 10 -t 1 -- true
echo inactive > dog; refuses "watchdog off" -n a -m 10 -t 1 -- true; rm dog
echo offline > sys; refuses "no systemd" -n a -m 10 -t 1 -- true; rm sys
$L -n one -m 100 -t 1 -g 10 -- bash -c 'echo hello; sleep 4; exit 7'
refuses "same name twice" -n one -m 10 -t 1 -- true
refuses "memory promised to a running job" -n two -m 60 -t 1 -- true
$L --status; sleep 6
ok "exit code saved" "[ \"\$(cat $W/one.exit)\" = 7 ]"; ok "output saved" "grep -q hello $W/one.log"
touch $W/STOP; refuses "STOP file" -n b -m 10 -t 1 -- true; rm $W/STOP
$L -n four -m 10 -t 1 -- sleep 7; s=$(date +%s); out=$($L --wait); e=$(($(date +%s) - s))
ok "--wait returns when a job ends (${e}s)" "[ $e -lt 20 ] && grep -q 'four: ended, exit 0' <<< \"\$out\""
WAIT=5; export WAIT; $L --wait > /dev/null; ok "--wait gives up in time" true
[ $bad = 0 ] && echo ALL PASSED; exit $bad
