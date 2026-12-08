#!/usr/bin/env bash
# Clone the three repositories this study's tasks come from, and create the Python
# environment their tests need (.taskenv). Run Lamarck from .taskenv so {python} in the
# task commands is that environment's interpreter.
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p repos
clone() {  # name url commit: the tasks need history up to this commit
  [ -d "repos/$1" ] || git clone -q "$2" "repos/$1"
  git -C "repos/$1" cat-file -e "$3^{commit}" || git -C "repos/$1" fetch -q origin
}
clone sqlite-utils https://github.com/simonw/sqlite-utils.git ced72c7bd160fd26a3475f3fdbcf1894436acb74
clone whenever https://github.com/ariebovenberg/whenever.git c21e352a68cbdc88d4c91b9549632bf0c4996089
clone cantools https://github.com/cantools/cantools.git 53a6c6bd39624bf21c9746cabd24f8de977ab8e0
PY=${PYTHON:-python}
[ -d .taskenv ] || "$PY" -m venv .taskenv
BIN=.taskenv/bin; [ -d .taskenv/Scripts ] && BIN=.taskenv/Scripts
"$BIN/python" -m pip install -q -e ../.. -r requirements-tasks.txt
echo "Done. Run Lamarck as $BIN/lamarck"
