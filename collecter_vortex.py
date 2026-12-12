#!/usr/bin/env python3
"""Encans Vortex — Talbot Encanteur et Encan Ouellette.

Indexe les OBJETS des encans à venir (nom, catégorie, ville/région,
date de fin, lien sortant), SANS prix ni mise en cours : le prix se
voit chez l'encanteur, en cliquant. Faits courts + lien seulement,
aucune description ni photo recopiée.

Conformité vérifiée le 2026-12-12 :
- Talbot (talbotencanteur.ca/robots.txt) : Content-Signal search=yes,
  Allow: / pour * — l'indexation avec liens est explicitement permise.
  Robots nommés interdits (ClaudeBot, GPTBot, etc.) : ce collecteur
  s'identifie comme le Répertoire, jamais comme un de ces agents.
- Ouellette (encanouellette.com/robots.txt) : seul /wp-admin/ interdit.
  miser.encanouellette.com/robots.txt : aucun Disallow.
- vr2.vortexauction.com/robots.txt : 404, aucune restriction exprimée.
- Conditions Vortex : adaptation/diffusion du contenu interdites sans
  autorisation — d'où faits courts + lien, rien d'autre.
Collecte lente (1 requête / 2,5 s), passages mardi-vendredi seulement.
Sources bloquées (Entrepex, GovDeals, Ritchie Bros, Bidspotter) et
gouvernement du Québec (droit d'auteur, autorisation requise) :
exclues, jamais collectées ici.
"""
import datetime, html, json, os, re, sys, time, unicodedata, urllib.request
from urllib.parse import urljoin

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from collecter_continental import categorie, REGIONS  # noqa: E402

BASE = os.path.dirname(os.path.abspath(__file__))
SORTIE = os.path.join(BASE, 'encans-vortex.json')
UA = {'User-Agent': 'RepertoireActifsSyndics/1.0 (index public, liens sortants seulement)'}
DELAI = 2.5

SOURCES = [
    {'syndic': 'Talbot Encanteur',
     'base': 'https://vr2.vortexauction.com/encanteurasstalbot'},
    {'syndic': 'Encan Ouellette',
     'base': 'https://miser.encanouellette.com'},
]

REGIONS.update({
    'coaticook': 'Estrie', 'sainte-croix': 'Chaudière-Appalaches',
    'magog': 'Estrie', 'saint-jérôme': 'Laurentides',
    'saint-jean-sur-richelieu': 'Montérégie', 'bécancour': 'Centre-du-Québec',
    'acton vale': 'Montérégie', 'saint-prosper': 'Chaudière-Appalaches',
    'saint-damien-de-buckland': 'Chaudière-Appalaches',
    'montmagny': 'Chaudière-Appalaches', 'val-des-monts': 'Outaouais',
})

# Clés sans accents : les titres sont normalisés par sans_accent() avant analyse
MOIS_FR = {m: i + 1 for i, m in enumerate(
    ['janvier', 'fevrier', 'mars', 'avril', 'mai', 'juin', 'juillet',
     'aout', 'septembre', 'octobre', 'novembre', 'decembre'])}
MOIS_RE = '|'.join(MOIS_FR)


def sans_accent(s):
    return ''.join(c for c in unicodedata.normalize('NFD', s or '')
                   if unicodedata.category(c) != 'Mn').lower()


def get(url):
    time.sleep(DELAI)
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read().decode('utf-8', 'replace')


def texte(fragment):
    return re.sub(r'\s+', ' ', html.unescape(
        re.sub(r'<[^>]+>', ' ', fragment or ''))).strip()


def liens(page, motif):
    """(url, texte) des liens correspondant au motif, dédoublonnés."""
    # Même href en image (texte vide) puis en titre : garder le texte le plus long
    par_href = {}
    for href, label in re.findall(
            r'href=["\']([^"\']+)["\'][^>]*>(.*?)</a>', page, re.S | re.I):
        if re.search(motif, href):
            label = texte(label)
            if len(label) > len(par_href.get(href, '')):
                par_href[href] = label
    return list(par_href.items())


def date_fin(titre, detail_texte):
    """Date de fin seulement si la source la dit clairement, jamais inventée.
    La date structurée Vortex est le début, pas la fin."""
    t = sans_accent(titre)
    # « Du 1 au 3 décembre 2026 » / « du 3 au 5 février 2027 »
    m = re.search(r'\bau\s+(\d{1,2})\s+(' + MOIS_RE + r')\s+(\d{4})', t)
    if m:
        return datetime.date(int(m.group(3)), MOIS_FR[m.group(2)],
                             int(m.group(1)))
    # Fermeture progressive annoncée dans la description
    annee = re.search(r'\b(20\d{2})\b', t)
    m = re.search(r'fermeture[^.]{0,60}?(\d{1,2})\s+(' + MOIS_RE + r')',
                  sans_accent(detail_texte))
    if m and annee:
        return datetime.date(int(annee.group(1)), MOIS_FR[m.group(2)],
                             int(m.group(1)))
    # Encan d'un seul jour : « Le 2 décembre 2026 », « 13 janvier 2027 »
    dates = re.findall(r'\b(\d{1,2})\s+(' + MOIS_RE + r')\s+(\d{4})\b', t)
    if len(dates) == 1:
        j, mois, a = dates[0]
        return datetime.date(int(a), MOIS_FR[mois], int(j))
    return None


def ville_region(titre, detail_texte):
    m = re.search(r"Lieu de la vente\s*:\s*[^,]+,\s*([^,]+),\s*Qc",
                  detail_texte, re.I)
    ville = m.group(1).strip() if m else ''
    if not ville:
        m = re.search(r',\s*à\s+([A-ZÀ-Ÿ][\wÀ-ÿ\'’ -]+?)\s*$', titre)
        ville = m.group(1).strip() if m else ''
    return ville, REGIONS.get(ville.lower(), '')


def objets_source(source, aujourdhui):
    base = source['base']
    page = get(base + '/fr/encans-a-venir')
    # Encans à venir : liens détail (id numérique = clé, slug décoratif)
    encans = {}
    for href, _ in liens(page, r'/fr/detailles-encans/(\d+)-'):
        m = re.search(r'/fr/detailles-encans/(\d+)-', href)
        encans[m.group(1)] = urljoin(base + '/', href)
    objets = []
    for id_encan, url_detail in sorted(encans.items()):
        detail = get(url_detail)
        m_titre = re.search(r'<h1[^>]*>(.*?)</h1>', detail, re.S | re.I)
        titre_encan = texte(m_titre.group(1)) if m_titre else ''
        detail_texte = texte(re.sub(
            r'<script.*?</script>|<style.*?</style>', ' ', detail, flags=re.S))
        fin = date_fin(titre_encan, detail_texte)
        if fin is None:
            print(f"{source['syndic']} encan {id_encan} « {titre_encan} » : "
                  "date de fin floue, non fiché (jamais inventée)")
            continue
        if fin < aujourdhui:
            continue
        ville, region = ville_region(titre_encan, detail_texte)
        # URL des lots : lien du titre dans le détail, sinon patron connu
        url_lots = None
        for href, _ in liens(detail, r'/fr/encans-a-venir/' + id_encan + r'-'):
            url_lots = urljoin(base + '/', href)
            break
        if not url_lots:
            slug = url_detail.rstrip('/').rsplit('/', 1)[-1]
            url_lots = f'{base}/fr/encans-a-venir/{slug}'
        vus, row = set(), 1
        while row <= 40:
            page_lots = get(url_lots + ('' if row == 1 else f'?row={row}'))
            nouveaux = 0
            for href, label in liens(
                    page_lots, r'/fr/encans/' + id_encan + r'-[^/]+/\d+-'):
                lien = urljoin(base + '/', href)
                if not label or lien in vus or len(label) < 3:
                    continue
                vus.add(lien)
                nouveaux += 1
                objets.append({
                    'titre': label,
                    'type': categorie(label),
                    'typeVente': 'Vente par encan',
                    'mode': 'Encan',
                    'entreprise': titre_encan,
                    'syndic': source['syndic'],
                    'ville': ville,
                    'region': region,
                    'evaluation': None,
                    'dateLimite': fin.isoformat(),
                    'url': lien,
                    'items': [],
                })
            if nouveaux == 0:
                break
            row += 1
        print(f"{source['syndic']} « {titre_encan} » (fin {fin}, {ville}) : "
              f"{len(vus)} objets")
    return objets


def main():
    aujourdhui = datetime.date.today()
    anciens = []
    if os.path.exists(SORTIE):
        anciens = json.load(open(SORTIE, encoding='utf-8'))
    tous, echecs = [], []
    for source in SOURCES:
        try:
            tous.extend(objets_source(source, aujourdhui))
        except Exception as e:  # source en échec : garder ses anciennes fiches
            echecs.append(source['syndic'])
            print(f"{source['syndic']} : ÉCHEC ({type(e).__name__}: {e}), "
                  "anciennes fiches conservées")
            tous.extend(o for o in anciens if o.get('syndic') == source['syndic'])
    tous = [o for o in tous if (o.get('dateLimite') or '9999') >=
            aujourdhui.isoformat()]
    with open(SORTIE, 'w', encoding='utf-8') as f:
        json.dump(tous, f, ensure_ascii=False, indent=1, sort_keys=True)
    print(f'Total : {len(tous)} objets Vortex fichés dans encans-vortex.json '
          f'(aucun prix)' + (f' — échecs : {", ".join(echecs)}' if echecs else ''))
    return 1 if len(echecs) == len(SOURCES) else 0


if __name__ == '__main__':
    sys.exit(main())
