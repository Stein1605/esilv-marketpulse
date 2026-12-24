# MarketPulse : cahier des charges initial

**Statut : indice et instruments validés par l'intervenant** · Rédigé le 24/12/2026 · Remise : 31/12/2026

## 1. Équipe

Groupe IF1, équipe Pro Trader · Dépôt : https://github.com/Stein1605/esilv-marketpulse

| Membre | Rôle | Relit les PR de |
|---|---|---|
| Julien | Données | Othmane |
| Stein | Analytics financiers | Julien |
| Othmane | Dashboard Dash | Yassine |
| Yassine | CI, intégration, reproductibilité | Stein |

Référent d'équipe : à désigner. Intervenant : à compléter.

## 2. Question financière et public

Sur un an, NVIDIA et Microsoft ont-ils fait mieux ou moins bien que le NASDAQ Composite, et de combien ?
Public visé : un investisseur particulier ou un étudiant qui veut comparer deux valeurs technologiques à leur marché.

## 3. Instruments

| Rôle | Nom | Symbole Yahoo | Place | Lien avec l'indice |
|---|---|---|---|---|
| Indice | NASDAQ Composite | `^IXIC` | Nasdaq | référence |
| Instrument A | NVIDIA | `NVDA` | Nasdaq | composant de l'indice |
| Instrument B | Microsoft | `MSFT` | Nasdaq | composant de l'indice |

Source : Yahoo Finance (bibliothèque `yfinance`). Bloomberg n'est pas utilisé.

## 4. Données

- Période : du 24/12/2025 au 23/12/2026 (dates fixes, pour des résultats reproductibles).
- Fréquence : quotidienne, jours de cotation.
- Prix : clôture ajustée (`auto_adjust=True`), en USD ; points pour l'indice.
- Alignement : seules les dates communes aux trois séries sont conservées, sans remplissage des valeurs manquantes. Le nombre de dates écartées est signalé.
- Série vide ou indisponible : message d'erreur explicite.
- Tests : fichier `tests/fixtures/prices_sample.csv`, données fictives, jamais présentées comme réelles.

**Format partagé entre les modules** : `load_prices(start, end)` renvoie un DataFrame pandas avec un index `date` (trié, sans doublon, sans fuseau) et les colonnes `NVDA`, `MSFT`, `^IXIC` (nombres strictement positifs, sans valeur manquante).

## 5. Indicateurs

Pour un prix $P_t$ et la première date de la période $P_0$ :

- Rendement quotidien : $r_t = \dfrac{P_t}{P_{t-1}} - 1$
- Performance cumulée : $R_t = \dfrac{P_t}{P_0} - 1$
- Base 100 : $B_t = 100 \times \dfrac{P_t}{P_0}$
- Écart à l'indice (en points de pourcentage) : $R_t^{action} - R_t^{indice}$

Limite : la clôture ajustée des actions tient compte des dividendes, alors que `^IXIC` est un indice de prix. La comparaison avantage donc légèrement les actions.

## 6. Dashboard

1. Titre : indice, instruments, période, fréquence, source.
2. KPI : performance cumulée des trois séries et écarts à l'indice.
3. Graphique : trois courbes en base 100.
4. Interaction : sélection de la période (1 mois, 3 mois, 6 mois, 1 an), base 100 recalculée au début de la période.
5. Message explicite si les données sont absentes ou incomplètes.

## 7. Architecture

```
README.md  requirements.txt  .gitignore
docs/PROJECT_SCOPE.md
src/data/  src/analytics/  src/app/
tests/  scripts/  .github/workflows/
```

## 8. Backlog

Les tâches, critères d'acceptation, développeurs et reviewers sont dans les Issues :
https://github.com/Stein1605/esilv-marketpulse/issues

## 9. Lancement et tests (commandes cibles)

```bash
pip install -r requirements.txt
pytest -q
ruff check . && ruff format --check .
python -m src.app.main
```

## 10. Risques et exclusions

- Yahoo Finance indisponible ou modifié : les tests et la CI n'en dépendent pas.
- Délai court : le socle commun passe avant toute fonctionnalité facultative.
- Exclus : Bloomberg, déploiement, conteneurs, volatilité, Sharpe, corrélation.
