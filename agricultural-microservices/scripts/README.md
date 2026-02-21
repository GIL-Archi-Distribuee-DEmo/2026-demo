# rebuild-podman.sh

Petit README pour `scripts/rebuild-podman.sh`.

But
----
Aide rapide pour reconstruire et lancer la stack localement avec Podman.

Prerequisites
-------------
- podman (version 4.x recommandée pour `podman compose`)
- podman rootless/configured as needed

Usage
-----
Depuis la racine du dépôt :

```bash
./scripts/rebuild-podman.sh [--no-cache] [--pull] [--foreground|-f] [extra compose args]
```

Options
-------
- `--no-cache` : build sans cache
- `--pull` : forcer le pull des images de base
- `--foreground` / `-f` : lancer `podman compose up` en mode foreground (ne détache pas)
- `extra compose args` : tout autre argument passé sera transmis à la commande `compose` (par ex. `--profile`, `--build-arg`, ...)

Examples
--------
Build sans cache et lance en arrière-plan :

```bash
./scripts/rebuild-podman.sh --no-cache
```

Build sans cache et rester en avant-plan :

```bash
./scripts/rebuild-podman.sh --no-cache --foreground
```

Notes
-----
- Le script réclame `podman compose` (sous-commande intégrée : Podman >=4.x).
- Le répertoire `docker-compose/` contient le fichier `docker-compose.yml` utilisé par le script.
- Vous pouvez tailer les logs après démarrage :

```bash
podman compose logs -f api-gateway
```

Troubleshooting
---------------
- Si la détection échoue, installez Podman 4.x (recommandé).
- Pour macOS, installez via Homebrew : `brew install podman` et suivez les étapes d'initialisation (ex: `podman machine init` puis `podman machine start`).
