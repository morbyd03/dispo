from django.conf import settings
from django.http import JsonResponse, HttpResponseRedirect, FileResponse
from django.templatetags.static import static
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_safe


@require_safe
@never_cache
def manifest(request):
    variante = settings.DISPO_LOGO_VARIANT

    icones = [
        {
            "src": static(
                f"planning/pwa/icon-{variante}-{taille}.png"
            ),
            "sizes": f"{taille}x{taille}",
            "type": "image/png",
            "purpose": "any",
        }
        for taille in (192, 512)
    ]

    icones.append({
        "src": static(
            f"planning/pwa/icon-{variante}-maskable-512.png"
        ),
        "sizes": "512x512",
        "type": "image/png",
        "purpose": "maskable",
    })

    return JsonResponse(
        {
            "id": "/",
            "name": settings.DISPO_NAME,
            "short_name": "diSPo",
            "description": (
                "Declarer simplement, anticiper collectivement."
            ),
            "lang": "fr",
            "start_url": "/",
            "scope": "/",
            "display": "standalone",
            "background_color": "#f1f3f5",
            "theme_color": "#b91c1c",
            "icons": icones,
        },
        content_type="application/manifest+json",
        json_dumps_params={"ensure_ascii": False},
    )


@require_safe
@never_cache
def apple_icon(request):
    variante = settings.DISPO_LOGO_VARIANT

    return HttpResponseRedirect(
        static(f"planning/pwa/icon-{variante}-180.png")
    )


@require_safe
@never_cache
def service_worker(request):
    fichier = (
        settings.BASE_DIR
        / "planning"
        / "static"
        / "planning"
        / "pwa"
        / "service-worker.js"
    )

    reponse = FileResponse(
        fichier.open("rb"),
        content_type="application/javascript",
    )

    reponse["Service-Worker-Allowed"] = "/"
    reponse["X-Content-Type-Options"] = "nosniff"

    return reponse
