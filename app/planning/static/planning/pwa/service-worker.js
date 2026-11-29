"use strict";

self.addEventListener("install", (event) => {
    event.waitUntil(self.skipWaiting());
});

self.addEventListener("activate", (event) => {
    event.waitUntil(self.clients.claim());
});

self.addEventListener("fetch", (event) => {
    const requete = event.request;

    if (
        requete.method !== "GET" ||
        requete.mode !== "navigate" ||
        new URL(requete.url).origin !== self.location.origin
    ) {
        return;
    }

    event.respondWith(
        fetch(requete, { cache: "no-store" }).catch(() => {
            return new Response(
                `<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>diSPo - Hors connexion</title>
<style>
body {
    font-family: system-ui, sans-serif;
    background: #f1f3f5;
    color: #25272b;
    text-align: center;
    padding: 48px 24px;
}
h1 { color: #b91c1c; }
button {
    background: #b91c1c;
    color: white;
    border: 0;
    border-radius: 9px;
    padding: 14px 24px;
    font: inherit;
    cursor: pointer;
}
</style>
</head>
<body>
<h1>diSPo</h1>
<h2>Connexion indisponible</h2>
<p>Impossible de joindre le serveur.</p>
<p>Après reconnexion, vérifiez vos dernières modifications.</p>
<button onclick="location.reload()">Réessayer</button>
</body>
</html>`,
                {
                    status: 503,
                    headers: {
                        "Content-Type": "text/html; charset=utf-8",
                        "Cache-Control": "no-store"
                    }
                }
            );
        })
    );
});
