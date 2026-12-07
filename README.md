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
2. Récupération automatique des codes (GitHub Actions + flux des réseaux d'affiliation)
3. Fiabilisation (votes, suggestions) et référencement
