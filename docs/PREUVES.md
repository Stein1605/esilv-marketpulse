# MarketPulse : dossier de preuves

Équipe Pro Trader, groupe IF1, ESILV A4.

## Équipe

- Dépôt : https://github.com/Stein1605/esilv-marketpulse
- Cadrage initial : https://github.com/Stein1605/esilv-marketpulse/blob/main/docs/PROJECT_SCOPE.md
- Issues : https://github.com/Stein1605/esilv-marketpulse/issues
- Pull requests : https://github.com/Stein1605/esilv-marketpulse/pulls
- CI : https://github.com/Stein1605/esilv-marketpulse/actions

## Contributions et revues

| Membre | Rôle | Contribution | Revue attribuée au cadrage |
|---|---|---|---|
| Stein | Analytics | [PR #9](https://github.com/Stein1605/esilv-marketpulse/pull/9) | [PR #8](https://github.com/Stein1605/esilv-marketpulse/pull/8) |
| Julien | Données | [PR #7](https://github.com/Stein1605/esilv-marketpulse/pull/7), [PR #8](https://github.com/Stein1605/esilv-marketpulse/pull/8) | [PR #11](https://github.com/Stein1605/esilv-marketpulse/pull/11) |
| Othmane | Dashboard | [PR #11](https://github.com/Stein1605/esilv-marketpulse/pull/11) | [PR #10](https://github.com/Stein1605/esilv-marketpulse/pull/10), [PR #12](https://github.com/Stein1605/esilv-marketpulse/pull/12) |
| Yassine | CI et intégration | [PR #10](https://github.com/Stein1605/esilv-marketpulse/pull/10), [PR #12](https://github.com/Stein1605/esilv-marketpulse/pull/12) | [PR #9](https://github.com/Stein1605/esilv-marketpulse/pull/9) |

## Lancement et tests

```bash
python -m pip install -r requirements.txt
python -m src.app.main
python -m pytest -q
python -m ruff check .
python -m ruff format --check .
```

Dashboard : http://127.0.0.1:8050/ (changer la période, les courbes repartent de 100).

## Sources et limites

- Yahoo Finance via yfinance, du 24/12/2025 au 23/12/2026, quotidien.
- Actions en clôtures ajustées, NASDAQ en indice de prix : la comparaison avantage les actions.