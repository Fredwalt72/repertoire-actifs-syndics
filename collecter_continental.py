#!/usr/bin/env python3
"""Pilote encans — Encanteurs Continental.

Indexe les OBJETS des encans à venir (nom, catégorie, ville/région,
date de fin, lien sortant), SANS prix ni mise en cours : le prix se
voit chez l'encanteur, en cliquant.

Conformité vérifiée le 2026-12-12 :
- robots.txt de encan.encanteurscontinental.com : les pages d'encans
  (auctionlist.aspx, pages _as et lots _i) sont permises pour * ;
  seuls compte/mise/recherche/connexion sont interdits, on n'y touche pas.
- Conditions de vente publiques : rien n'interdit l'indexation avec
  liens sortants. Collecte lente (1 requête / 2,5 s), passages
  mardi-vendredi seulement, agent identifié.
Sources bloquées (Entrepex, GovDeals, Ritchie Bros, Bidspotter) :
exclues par décision de Frédéric, jamais collectées ici.
"""
import datetime, html, json, os, re, time, unicodedata, urllib.request

BASE = os.path.dirname(os.path.abspath(__file__))
SORTIE = os.path.join(BASE, 'encans.json')
UA = {'User-Agent': 'RepertoireActifsSyndics/1.0 (index public, liens sortants seulement)'}
DELAI = 2.5  # secondes entre requêtes : collecte lente et respectueuse
LISTE = 'https://encan.encanteurscontinental.com/auctionlist.aspx?dv=1&ps=20'

# Lots d'information, pas des objets à vendre
INFO = ('PAIEMENT', 'RAMASSAGE', 'PAYMENT', 'PICKUP', 'PLEASE READ', 'LIRE SVP',
        'POLITIQUE', 'CONDITIONS', 'TERMS', 'INSTRUCTIONS', 'BIENVENUE', 'WELCOME',
        'RETURN', 'REFUND', 'RETOUR', 'REMBOURSEMENT')

REGIONS = {
    'montréal': 'Montréal', 'montreal': 'Montréal', 'lachine': 'Montréal',
    'saint-laurent': 'Montréal', 'dorval': 'Montréal', 'anjou': 'Montréal',
    'laval': 'Laval', 'québec': 'Capitale-Nationale', 'quebec': 'Capitale-Nationale',
    'lévis': 'Chaudière-Appalaches', 'levis': 'Chaudière-Appalaches',
    'longueuil': 'Montérégie', 'brossard': 'Montérégie', 'saint-hubert': 'Montérégie',
    'terrebonne': 'Lanaudière', 'repentigny': 'Lanaudière',
    'saint-jérôme': 'Laurentides', 'blainville': 'Laurentides', 'mirabel': 'Laurentides',
    'gatineau': 'Outaouais', 'sherbrooke': 'Estrie', 'trois-rivières': 'Mauricie',
    'saguenay': 'Saguenay–Lac-Saint-Jean', 'drummondville': 'Centre-du-Québec',
    'bécancour': 'Centre-du-Québec', 'rimouski': 'Bas-Saint-Laurent',
}

MOIS_EN = {m: i + 1 for i, m in enumerate(
    ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'])}


def sans_accent(s):
    return ''.join(c for c in unicodedata.normalize('NFD', s or '')
                   if unicodedata.category(c) != 'Mn').lower()


def _mots(liste):
    # Pluriels FR/EN reconnus : micro -> micros, cable -> cables, etc.
    return r'\b(?:' + '|'.join(m + r'(?:s|x|es)?' for m in liste) + r')\b'


VEHICULES = _mots(['camion', 'truck', 'camionnette', 'auto', 'automobile',
                   'voiture', 'berline', 'sedan', 'vus', 'suv', 'pickup',
                   'fourgon', 'van', 'minivan', 'vehicule', 'vehicle',
                   'remorque', 'trailer', 'motoneige', 'snowmobile', 'vtt',
                   'atv', 'quad', 'moto', 'motorcycle', 'bateau', 'boat',
                   'ponton', 'roulotte', 'tracteur', 'tractor'])
INVENTAIRE = (r"\b(?:lot (?:de|d'|of)|paquets?|pack of|boites? de|box(?:es)? of|"
              r'quantites?|assortis?|assorties?|assorted|inventaires?|stock|'
              r'marchandises?|matieres premieres|en vrac|bulk|'
              r'articles divers|objets divers)\b')
EQUIPEMENT = _mots([
    'machine', 'moteur', 'motor', 'compresseur', 'compressor', 'soudeuse',
    'welder', 'perceuse', 'drill', 'scie', 'saw', 'outil', 'tool',
    'equipement', 'equipment', 'ecran', 'screen', 'speaker', 'amplificateur',
    'amplifier', 'console', 'micro', 'microphone', 'projecteur', 'projector',
    'camera', 'ordinateur', 'computer', 'imprimante', 'printer',
    'generatrice', 'generator', 'pompe', 'pump', 'convoyeur', 'conveyor',
    'presse', 'tour', 'fraiseuse', 'cnc', 'laser', 'enceinte', 'subwoofer',
    'eclairage', 'lighting', 'led', 'poursuite', 'followspot', 'panneau',
    'panel', 'cable', 'valise', 'case', 'coffre', 'treuil', 'winch',
    'transpalette', 'pallet', 'etagere', 'shelving', 'bureau', 'desk',
    'chaise', 'chair', 'table', 'armoire', 'cabinet', 'climatiseur',
    'chauffage', 'heater', 'ventilateur', 'fan', 'aspirateur', 'vacuum',
    'nettoyeur', 'washer', 'secheuse', 'dryer', 'refrigerateur', 'fridge',
    'congelateur', 'freezer', 'four', 'oven', 'cuisiniere', 'televiseur',
    'television', 'tv', 'acl', 'lcd', 'moniteur', 'monitor', 'egaliseur',
    'equalizer', 'melangeur', 'mixer', 'switcher', 'commutateur', 'matrice',
    'matrix', 'interface', 'convertisseur', 'converter', 'processeur',
    'processor', 'lecteur', 'player', 'enregistreur', 'recorder',
    'recepteur', 'receiver', 'emetteur', 'transmitter', 'controleur',
    'controller', 'ampli', 'amp', 'casque', 'headset', 'ecouteur',
    'headphone', 'megaphone', 'radio', 'visioconference', 'conference',
    'teleprompteur', 'teleprompter', 'luminaire', 'lampe', 'lamp', 'fresnel',
    'stroboscope', 'strobe', 'gradateur', 'dimmer', 'lyre', 'gobo', 'dmx',
    'decoupe', 'leko', 'ellipsoidal',
    'hdbaset', 'hdmi', 'rackmount', 'rack', 'lutrin', 'lectern', 'caisson',
    'multipaire', 'pedalier', 'accrochage', 'rigging', 'piano', 'clavier',
    'keyboard', 'guitare', 'guitar', 'bongo', 'metallophone', 'xylophone',
    'glockenspiel', 'percussion', 'tambour', 'tambourin', 'tambourine',
    'triangle', 'maraca', 'kalimba', 'cloche', 'instrument', 'roadcase',
    'etui', 'boite', 'boitier', 'caisse', 'cablage', 'chariot', 'outillage',
    'laptop', 'photocopieur', 'photocopier', 'copier', 'serveur', 'server',
    'tablette', 'tablet', 'palette', 'rayonnage', 'conteneur', 'container',
    'fournaise', 'furnace', 'lave vaisselle', 'dishwasher', 'friteuse',
    'fryer', 'trancheuse', 'slicer', 'espresso', 'tondeuse', 'mower',
    'souffleuse', 'snowblower', 'echelle', 'ladder', 'echafaudage',
    'scaffold', 'chargeur', 'loader', 'excavatrice', 'excavator',
    'bulldozer', 'niveleuse', 'grader', 'forklift'])
EQUIPEMENT_LOCUTIONS = (r'\b(?:hauts? parleurs?|tetes? mobiles?|moving heads?|'
                        r'porte voix|boules? miroirs?|mirror balls?|'
                        r'effets? (?:lumineux|dj)|light effects?|'
                        r'flight cases?|pallet jacks?|caisses? enregistreuses?|'
                        r'chariots? elevateurs?|supports? mur(?:al|aux)|'
                        r'supports? de toile|backdrop stands?|par b)\b')


def categorie(titre):
    """Catégories existantes du site, variante prudente (2026-12-12) :
    pluriels et vocabulaire élargis, ordre Véhicules -> Inventaire ->
    Équipement inchangé, aucun objet déjà classé ne change de catégorie.
    Chariot élévateur/excavatrice/chargeur = Équipement, comme les syndics."""
    t = sans_accent(titre).replace('-', ' ')
    if re.match(r'\s*(?:banc|tente|abri|drapeau|base(?: ronde)? pour mat)\b', t):
        return 'Autre'
    if re.search(VEHICULES, t):
        return 'Véhicules'
    if re.search(INVENTAIRE, t):
        return 'Inventaire'
    t = t.replace('source four', 'source')  # projecteur ETC, pas un four
    if re.search(EQUIPEMENT, t) or re.search(EQUIPEMENT_LOCUTIONS, t):
        return 'Équipement et machinerie'
    return 'Autre'


def get(url):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read().decode('utf-8', 'replace')


def texte(fragment):
    return html.unescape(re.sub(r'<[^>]+>', ' ', fragment)).strip()


def encans_a_venir(page):
    """Extrait les encans à venir de la page de liste."""
    encans = []
    for bloc in re.split(r"<div class='sectionbar'>", page)[1:]:
        m_date = re.match(r'(\d{4}) (\w{3}) (\d{2})', bloc)
        if not m_date:
            continue
        annee, mois, jour = int(m_date.group(1)), MOIS_EN[m_date.group(2)], int(m_date.group(3))
        date_fin = datetime.date(annee, mois, jour)
        for row in re.split(r"<div class='row'>", bloc)[1:]:
            m_url = re.search(r"href='(https://encan\.encanteurscontinental\.com/[^']+_as\d+)'", row)
            m_titre = re.search(r"<span class='title'>(.*?)</span>", row, re.S)
            m_lieu = re.search(r"<div class='location'><span>(.*?)</span>", row, re.S)
            if not (m_url and m_titre):
                continue
            lieu = texte(m_lieu.group(1)) if m_lieu else ''
            ville = lieu.split(',')[0].strip()
            encans.append({
                'url': m_url.group(1),
                'titre_encan': re.sub(r'\s+', ' ', texte(m_titre.group(1))).strip(),
                'ville': ville,
                'region': REGIONS.get(ville.lower(), ''),
                'dateLimite': date_fin.isoformat(),
            })
    return encans


def objets_encan(encan):
    objets, vus, page_no = [], set(), 1
    while page_no <= 30:
        url = encan['url'] + ('' if page_no == 1 else f'_p{page_no}') + '?ps=100'
        time.sleep(DELAI)
        page = get(url)
        nouveaux = 0
        for m in re.finditer(
                r"<a[^>]+href='(https://encan\.encanteurscontinental\.com/[^']*_i\d+)'[^>]*>(.*?)</a>",
                page, re.S):
            lien, brut = m.group(1), texte(m.group(2))
            m_titre = re.match(r'^(\S+)\s+-\s+(.+)$', brut)
            if not m_titre or lien in vus:
                continue
            titre = re.sub(r'\s+', ' ', m_titre.group(2)).strip()
            if titre.upper().startswith(INFO) or len(titre) < 3:
                continue
            vus.add(lien)
            nouveaux += 1
            objets.append({
                'titre': titre.title() if titre.isupper() else titre,
                'type': categorie(titre),
                'typeVente': 'Vente par encan',
                'mode': 'Encan',
                'entreprise': encan['titre_encan'].title(),
                'syndic': 'Encanteurs Continental',
                'ville': encan['ville'],
                'region': encan['region'],
                'evaluation': None,
                'dateLimite': encan['dateLimite'],
                'url': lien,
                'items': [],
            })
        if nouveaux == 0:
            break
        page_no += 1
    return objets


def main():
    aujourdhui = datetime.date.today()
    page = get(LISTE)
    tous = []
    for encan in encans_a_venir(page):
        if datetime.date.fromisoformat(encan['dateLimite']) < aujourdhui:
            continue
        objets = objets_encan(encan)
        print(f"{encan['titre_encan']} ({encan['dateLimite']}, {encan['ville']}) : {len(objets)} objets")
        tous.extend(objets)
    # Fraîcheur : rien d'expiré ne reste fiché
    tous = [o for o in tous if o['dateLimite'] >= aujourdhui.isoformat()]
    with open(SORTIE, 'w', encoding='utf-8') as f:
        json.dump(tous, f, ensure_ascii=False, indent=1, sort_keys=True)
    print(f'Total : {len(tous)} objets Continental fichés dans encans.json (aucun prix)')


if __name__ == '__main__':
    main()
