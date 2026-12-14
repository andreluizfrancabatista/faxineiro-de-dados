#!/bin/sh
# Faxineiro de Dados - roda todos os testes antes de cada commit.
# Instalação (uma vez):  ln -sf ../../tests/pre-commit.sh .git/hooks/pre-commit
set -e
cd "$(git rev-parse --show-toplevel)"
echo "pre-commit: testes do validador (pytest)..."
python3 -m pytest -q tests
echo "pre-commit: testes de JavaScript..."
node --test tests/js/*.test.js > /dev/null
echo "pre-commit: ok"
