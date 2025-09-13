# scripts/flow_helpers.sh
# shellcheck shell=bash
# Requirements: bash >= 3, plus one of: md5sum | md5 | openssl
# Timestamp sources (order): $EPOCHREALTIME (Bash >=5) → gdate → GNU date +%s%3N → seconds*1000
# Uses LOG_FILE (default ./file.log) and DELAY_SECONDS (e.g., 0.010) from env if set.

export LC_ALL=C

: "${LOG_FILE:=./file.log}"

epoch_ms() {
  # 1) Bash >=5: EPOCHREALTIME="secs.usecs"
  if [[ -n "${EPOCHREALTIME-}" ]]; then
    local s=${EPOCHREALTIME%.*} us=${EPOCHREALTIME#*.}
    printf '%d\n' "$(( 10#$s*1000 + 10#${us:0:3} ))"
    return
  fi
  # 2) coreutils gdate (macOS via coreutils)
  if command -v gdate >/dev/null 2>&1; then
    gdate +%s%3N
    return
  fi
  # 3) GNU date with %3N (verify 13 digits; BSD date won't match)
  local out
  if out="$(date +%s%3N 2>/dev/null)" && [[ "$out" =~ ^[0-9]{13}$ ]]; then
    printf '%s\n' "$out"
    return
  fi
  # 4) Fallback: seconds*1000
  printf '%d\n' "$(( 10#$(date +%s) * 1000 ))"
}

md5hex() {
  # echo hex digest (lower/upper depends on tool; callers slice & compare case-insensitively)
  if command -v md5sum >/dev/null 2>&1; then
    printf '%s' "$1" | md5sum | cut -d' ' -f1
  elif command -v md5 >/dev/null 2>&1 && md5 -q </dev/null >/dev/null 2>&1; then
    printf '%s' "$1" | md5 -q
  elif command -v openssl >/dev/null 2>&1; then
    printf '%s' "$1" | openssl md5 | sed 's/.* //'
  else
    echo "flow: FAIL — no md5sum/md5/openssl available" >&2
    return 2
  fi
}

lcg16_next() {
  # 16-bit LCG: (25173*x + 13849) mod 2^16
  local x=$1
  printf '%d\n' $(( (25173 * (10#$x) + 13849) & 0xFFFF ))
}

flow_start() {
  set -euo pipefail
  local rand_seed ts next_int hash6
  rand_seed=$RANDOM

  # 1) write seed only (no blank line)
  printf '%s\n' "$rand_seed" > "$LOG_FILE"

  # 2) timestamp BEFORE wait
  ts=$(epoch_ms)

  # 3) next integer (LCG16)
  next_int=$(lcg16_next "$rand_seed")

  # 4) hash6 = md5("${next}:${ts}")[:6]
  hash6=$(md5hex "${next_int}:${ts}") || exit 2
  hash6=${hash6:0:6}

  # 5) append marker
  printf '%s: start-workflow -- %s\n' "$hash6" "$ts" >> "$LOG_FILE"
  printf '%s: start-workflow -- %s\n' "$hash6" "$ts"

  # 6) wait
  sleep "${DELAY_SECONDS:-0.010}"

  # 7) append next integer
  printf '%s\n' "$next_int" >> "$LOG_FILE"
}

flow_next() {
  set -euo pipefail
  local state ts next_int hash6

  [[ -f "$LOG_FILE" ]] || { echo "Missing $LOG_FILE. Run start first." >&2; return 1; }

  state=$(tail -n 1 "$LOG_FILE"); state=${state%$'\r'}
  [[ "$state" =~ ^[0-9]+$ ]] || { echo "Last line not numeric: '$state'" >&2; return 1; }

  # 1) timestamp BEFORE wait
  ts=$(epoch_ms)

  # 2) next integer
  next_int=$(lcg16_next "$state")

  # 3) hash6 = md5("${next}:${ts}")[:6]
  hash6=$(md5hex "${next_int}:${ts}") || return 2
  hash6=${hash6:0:6}

  # 4) append marker
  printf '%s: next-workflow -- %s\n' "$hash6" "$ts" >> "$LOG_FILE"
  printf '%s: next-workflow -- %s\n' "$hash6" "$ts"

  # 5) wait
  sleep "${DELAY_SECONDS:-0.010}"

  # 6) append next integer
  printf '%s\n' "$next_int" >> "$LOG_FILE"
}

flow_check() {
  set -euo pipefail
  local -a L=()
  local line ok=0 fail=0 i n seed

  [[ -f "$LOG_FILE" ]] || { echo "flow-check: FAIL — $LOG_FILE not found"; return 2; }

  # portable read; strip CR if present
  while IFS= read -r line; do line=${line%$'\r'}; L+=("$line"); done < "$LOG_FILE"
  (( ${#L[@]} > 0 )) || { echo "flow-check: FAIL — $LOG_FILE is empty"; return 2; }

  seed=${L[0]}
  [[ "$seed" =~ ^[0-9]+$ ]] || { echo "flow-check: FAIL — first line not numeric"; return 2; }

  i=1; n=${#L[@]}
  while (( i < n )); do
    line=${L[i]}
    if [[ "$line" =~ ^([0-9a-fA-F]{6}):[[:space:]]+(start-workflow|next-workflow)[[:space:]]+--[[:space:]]+([0-9]+)$ ]]; then
      local hash6 ts next_line next_int full calc calc_lc hash_lc
      hash6=${BASH_REMATCH[1]}
      ts=${BASH_REMATCH[3]}
      if (( i+1 >= n )); then
        printf 'flow-check: FAIL — missing next_integer after line %d\n' $((i+1))
        ((fail++))
        break
      fi
      next_line=${L[i+1]}
      if [[ ! "$next_line" =~ ^[0-9]+$ ]]; then
        printf 'flow-check: FAIL — next_integer not numeric at line %d: %q\n' $((i+2)) "$next_line"
        ((fail++)); i=$((i+2)); continue
      fi
      next_int=$next_line
      full=$(md5hex "${next_int}:${ts}") || { ((fail++)); i=$((i+2)); continue; }
      calc=${full:0:6}
      calc_lc=$(printf '%s' "$calc"  | tr '[:upper:]' '[:lower:]')
      hash_lc=$(printf '%s' "$hash6" | tr '[:upper:]' '[:lower:]')
      if [[ "$calc_lc" == "$hash_lc" ]]; then
        ((ok++))
      else
        printf 'flow-check: FAIL — hash mismatch at line %d: file=%s calc=%s ts=%s next=%s\n' $((i+1)) "$hash6" "$calc" "$ts" "$next_int"
        ((fail++))
      fi
      i=$((i+2))
    else
      i=$((i+1))   # tolerant to stray lines
    fi
  done

  if (( fail > 0 )); then
    printf 'flow-check: FAIL — %d mismatch(es); verified %d hash line(s) OK.\n' "$fail" "$ok"
    return 2
  else
    printf 'flow-check: OK — verified %d hash line(s).\n' "$ok"
    return 0
  fi
}

