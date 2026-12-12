#!/usr/bin/env bash
set -euo pipefail

# Antigravity 公開技能裝備書 — macOS / Linux 自選安裝腳本（零個人資料版）
# 用法：
#   互動模式：curl -fsSL https://raw.githubusercontent.com/diberchi/antigravity-skillbook/main/install.sh | bash
#   指定技能：curl -fsSL https://raw.githubusercontent.com/diberchi/antigravity-skillbook/main/install.sh | bash -s -- docx pdf es-math-exam
#   全部安裝：curl -fsSL https://raw.githubusercontent.com/diberchi/antigravity-skillbook/main/install.sh | bash -s -- ALL

REPO_URL="https://github.com/diberchi/antigravity-skillbook.git"
TARGET_DIR="${SKILL_TARGET_DIR:-$HOME/.gemini/skills}"

echo ""
echo "============================================================"
echo "   Antigravity 公開技能裝備書 — 自選安裝精靈 (macOS / Linux)"
echo "============================================================"
echo " [安裝前說明]"
echo "  1. 本套件僅包含公開工具技能（純 SKILL.md 與公開腳本）。"
echo "  2. 完全不含任何個人資料、帳號密碼、API Key 或私有設定。"
echo "  3. 技能將安裝至：$TARGET_DIR"
echo ""

if ! command -v git >/dev/null 2>&1; then
  echo "[錯誤] 找不到 git，請先安裝 Git 後再執行。"
  exit 1
fi

BUNDLE_1="es-math-exam es-math-context-questions es-math-geometry exam-assessment-expert special-ed-udl-assistant teaching-minigames edu_3d_game_workflow fangfang-nature fangfang-prompt-card taiwanese-rt-language school-comic-assistant school-counseling-parent-comm school-media-visual-designer taiwan-school-admin-docs"
BUNDLE_2="docx xlsx pptx pdf genoffice ppt-master revealjs infographic-builder speak-human-tw deep-research deep-research-explainer"
BUNDLE_3="claude-video-specs ai-voiceover-video video-autopilot video-director talking-head-fx moneyprinterturbo-video srt-whiteboard-animation taiwanese-nostalgia-video shanshiba-drama rap-battle blender-previs youtube-thumbnail-beautifier yt-dlp watch"
BUNDLE_4="impeccable ui-ux-pro-max agent-browser web-clone threejs gsap-core gsap-scrolltrigger landing-page-design diagnosing-bugs netlify-deploy"

INSTALL_ALL=false
SELECTED=()

if [ $# -eq 0 ]; then
  echo "請選擇您要安裝的技能組合（輸入編號）："
  echo "  [1] 教師教學與出題包 (14 項)"
  echo "  [2] 文件、簡報與寫作效率包 (11 項)"
  echo "  [3] 影音、動畫與配音創作包 (14 項)"
  echo "  [4] 網頁設計與開發工具包 (10 項)"
  echo "  [5] 全部公開技能（130 項完整安裝）"
  echo "  [6] 自行輸入技能名稱（以空白分隔，例如：docx pdf es-math-exam）"
  echo "  [0] 取消安裝"
  echo ""
  read -r -p "請輸入選項 [0-6]（可多選組合如 1,2）：" CHOICE </dev/tty

  if [ -z "$CHOICE" ] || [ "$CHOICE" = "0" ]; then
    echo "已取消安裝。"
    exit 0
  elif [ "$CHOICE" = "5" ]; then
    INSTALL_ALL=true
  elif [ "$CHOICE" = "6" ]; then
    read -r -p "請輸入技能名稱（以空白分隔）：" CUSTOM </dev/tty
    for s in $CUSTOM; do SELECTED+=("$s"); done
  else
    IFS=',' read -ra PICKS <<< "$CHOICE"
    for p in "${PICKS[@]}"; do
      p=$(echo "$p" | xargs)
      case "$p" in
        1) for s in $BUNDLE_1; do SELECTED+=("$s"); done ;;
        2) for s in $BUNDLE_2; do SELECTED+=("$s"); done ;;
        3) for s in $BUNDLE_3; do SELECTED+=("$s"); done ;;
        4) for s in $BUNDLE_4; do SELECTED+=("$s"); done ;;
      esac
    done
  fi
elif [ "$1" = "ALL" ] || [ "$1" = "all" ]; then
  INSTALL_ALL=true
else
  for arg in "$@"; do
    IFS=',' read -ra PARTS <<< "$arg"
    for s in "${PARTS[@]}"; do
      s=$(echo "$s" | xargs)
      [ -n "$s" ] && SELECTED+=("$s")
    done
  done
fi

if [ "$INSTALL_ALL" = false ] && [ ${#SELECTED[@]} -eq 0 ]; then
  echo "[提示] 未選擇任何有效技能，已結束。"
  exit 0
fi

TMP_DIR=$(mktemp -d)
trap 'rm -rf "$TMP_DIR"' EXIT

if [ "$INSTALL_ALL" = true ]; then
  echo "[1/2] 正在下載全部公開技能..."
  git clone --depth 1 --filter=blob:none --sparse "$REPO_URL" "$TMP_DIR/repo" >/dev/null 2>&1
  git -C "$TMP_DIR/repo" sparse-checkout set skills >/dev/null 2>&1
else
  echo "[1/2] 正在精準下載所選的 ${#SELECTED[@]} 項技能..."
  git clone --depth 1 --filter=blob:none --sparse "$REPO_URL" "$TMP_DIR/repo" >/dev/null 2>&1
  SPARSE_PATHS=()
  for s in "${SELECTED[@]}"; do
    SPARSE_PATHS+=("skills/$s")
  done
  git -C "$TMP_DIR/repo" sparse-checkout set "${SPARSE_PATHS[@]}" >/dev/null 2>&1
fi

if [ ! -d "$TMP_DIR/repo/skills" ]; then
  echo "[錯誤] 找不到對應的技能資料夾，請確認技能名稱是否正確。"
  exit 1
fi

echo "[2/2] 正在安裝至 $TARGET_DIR ..."
mkdir -p "$TARGET_DIR"
COUNT=0
for d in "$TMP_DIR/repo/skills"/*; do
  [ -d "$d" ] || continue
  NAME=$(basename "$d")
  rm -rf "$TARGET_DIR/$NAME"
  cp -R "$d" "$TARGET_DIR/$NAME"
  COUNT=$((COUNT + 1))
done

echo ""
echo "[成功] 已安裝 $COUNT 項技能至：$TARGET_DIR"
echo "請重新啟動或重新載入您的 Antigravity / AI 工具即可開始使用！"
