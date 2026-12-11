#!/usr/bin/env bash
echo "🚀 Deploying to GitHub..."
git add .
git commit -m "feat: ultimate UI, contact cleanup, webhook ready"
git push
echo "✅ Pushed. Go to GitHub Actions tab."
