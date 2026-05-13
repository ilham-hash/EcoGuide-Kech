import requests
import json
import time
import random

GEMINI_API_KEY = "COLLE_TA_CLE_ICI"
GEMINI_URL = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash:generateContent?key={GEMINI_API_KEY}"

# ══════════════════════════════════════════════════════════════════════════════
#  BIBLIOTHÈQUE DE LIEUX — avec photos réelles et catégories
# ══════════════════════════════════════════════════════════════════════════════
LIEUX = {
  "jardin": [
    {"nom":"Jardin Majorelle","desc_eco":"Reverse ses revenus à la Fondation Berbère pour la biodiversité locale. Chaque billet finance directement la préservation du patrimoine berbère.","lat":31.6417,"lng":-8.0033,"pmr":True,"ombre":True,"photo":"https://upload.wikimedia.org/wikipedia/commons/thumb/a/a5/Jardin_Majorelle_2.jpg/480px-Jardin_Majorelle_2.jpg","duree":"1h30"},
    {"nom":"Jardins de l'Agdal","desc_eco":"Système d'irrigation khettara vieux de 800 ans, classé UNESCO. Zéro consommation d'énergie moderne pour l'arrosage de 400 hectares.","lat":31.6078,"lng":-7.9900,"pmr":True,"ombre":True,"photo":"https://upload.wikimedia.org/wikipedia/commons/thumb/9/97/Agdal_marrakesh.jpg/480px-Agdal_marrakesh.jpg","duree":"1h00"},
    {"nom":"Cyber Parc Arsat","desc_eco":"Espace public gratuit et ombragé au cœur de la ville. Préserve un poumon vert urbain rare, accessible à tous sans condition.","lat":31.6350,"lng":-8.0100,"pmr":True,"ombre":True,"photo":"https://upload.wikimedia.org/wikipedia/commons/thumb/b/b5/Arset_moulay_abdessalam.jpg/480px-Arset_moulay_abdessalam.jpg","duree":"45min"},
    {"nom":"Ménara et son bassin","desc_eco":"Bassin du XIIe siècle alimenté naturellement. Le pavillon en bois de cèdre est entretenu selon des techniques ancestrales zéro déchet.","lat":31.6125,"lng":-8.0272,"pmr":True,"ombre":True,"photo":"https://upload.wikimedia.org/wikipedia/commons/thumb/4/4f/Menara_Marrakesh.jpg/480px-Menara_Marrakesh.jpg","duree":"1h00"},
  ],
  "histoire": [
    {"nom":"Palais Bahia","desc_eco":"Revenus de billetterie financent la restauration avec artisans locaux spécialisés en zellige et stuc. Emploie 40 artisans permanents.","lat":31.6218,"lng":-7.9831,"pmr":True,"ombre":False,"photo":"https://upload.wikimedia.org/wikipedia/commons/thumb/2/2e/Bahia_Palace_Marrakesh.jpg/480px-Bahia_Palace_Marrakesh.jpg","duree":"1h30"},
    {"nom":"Medersa Ben Youssef","desc_eco":"Chef-d'œuvre du XIVe siècle restauré avec matériaux traditionnels. Financement local exclusif, sans aide étrangère.","lat":31.6320,"lng":-7.9870,"pmr":False,"ombre":True,"photo":"https://upload.wikimedia.org/wikipedia/commons/thumb/3/3e/Ben_Youssef_Madrasa_Marrakesh.jpg/480px-Ben_Youssef_Madrasa_Marrakesh.jpg","duree":"1h00"},
    {"nom":"Palais El Badi","desc_eco":"Ruines du XVIe siècle en conservation passive. Les cigognes nicheuses sont protégées, faune locale préservée.","lat":31.6192,"lng":-7.9847,"photo":"https://upload.wikimedia.org/wikipedia/commons/thumb/6/69/El_Badi_Palace%2C_Marrakesh.jpg/480px-El_Badi_Palace%2C_Marrakesh.jpg","pmr":True,"ombre":False,"duree":"1h00"},
    {"nom":"Tombeaux Saâdiens","desc_eco":"Nécropole royale du XVIe siècle, découverte en 1917. Conservation minimale respectant l'état original, gestion par l'État marocain.","lat":31.6193,"lng":-7.9904,"pmr":False,"ombre":True,"photo":"https://upload.wikimedia.org/wikipedia/commons/thumb/4/4e/Saadian_Tombs_Marrakesh.jpg/480px-Saadian_Tombs_Marrakesh.jpg","duree":"45min"},
  ],
  "artisanat": [
    {"nom":"Souk des Teinturiers","desc_eco":"Teintures 100% naturelles : safran, henné, indigo. Savoir-faire transmis depuis le XIIe siècle, aucun colorant chimique.","lat":31.6315,"lng":-7.9860,"pmr":False,"ombre":False,"photo":"https://upload.wikimedia.org/wikipedia/commons/thumb/8/8e/Marrakesh_Dyers_Souk.jpg/480px-Marrakesh_Dyers_Souk.jpg","duree":"45min"},
    {"nom":"Mellah — Souk des épices","desc_eco":"Épices locales en circuit court, zéro intermédiaire. Les vendeurs sont propriétaires de leurs étals depuis des générations.","lat":31.6247,"lng":-7.9847,"pmr":True,"ombre":False,"photo":"https://upload.wikimedia.org/wikipedia/commons/thumb/c/c1/Spice_Souk_Marrakesh.jpg/480px-Spice_Souk_Marrakesh.jpg","duree":"1h00"},
    {"nom":"Coopérative Anou","desc_eco":"Plateforme coopérative reversant 100% des bénéfices aux artisans. Certifiée commerce équitable, emploie 300 artisans marocains.","lat":31.6280,"lng":-7.9920,"pmr":True,"ombre":True,"photo":"https://upload.wikimedia.org/wikipedia/commons/thumb/1/1e/Marrakech_Artisanat.jpg/480px-Marrakech_Artisanat.jpg","duree":"1h00"},
  ],
  "gastronomie": [
    {"nom":"Place Jemaa el-Fna","desc_eco":"Cuisine de rue locale classée UNESCO patrimoine immatériel. Les cuisiniers sont des familles locales transmettant des recettes ancestrales.","lat":31.6258,"lng":-7.9892,"pmr":False,"ombre":False,"photo":"https://upload.wikimedia.org/wikipedia/commons/thumb/5/5e/Jemaa_el-Fnaa_at_night.jpg/480px-Jemaa_el-Fnaa_at_night.jpg","duree":"1h30"},
    {"nom":"Marché Central de Gueliz","desc_eco":"Producteurs locaux de la région Tensift. Fruits et légumes de saison, zéro importation, circuit ultra-court farm-to-table.","lat":31.6372,"lng":-8.0089,"pmr":True,"ombre":True,"photo":"https://upload.wikimedia.org/wikipedia/commons/thumb/d/d5/Marrakesh_market.jpg/480px-Marrakesh_market.jpg","duree":"45min"},
  ],
  "musees": [
    {"nom":"Musée Yves Saint Laurent","desc_eco":"Architecture intégrée harmonieusement. Soutient les artistes marocains contemporains, 30% des œuvres exposées sont locales.","lat":31.6418,"lng":-8.0034,"pmr":True,"ombre":True,"photo":"https://upload.wikimedia.org/wikipedia/commons/thumb/5/52/Mus%C3%A9e_Yves_Saint_Laurent_Marrakech.jpg/480px-Mus%C3%A9e_Yves_Saint_Laurent_Marrakech.jpg","duree":"1h00"},
    {"nom":"Musée de Marrakech","desc_eco":"Installé dans le Palais Mnebhi restauré. Expose l'art marocain classique et contemporain, emploie 15 guides locaux.","lat":31.6308,"lng":-7.9875,"pmr":True,"ombre":True,"photo":"https://upload.wikimedia.org/wikipedia/commons/thumb/7/7e/Medersa_Ben_Youssef_Marrakesh.jpg/480px-Medersa_Ben_Youssef_Marrakesh.jpg","duree":"1h30"},
    {"nom":"Musée Dar Si Saïd","desc_eco":"Arts décoratifs marocains dans un palais du XIXe siècle. Collection de tapis et bijoux berbères préservant un patrimoine menacé.","lat":31.6240,"lng":-7.9870,"pmr":False,"ombre":True,"photo":"https://upload.wikimedia.org/wikipedia/commons/thumb/a/a9/Dar_Si_Said_Museum.jpg/480px-Dar_Si_Said_Museum.jpg","duree":"1h00"},
  ],
  "nature": [
    {"nom":"Palmeraie de Marrakech","desc_eco":"15 000 palmiers dattiers classés. Les agriculteurs perpétuent la culture traditionnelle de dattes sans pesticides depuis des siècles.","lat":31.6800,"lng":-7.9600,"pmr":True,"ombre":True,"photo":"https://upload.wikimedia.org/wikipedia/commons/thumb/3/3b/Marrakech_Palmeraie.jpg/480px-Marrakech_Palmeraie.jpg","duree":"1h30"},
    {"nom":"Ménara et son bassin","desc_eco":"Bassin du XIIe siècle alimenté naturellement par les neiges de l'Atlas. Zéro énergie moderne, écosystème lacustre préservé.","lat":31.6125,"lng":-8.0272,"pmr":True,"ombre":True,"photo":"https://upload.wikimedia.org/wikipedia/commons/thumb/4/4f/Menara_Marrakesh.jpg/480px-Menara_Marrakesh.jpg","duree":"1h00"},
  ],
}

TRANSPORT_LABELS = {
  "a_pied": "à pied", "velo": "à vélo", "caleche": "en calèche",
  "bus": "en bus ALSA", "moto": "en moto", "voiture": "en voiture"
}
HORAIRES = ["09:00","10:30","12:00","13:30","15:00","16:30","17:30"]


def haversine_distance(lat1, lon1, lat2, lon2):
    """Calcule la distance en km entre deux coordonnées GPS."""
    import math
    R = 6371  # Rayon terrestre en km
    phi1 = math.radians(lat1)
    phi2 = math.radians(lat2)
    delta_phi = math.radians(lat2 - lat1)
    delta_lambda = math.radians(lon2 - lon1)
    a = math.sin(delta_phi / 2) ** 2 + math.cos(phi1) * math.cos(phi2) * math.sin(delta_lambda / 2) ** 2
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    return R * c


def build_demo(preferences, duree, contraintes_sante, profil, transport, user_lat=None, user_lng=None):
    """Construit un itinéraire de démonstration DYNAMIQUE selon les inputs."""

    pmr   = "mobilité réduite" in contraintes_sante.lower() or profil == "pmr"
    ombre = "ombre" in contraintes_sante.lower() or profil == "senior"
    tr    = TRANSPORT_LABELS.get(transport, "à pied")

    # Sélectionner les catégories demandées
    cats = preferences if preferences else list(LIEUX.keys())

    # Collecter les lieux PAR catégorie (round-robin pour garantir diversité)
    pool_by_cat = {}
    for cat in cats:
        if cat not in LIEUX:
            continue
        filtered = []
        for lieu in LIEUX[cat]:
            if pmr and not lieu.get("pmr", True): continue
            if ombre and not lieu.get("ombre", False): continue
            filtered.append(lieu)
        if filtered:
            random.shuffle(filtered)
            pool_by_cat[cat] = filtered

    # Fallback si aucun lieu après filtres
    if not pool_by_cat:
        for cat, lieux_list in LIEUX.items():
            base = [l for l in lieux_list if not pmr or l.get("pmr", True)]
            if base:
                random.shuffle(base)
                pool_by_cat[cat] = base

    # Interleave round-robin : 1 lieu de chaque catégorie à tour de rôle
    # Garantit la diversité : gastronomie + musées → alternance des deux
    pool = []
    cat_keys = list(pool_by_cat.keys())
    max_len = max((len(v) for v in pool_by_cat.values()), default=0)
    for i in range(max_len):
        for cat in cat_keys:
            if i < len(pool_by_cat[cat]):
                pool.append(pool_by_cat[cat][i])

    # Dédupliquer par nom
    seen, unique = set(), []
    for l in pool:
        if l["nom"] not in seen:
            seen.add(l["nom"])
            unique.append(l)

    # Construire les jours
    itineraire = []
    idx = 0
    
    # Si l'utilisateur a partagé sa position, on optimise le premier jour
    if user_lat and user_lng and len(unique) > 0:
        # Pour le premier jour, trier les lieux par proximité
        unique_scored = [
            (lieu, haversine_distance(user_lat, user_lng, lieu["lat"], lieu["lng"]))
            for lieu in unique
        ]
        unique_scored.sort(key=lambda x: x[1])
        unique = [lieu for lieu, _ in unique_scored]
    
    for jour_num in range(1, duree + 1):
        etapes = []
        per_day = 4 if profil not in ["senior","pmr"] else 3

        for slot in range(per_day):
            if idx >= len(unique):
                idx = 0  # Recommencer si pas assez de lieux
            lieu = unique[idx]; idx += 1
            heure = HORAIRES[slot] if slot < len(HORAIRES) else "17:00"

            # Adapter conseil santé
            conseil = ""
            if "mobilité réduite" in contraintes_sante.lower() or profil == "pmr":
                conseil = "Accès de plain-pied disponible. Prévoir fauteuil roulant."
            elif "chaleur" in contraintes_sante.lower() or "ombre" in contraintes_sante.lower():
                conseil = "Zone ombragée disponible. Emporter de l'eau."
            elif "cardiaque" in contraintes_sante.lower():
                conseil = "Rythme lent recommandé. Éviter les montées."
            elif "diabétique" in contraintes_sante.lower():
                conseil = "Prévoir une collation. Restaurants à proximité."
            elif profil == "famille":
                conseil = "Espace adapté aux enfants. Aires de jeux proches."
            elif profil == "senior":
                conseil = "Nombreux bancs disponibles. Rythme lent recommandé."

            # Au premier slot du premier jour, utiliser la position utilisateur
            transport_text = tr if slot > 0 else ("votre position" if jour_num == 1 and user_lat and user_lng else "départ hôtel")
            
            etapes.append({
                "heure": heure,
                "nom": lieu["nom"],
                "description_eco": lieu["desc_eco"],
                "transport": transport_text,
                "duree_visite": lieu.get("duree","1h00"),
                "lat": lieu["lat"],
                "lng": lieu["lng"],
                "photo_url": lieu.get("photo",""),
                "conseil_sante": conseil
            })

        itineraire.append({"jour": jour_num, "etapes": etapes})

    # Calculer CO2 selon transport
    co2_map = {"a_pied":4.8,"velo":4.2,"caleche":3.5,"bus":2.1,"moto":1.2,"voiture":0.0}
    co2 = round(co2_map.get(transport, 3.5) * duree, 1)

    return {
        "itineraire": itineraire,
        "co2_economise": co2,
        "message_eco": f"En choisissant {tr} sur {duree} jour(s), vous économisez {co2} kg de CO₂ par rapport à un circuit en taxi. Chaque visite soutient directement l'économie locale de Marrakech."
    }


def generer_itineraire(preferences, duree, contraintes_sante, profil, lieux_disponibles, transport="a_pied", user_lat=None, user_lng=None):
    pmr = "mobilité réduite" in contraintes_sante.lower() or profil == "pmr"

    # ── Essayer l'API Gemini si clé renseignée ──────────────────────────────
    if GEMINI_API_KEY != "COLLE_TA_CLE_ICI":
        user_pos = f"Position utilisateur: {user_lat}, {user_lng}. " if user_lat and user_lng else ""
        payload = {
            "contents": [{"parts": [{"text": f"""
Génère un itinéraire éco-responsable Marrakech en JSON.
{user_pos}
Profil:{profil} | Durée:{duree}j | Intérêts:{preferences} | Transport:{transport}
Contraintes:{contraintes_sante} | PMR:{"oui" if pmr else "non"}

JSON UNIQUEMENT, sans backtick:
{{"itineraire":[{{"jour":1,"etapes":[{{"heure":"09:00","nom":"Lieu","description_eco":"Impact","transport":"{TRANSPORT_LABELS.get(transport,'à pied')}","duree_visite":"1h","lat":31.62,"lng":-7.98,"photo_url":"","conseil_sante":"Conseil"}}]}}],"co2_economise":3.0,"message_eco":"Impact"}}
"""}]}],
            "generationConfig": {"temperature": 0.8, "maxOutputTokens": 2048}
        }
        for tentative in range(3):
            try:
                res = requests.post(GEMINI_URL, json=payload, timeout=25)
                if res.status_code == 429:
                    time.sleep([15, 30, 45][tentative]); continue
                if res.status_code == 200:
                    texte = res.json()["candidates"][0]["content"]["parts"][0]["text"].strip()
                    if "```" in texte:
                        for bloc in texte.split("```"):
                            b = bloc.strip().lstrip("json").strip()
                            if b.startswith("{"): texte = b; break
                    if not texte.startswith("{"): texte = texte[texte.find("{"):]
                    result = json.loads(texte)
                    # Injecter les vraies photos si manquantes
                    for jour in result.get("itineraire", []):
                        for etape in jour.get("etapes", []):
                            if not etape.get("photo_url"):
                                etape["photo_url"] = _find_photo(etape["nom"])
                    print("✅ Réponse Gemini reçue !")
                    return result
            except Exception: pass

    # ── Fallback dynamique ──────────────────────────────────────────────────
    print("⚡ Génération dynamique selon vos préférences")
    return build_demo(preferences, duree, contraintes_sante, profil, transport, user_lat, user_lng)


def _find_photo(nom):
    """Cherche une photo dans la bibliothèque selon le nom du lieu."""
    for lieux_list in LIEUX.values():
        for lieu in lieux_list:
            if lieu["nom"].lower() in nom.lower() or nom.lower() in lieu["nom"].lower():
                return lieu.get("photo", "")
    return ""