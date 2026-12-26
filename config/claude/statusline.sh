#!/usr/bin/env bash
# Wana Dune Dark statusline for Claude Code.
# Reads the statusline JSON on stdin and prints one line:
#   pwd  git-branch[*]  model·effort  context bar pct  5h/7d limits | session cost
# Every field is optional: a missing value drops its segment instead of failing.
set -u

input=$(cat)
command -v jq >/dev/null 2>&1 || {
  printf '%s' "${PWD/#$HOME/~}"
  exit 0
}

# One jq pass; fields joined by the unit separator so empty values survive.
IFS=$'\x1f' read -r cwd model effort ctx_pct ctx_size five seven cost < <(
  jq -r '[
    (.workspace.current_dir // .cwd // ""),
    (.model.display_name // .model.id // ""),
    ((.effort.level? // .effort? // .model.effort? // .reasoning_effort? // "") | tostring),
    ((.context_window.used_percentage? // "") | tostring),
    ((.context_window.context_window_size? // "") | tostring),
    ((.rate_limits.five_hour.used_percentage? // "") | tostring),
    ((.rate_limits.seven_day.used_percentage? // .rate_limits.weekly.used_percentage? // "") | tostring),
    ((.cost.total_cost_usd? // "") | tostring)
  ] | map(if . == "null" then "" else . end) | join("\u001f")' <<<"$input" 2>/dev/null
)

# Wana Dune Dark tokens (truecolor).
fg() { printf '\033[38;2;%d;%d;%dm' "0x${1:0:2}" "0x${1:2:2}" "0x${1:4:2}"; }
BOLD=$'\033[1m'
RESET=$'\033[0m'
BLUE=$(fg 80b1da)
PURPLE=$(fg b497cb)
CYAN=$(fg 75c0c0)
ORANGE=$(fg f29e5b)
GREEN=$(fg 98be84)
YELLOW=$(fg e8c270)
RED=$(fg e47d6d)
MUTED=$(fg 9aacaa)
FAINT=$(fg 798a8a)

# Green below 50%, yellow below 80%, red from 80%.
level_color() {
  local n=${1%.*}
  [[ $n =~ ^[0-9]+$ ]] || n=0
  if ((n >= 80)); then printf '%s' "$RED"
  elif ((n >= 50)); then printf '%s' "$YELLOW"
  else printf '%s' "$GREEN"; fi
}

segments=()

[[ -n $cwd ]] || cwd=$PWD
segments+=("${BOLD}${BLUE}${cwd/#$HOME/~}${RESET}")

if branch=$(git -C "$cwd" symbolic-ref --short -q HEAD 2>/dev/null ||
  git -C "$cwd" rev-parse --short HEAD 2>/dev/null); then
  dirty=""
  if [[ -n $(git -C "$cwd" status --porcelain --untracked-files=no 2>/dev/null | head -n1) ]]; then
    dirty="${CYAN}*"
  fi
  segments+=("${PURPLE} ${branch}${dirty}${RESET}")
fi

if [[ -n $model ]]; then
  m="${ORANGE}${model}"
  [[ -n $effort ]] && m+="${FAINT}·${ORANGE}${effort}"
  segments+=("${m}${RESET}")
fi

if [[ -n $ctx_pct ]]; then
  pct=${ctx_pct%.*}
  [[ $pct =~ ^[0-9]+$ ]] || pct=0
  ((pct > 100)) && pct=100
  filled=$((pct / 10))
  done_bar="" todo_bar=""
  for ((i = 0; i < 10; i++)); do
    if ((i < filled)); then done_bar+="━"; else todo_bar+="─"; fi
  done
  c=$(level_color "$pct")
  ctx="${c}${done_bar}${FAINT}${todo_bar}${RESET} ${c}${pct}%${RESET}"
  if [[ $ctx_size =~ ^[0-9]+$ ]] && ((ctx_size > 0)); then
    if ((ctx_size >= 1000000 && ctx_size % 1000000 == 0)); then
      ctx+="${MUTED}/$((ctx_size / 1000000))M${RESET}"
    else
      ctx+="${MUTED}/$((ctx_size / 1000))k${RESET}"
    fi
  fi
  segments+=("$ctx")
fi

if [[ -n $five || -n $seven ]]; then
  lim=""
  [[ -n $five ]] && lim+="$(level_color "$five")5h ${five%.*}%${RESET}"
  [[ -n $five && -n $seven ]] && lim+=" "
  [[ -n $seven ]] && lim+="$(level_color "$seven")7d ${seven%.*}%${RESET}"
  segments+=("$lim")
elif [[ -n $cost ]]; then
  segments+=("${MUTED}\$$(printf '%.2f' "$cost" 2>/dev/null || printf '%s' "$cost")${RESET}")
fi

sep=" ${FAINT}│${RESET} "
out=""
for s in "${segments[@]}"; do
  [[ -n $out ]] && out+="$sep"
  out+="$s"
done
printf '%s' "$out"
