#!/usr/bin/env bash
set -euo pipefail
export GIT_OPTIONAL_LOCKS=0
cd -- "$(dirname -- "$0")/../../../.."
git rev-parse --abbrev-ref HEAD
git rev-parse HEAD
git rev-list --left-right --count HEAD...@{upstream}
git ls-files --stage -z | sha256sum
sha256sum .git/index mission4sexiesA.txt
git status --porcelain --untracked-files=no
git diff --check
git diff --cached --check
docker inspect --type container --format '{{.Id}} {{.Image}} {{.State.Status}} {{.State.StartedAt}} {{.RestartCount}} {{range .Mounts}}{{if eq .Type "volume"}}{{.Name}}:{{.Destination}} {{end}}{{end}}' dispo-local-web-1
docker image inspect --format '{{.Id}}' dispo-local-web:mission-04-quinquies-c4bis-final dispo-local-web:latest
docker volume inspect --format '{{.Name}} {{.CreatedAt}} {{.Driver}}' dispo-local_dispo_data
