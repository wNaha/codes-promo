#!/usr/bin/env python3
"""Récupère les codes promo depuis l'API Promotions d'Awin et écrit data/codes.json.

Variables d'environnement :
  AWIN_TOKEN         jeton d'API Awin (obligatoire)
  AWIN_PUBLISHER_ID  identifiant éditeur Awin (obligatoire)
  AWIN_REGIONS       pays séparés par des virgules (défaut : FR)

Seuls les codes des marchands que vous avez rejoints sont renvoyés avec leur code.
Sans jeton, le script s'arrête sans rien modifier.
"""
import json
import os
import sys
import urllib.error
import urllib.request
from datetime import date, datetime, timezone
from pathlib import Path
from urllib.parse import urlparse

OUTPUT = Path(__file__).resolve().parent.parent / "data" / "codes.json"
PAGE_SIZE = 200
MAX_PAGES = 50


def fetch_page(publisher_id, token, regions, page):
    url = f"https://api.awin.com/publisher/{publisher_id}/promotions"
    body = {
        "filters": {
            "membership": "joined",
            "type": "voucher",
            "status": "active",
            "regionCodes": regions,
        },
        "pagination": {"page": page, "pageSize": PAGE_SIZE},
    }
    req = urllib.request.Request(
        url,
        data=json.dumps(body).encode(),
        method="POST",
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
            "Accept": "application/json",
        },
    )
    with urllib.request.urlopen(req, timeout=60) as resp:
        payload = json.load(resp)
    # L'API peut renvoyer une liste directe ou un objet {"data": [...]}
    if isinstance(payload, list):
        return payload
    return payload.get("data") or payload.get("promotions") or []


def domain_of(url):
    host = urlparse(url or "").hostname or ""
    return host[4:] if host.startswith("www.") else host


def to_date(value):
    if not value:
        return None
    return value[:10]  # "2027-01-31T00:00:00.000" -> "2027-01-31"


def convert(promo):
    voucher = promo.get("voucher") or {}
    code = (voucher.get("code") or "").strip()
    if not code:
        return None
    advertiser = promo.get("advertiser") or {}
    return {
        "merchant": (advertiser.get("name") or "").strip(),
        "domain": domain_of(promo.get("url")),
        "code": code,
        "discount": (promo.get("title") or "").strip(),
        "description": (promo.get("description") or "").strip()[:200],
        "terms": (promo.get("terms") or "").strip()[:300],
        "expires": to_date(promo.get("endDate")),
        "link": promo.get("urlTracking") or promo.get("url"),
        "exclusive": bool(voucher.get("exclusive")),
        "source": "awin",
        "id": promo.get("promotionId"),
    }


def main():
    token = os.environ.get("AWIN_TOKEN", "").strip()
    publisher_id = os.environ.get("AWIN_PUBLISHER_ID", "").strip()
    regions = [r.strip().upper() for r in os.environ.get("AWIN_REGIONS", "FR").split(",") if r.strip()]

    if not token or not publisher_id:
        print("AWIN_TOKEN ou AWIN_PUBLISHER_ID manquant : rien à faire.")
        return 0

    promos = []
    for page in range(1, MAX_PAGES + 1):
        try:
            batch = fetch_page(publisher_id, token, regions, page)
        except urllib.error.HTTPError as e:
            print(f"Erreur API Awin (HTTP {e.code}) : {e.read().decode(errors='replace')[:500]}", file=sys.stderr)
            return 1
        promos.extend(batch)
        if len(batch) < PAGE_SIZE:
            break

    codes = [c for c in (convert(p) for p in promos) if c and c["merchant"]]
    codes.sort(key=lambda c: (c["merchant"].lower(), c["expires"] or "9999"))

    if not codes:
        print(f"{len(promos)} offres reçues mais aucun code exploitable : le fichier n'est pas modifié.")
        return 0

    OUTPUT.write_text(json.dumps({
        "updated": date.today().isoformat(),
        "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "codes": codes,
    }, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"{len(codes)} codes écrits dans {OUTPUT.relative_to(OUTPUT.parent.parent)}.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
