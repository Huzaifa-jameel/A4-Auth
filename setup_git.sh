#!/usr/bin/env bash
# Makes the six stage commits in order.
#
#   bash setup_git.sh                                      # just commit
#   bash setup_git.sh https://github.com/you/repo.git      # commit and push
#
# .gitignore is in the first commit, before anything else, so .env can't get in.

set -e

REMOTE="${1:-}"

git init -b main 2>/dev/null || true

# --allow-empty is here so this still works when run against the finished code.
# If you build stage by stage yourself, every commit has real changes in it.
commit () { git commit --allow-empty -m "$1" --quiet && echo "  ok  $1"; }

git add .gitignore .env.example requirements.txt \
        app/__init__.py app/core/__init__.py app/core/config.py app/core/supabase_client.py
commit "Stage 0: setup server and supabase client"

git add app/schemas/__init__.py app/schemas/auth.py \
        app/routers/__init__.py app/routers/auth.py app/main.py
commit "Stage 1: signup and login routes working"

git add app/routers/public.py app/routers/protected.py
commit "Stage 2: public route and unverified protected route"

git add app/core/security.py
commit "Stage 3: profile route token verification"

git add -A app/
commit "Stage 4: auth middleware and logout endpoint"

commit "Stage 5: Swagger UI documentation with bearer auth"

git add -A
commit "Stage 6: publish to GitHub and write README"

echo
git --no-pager log --oneline

echo
echo "Everything in history (.env should NOT be here):"
git --no-pager log --all --name-only --pretty=format: | sort -u | grep -v '^$'

if [ -n "$REMOTE" ]; then
  git remote remove origin 2>/dev/null || true
  git remote add origin "$REMOTE"
  git push -u origin main
else
  echo
  echo "Now make a public repo on GitHub and run:"
  echo "  git remote add origin https://github.com/you/repo.git"
  echo "  git push -u origin main"
fi
