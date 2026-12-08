#!/usr/bin/env bash
# Builds the static prototype site into _site/: the viewer page plus the tracked files it shows, and
# files.json, the list of those files. Deployed to https://nexkrit-factory.vercel.app (Vercel); local preview:
#   site/build.sh && python3 -m http.server -d _site 8000
set -euo pipefail
cd "$(git rev-parse --show-toplevel)"
rm -rf _site && mkdir -p _site
git ls-files README.md SUBMISSION.md GALLERY.md DASHBOARD.md 'docs/*.md' output examples demo > _site/.files
rsync -a --files-from=_site/.files . _site/
cp site/index.html _site/index.html
cp -R site/vendor _site/vendor
cp -R site/fonts _site/fonts
cp site/replay-output.txt _site/replay-output.txt
cp site/NEXKRIT-deck.pdf _site/NEXKRIT-deck.pdf
cp site/deck-cover.jpg _site/deck-cover.jpg
cp README.md _site/README.src.md  # some static hosts (Vercel) refuse to serve a root README.md
printf '.vercel\n.env*\n' > _site/.vercelignore  # never upload the Vercel link or its token
python3 -c 'import json,sys; print(json.dumps(sys.stdin.read().split()))' < _site/.files > _site/files.json
rm _site/.files
echo "built _site/: $(python3 -c 'import json; print(len(json.load(open("_site/files.json"))))' ) files, $(du -sh _site | cut -f1)"
