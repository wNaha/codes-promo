# Codes promo

Site statique : on tape le nom d'un site marchand et on voit ses codes promo valides.

## Structure

- `index.html`, `style.css`, `app.js` : le site (aucune dépendance, aucun build).
- `data/codes.json` : la base de codes. Pour l'instant des **exemples fictifs** ;
  elle sera mise à jour automatiquement par un robot GitHub Actions (étape 2).

Format d'un code :

```json
{ "merchant": "Nom", "domain": "site.fr", "code": "CODE", "discount": "-10 %",
  "description": "…", "expires": "2027-01-31", "source": "awin" }
```

`expires` peut valoir `null`. Les codes expirés sont masqués automatiquement.

## Tester en local

```sh
python3 -m http.server 8000
# puis ouvrir http://localhost:8000
```

## Plan

1. Site de base (recherche, copie du code, masquage des expirés) : **fait**
2. Récupération automatique des codes (GitHub Actions + API Promotions d'Awin) : **fait**
3. Fiabilisation (votes, suggestions) et référencement

## Récupération automatique (Awin)

`scripts/fetch_awin.py` interroge l'API Promotions d'Awin et réécrit `data/codes.json`.
Le robot `.github/workflows/update-codes.yml` le lance chaque jour vers 6 h et
enregistre les changements. Il a besoin de deux secrets dans
*Settings > Secrets and variables > Actions* :

- `AWIN_TOKEN` : jeton d'API Awin
- `AWIN_PUBLISHER_ID` : identifiant éditeur Awin

Seuls les codes des marchands que vous avez rejoints sur Awin apparaissent.
Le bouton « Voir l'offre » utilise le lien de suivi Awin, qui permet de toucher la commission.
