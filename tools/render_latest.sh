#!/usr/bin/env bash
# Push only outputs rendered from the same revision as their sources.
set -euo pipefail

git config user.name "github-actions[bot]"
git config user.email "41898282+github-actions[bot]@users.noreply.github.com"

for attempt in 1 2 3 4; do
  git fetch --depth=1 origin +refs/heads/main:refs/remotes/origin/main
  git switch --detach origin/main
  source_revision=$(git rev-parse HEAD)
  echo "Rendering $source_revision (attempt $attempt)"

  python tools/render_news.py
  python tools/render_articles.py
  python tools/render_guide.py
  python tools/render_articles.py --check
  python tools/render_guide.py --check

  git add -A -- index.html cs/index.html en/index.html 404.html sitemap.xml zpravy en/news news cs/zpravy briefing guide-sitemap.xml
  git add -A -- jak ekonomika staking ery sprava midnight zacit o-webu
  git add -A -- en/technology en/economics en/staking en/history en/governance en/midnight en/get-started en/about
  git add -A -- articles-sitemap.xml
  # The articles section exists only while there is an article; stage it also when it was removed.
  for section in clanky en/articles; do
    if [[ -e "$section" ]] || git ls-files --error-unmatch "$section" >/dev/null 2>&1; then
      git add -A -- "$section"
    fi
  done

  if git diff --cached --quiet; then
    if [[ "$(git ls-remote --exit-code origin refs/heads/main | cut -f1)" == "$source_revision" ]]; then
      exit 0
    fi
  else
    git commit -m "Vygenerovat denní zprávy a stránky průvodce"
    if git push origin HEAD:refs/heads/main; then
      exit 0
    fi
    if [[ "$(git ls-remote --exit-code origin refs/heads/main | cut -f1)" == "$source_revision" ]]; then
      echo "Publishing failed while main stayed at $source_revision" >&2
      exit 1
    fi
  fi

  echo "Main changed during generation. Rendering again from the latest revision."
done

echo "Main advanced during all four attempts. Publishing deferred to the next run." >&2
exit 1
