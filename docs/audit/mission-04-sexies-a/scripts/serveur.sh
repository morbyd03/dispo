#!/usr/bin/env bash
set -euo pipefail
ici=$(cd -- "$(dirname -- "$0")" && pwd)
image=dispo-local-web:mission-04-quinquies-c4bis-final
empreinte=sha256:a6a337c33a5f5266a0461c1d01c42e3cb03049154671f14af3e13b769604156d
[[ $(docker image inspect --format '{{.Id}}' "$image") = "$empreinte" ]]
nom=dispo-sexies-a-audit
port=18460
preproduction=false
parametres=config.settings
case "${1:-}" in
    "") ;;
    preproduction) nom=dispo-sexies-a-bandeau; port=18461; preproduction=true ;;
    incidents) nom=dispo-sexies-a-incidents; port=18461; parametres=audit_settings ;;
    *) exit 2 ;;
esac
tar -C "$ici" -cf - peupler.py audit_settings.py audit_urls.py | docker run --rm -i \
    --name "$nom" --pull never --publish "127.0.0.1:$port:8000" \
    --tmpfs /data:rw,mode=1777 --tmpfs /audit:rw,mode=1777 \
    --security-opt no-new-privileges:true --cap-drop ALL \
    -e DJANGO_SECRET_KEY=cle-exclusivement-fictive-diSPo-sexies-a \
    -e "DJANGO_SETTINGS_MODULE=$parametres" -e "DISPO_DOMAIN=localhost:$port" -e "DISPO_PREPRODUCTION=$preproduction" -e DJANGO_HTTPS=false -e DJANGO_DEBUG=false \
    -e DISPO_CENTRE="Centre fictif des Lucioles" \
    -e EMAIL_BACKEND=django.core.mail.backends.console.EmailBackend \
    --entrypoint sh "$image" -ec '
        tar -xf - -C /audit
        export PYTHONPATH=/audit:/app
        python manage.py migrate --noinput --verbosity 0
        python manage.py initialiser_dispo
        python manage.py collectstatic --noinput --verbosity 0
        python manage.py check
        python manage.py showmigrations planning
        python manage.py shell < /audit/peupler.py
        exec python /app/superviser_web.py gunicorn config.wsgi:application --bind 0.0.0.0:8000 --workers 1 --worker-class gthread --threads 4
    '
