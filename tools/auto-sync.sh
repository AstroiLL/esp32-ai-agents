#!/usr/bin/env bash
# auto-sync.sh — Ежедневный коммит и пуш изменений в GitHub
# Запускается по крону в 3:30 ежедневно.
set -euo pipefail

REPO_DIR="$HOME/Sync/GPT/ESP32-AI-Agent"
BRANCH="main"
cd "$REPO_DIR"

# Проверка, есть ли изменения
if [ -z "$(git status --porcelain)" ]; then
    echo "[auto-sync] No changes to commit at $(date)"
    exit 0
fi

# Собираем статистику изменений
CHANGED_FILES=$(git status --porcelain | wc -l)
SUMMARY=$(git status --porcelain | head -5 | tr '\n' '; ')

# Добавляем всё, что не в .gitignore
git add -A

# Коммит с датой
git commit -m "auto-sync: $(date '+%Y-%m-%d %H:%M')

Автоматический коммит изменений за $(date '+%d.%m.%Y')
Файлов изменено: $CHANGED_FILES
$SUMMARY"

# Пуш
git push origin "$BRANCH" 2>&1

echo "[auto-sync] Synced $CHANGED_FILES file(s) at $(date)"
