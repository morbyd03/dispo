# Consulter la galerie

Ouvrir [index.html](index.html) directement dans Firefox suffit. La galerie lit uniquement les fichiers du répertoire d’audit. Elle fonctionne sans application, compte ni service externe. Conserver le répertoire entier lors d’une copie.

## Sur l’ordinateur

```bash
cd ~/Projets/dispo
firefox "$PWD/docs/audit/mission-04-sexies-a/index.html"
```

Pour la servir localement en HTTP sur une autre fenêtre d’ordinateur

```bash
cd ~/Projets/dispo
python3 -m http.server 18462 --bind 127.0.0.1 --directory docs/audit/mission-04-sexies-a
```

Ouvrir [127.0.0.1:18462/index.html](http://127.0.0.1:18462/index.html). Arrêter le serveur avec Ctrl+C dans son terminal.

## Sur le réseau local

Remplacer la commande HTTP précédente par celle-ci et garder le terminal ouvert pendant la consultation.

```bash
cd ~/Projets/dispo
ip -br -4 addr show up
python3 -m http.server 18462 --bind 0.0.0.0 --directory docs/audit/mission-04-sexies-a
```

Sur le smartphone connecté au même réseau, ouvrir `http://ADRESSE_IP_LOCALE_DE_ASTHEPC:18462/index.html`. Utiliser l’adresse IPv4 de l’interface réseau du PC, par exemple `192.0.2.10`, si c’est l’adresse que la première commande indique. L’accès dépend des règles réseau existantes. Aucune règle de pare-feu n’a été modifiée.

## Parcourir les résultats

1. Choisir une famille ou rechercher par nom, par identifiant d’interface comme `DEM-06` ou par identifiant d’observation comme `OBS-003`.
2. Régler la priorité, la nature ou l’état de l’audit dans les filtres. Déplier la fiche souhaitée.
3. Choisir un format. La comparaison associe le clair et le sombre du même écran et du même état. Les fiches qui présentent une sélection plus courte conservent uniquement leurs captures utiles.
4. Cliquer sur la miniature ou sur **Taille réelle** pour ouvrir les pixels d’origine dans la visionneuse. Utiliser **Page entière** lorsque le lien existe. Échap ferme la visionneuse.
5. Pour traiter les données en tableur ou les transmettre, utiliser les fichiers [interfaces.tsv](interfaces.tsv), [observations.tsv](observations.tsv), [grille.tsv](grille.tsv), [routes.tsv](routes.tsv) et [gabarits.tsv](gabarits.tsv). Tous sont en UTF-8 avec tabulations comme séparateur.

L’[inventaire exact](fichiers.tsv) inclut les chemins, tailles et empreintes SHA-256. [Rapport](RAPPORT.md) · [Limites](LIMITES.md) · [Reproduction](REPRODUCTION.md)

Travaux réalisés avec la collaboration de ChatGPT (OpenAI) et Codex.
