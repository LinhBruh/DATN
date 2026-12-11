#!/usr/bin/env bash
# Chạy tự động khi mở phiên Claude Code (hook SessionStart). Output được đưa vào ngữ cảnh của Claude.
cd "$(dirname "$0")/.." || exit 0

echo "=== Đồng bộ đa máy · $(hostname) · $(date '+%Y-%m-%d %H:%M') ==="

if git rev-parse --is-inside-work-tree >/dev/null 2>&1; then
  branch=$(git branch --show-current)
  echo "Nhánh: ${branch:-?}"
  if git remote get-url origin >/dev/null 2>&1; then
    if timeout 8 git fetch -q origin 2>/dev/null; then
      upstream=$(git rev-parse --abbrev-ref --symbolic-full-name '@{u}' 2>/dev/null)
      if [ -n "$upstream" ]; then
        behind=$(git rev-list --count HEAD.."$upstream")
        ahead=$(git rev-list --count "$upstream"..HEAD)
        [ "$behind" -gt 0 ] && echo "⚠️  Máy này CHẬM hơn $upstream $behind commit → chạy /sync-start (git pull --ff-only) trước khi sửa code."
        [ "$ahead" -gt 0 ] && echo "ℹ️  Có $ahead commit chưa push."
        [ "$behind" -eq 0 ] && [ "$ahead" -eq 0 ] && echo "✓ Đã đồng bộ với $upstream."
      fi
    else
      echo "(Không fetch được remote – có thể đang offline.)"
    fi
  else
    echo "⚠️  Chưa có remote 'origin' – chưa đồng bộ được với máy khác."
  fi
  dirty=$(git status --porcelain | wc -l)
  [ "$dirty" -gt 0 ] && echo "ℹ️  Có $dirty file thay đổi chưa commit."
  echo "Commit gần nhất:"; git log --oneline -5 2>/dev/null | sed 's/^/  /'
else
  echo "⚠️  Thư mục chưa phải git repo."
fi

echo
echo "=== docs/handoff/HANDOFF.md ==="
sed -n '1,60p' docs/handoff/HANDOFF.md 2>/dev/null
