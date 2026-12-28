# MarketPulse — ESILV IF1 / Pro Trader

Dashboard Dash comparant NVIDIA (NVDA) et Microsoft (MSFT) au NASDAQ Composite (^IXIC). Il présente les performances cumulées, les écarts à l’indice en points de pourcentage et les courbes en base 100, recalculées pour chaque période (1, 3, 6 ou 12 mois).

## Installation

Prérequis : Git, Python 3.12 et une connexion Internet pour installer les dépendances et récupérer les cours.

```bash
git clone https://github.com/Stein1605/esilv-marketpulse.git
cd esilv-marketpulse
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

Sous Windows PowerShell, créer l’environnement avec `py -3.12 -m venv .venv` et l’activer avec `.venv\Scripts\Activate.ps1`, puis installer les dépendances comme ci-dessus.

## Lancement

Depuis la racine, dans l’environnement virtuel :

```bash
python -m src.app.main
```

Ou sous Linux, macOS et WSL : `bash scripts/run.sh`. Ouvrir http://127.0.0.1:8050/ dans le navigateur. Arrêter avec Ctrl+C.

## Tests et qualité

```bash
python -m pytest -q
python -m ruff check .
python -m ruff format --check .
bash -n scripts/run.sh
```

Les tests utilisent des données fictives et des chargeurs injectés ; aucun téléchargement Yahoo Finance n’est nécessaire. GitHub Actions exécute les jobs lint et test sur les PR et les pushes vers main.

## Données et méthodologie

Source : Yahoo Finance via yfinance. Période fixe du 24/12/2025 au 23/12/2026 inclus, fréquence quotidienne. Clôtures ajustées en USD pour les actions, indice en points. Les dates communes sont conservées sans interpolation ; les dates écartées sont signalées.

- Base 100 : 100 × P(t) / P(0).
- Performance cumulée : P(t) / P(0) − 1.
- Écart à l’indice : différence des performances cumulées × 100, en points de pourcentage.

## Limites

Les clôtures ajustées des actions tiennent compte des dividendes, contrairement à l’indice de prix NASDAQ Composite. La comparaison peut donc favoriser les actions. Yahoo Finance peut être indisponible ou réviser ses historiques ; les dates fixes ne garantissent pas des données immuables. Les dépendances ne sont pas figées. Le dashboard affiche un message explicite en cas de données indisponibles ou inexploitables. Aucun flux temps réel.

## Architecture

- `src/data/` : acquisition et alignement des prix.
- `src/analytics/` : calculs financiers.
- `src/app/` : dashboard Dash et styles.
- `tests/` : tests et données fictives.
- `scripts/` : lancement.
- `.github/workflows/` : intégration continue.

Cahier des charges : [docs/PROJECT_SCOPE.md](docs/PROJECT_SCOPE.md).
