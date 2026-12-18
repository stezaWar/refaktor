#!/usr/bin/env bash
# Установка хука: bash scripts/install-hooks.sh
set -e
cp scripts/pre-commit .git/hooks/pre-commit
chmod +x .git/hooks/pre-commit
echo "Hook installed: .git/hooks/pre-commit"
