#!/bin/bash
# Harbor oracle: apply the reference solution. Written by task-factory.
set -euo pipefail
cd /app
git apply --whitespace=nowarn /solution/solution.diff
