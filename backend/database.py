import sqlite3
import hashlib
import time

DB_PATH = "marrakech.db"

def hash_password(password):
    """Hache un mot de passe."""
    return hashlib.sha256(password.encode()).hexdigest()

def get_db_connection():
    """Crée une connexion SQLite avec les paramètres optimisés pour la concurrence."""
    conn = sqlite3.connect(DB_PATH, timeout=10.0)  # Timeout 10 secondes
    conn.row_factory = sqlite3.Row
    # ─ Pragmas pour gérer la concurrence ─
    conn.execute("PRAGMA journal_mode=WAL")        # Write-Ahead Logging
    conn.execute("PRAGMA busy_timeout=5000")       # Attendre 5 secondes si locked
    conn.execute("PRAGMA synchronous=NORMAL")      # Plus rapide, sûr en WAL
    return conn

def init_db():
    conn = get_db_connection()
    cursor = conn.cursor()

    # ─── Table des utilisateurs ─────────────────────────────────────────────
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS utilisateurs (
            id               INTEGER PRIMARY KEY AUTOINCREMENT,
            email            TEXT    UNIQUE NOT NULL,
            password_hash    TEXT    NOT NULL,
            nom              TEXT,
            date_creation    TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # ─── Table des lieux de Marrakech ───────────────────────────────────────
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS lieux (
            id               INTEGER PRIMARY KEY AUTOINCREMENT,
            nom              TEXT    NOT NULL,
            categorie        TEXT,
            description      TEXT,
            lat              REAL,
            lng              REAL,
            accessible_pmr   INTEGER DEFAULT 1,
            ombrage          INTEGER DEFAULT 0,
            photo_url        TEXT,
            eco_score        INTEGER DEFAULT 5
        )
    """)

    # ─── Table des itinéraires sauvegardés ──────────────────────────────────
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS itineraires (
            id                INTEGER PRIMARY KEY AUTOINCREMENT,
            utilisateur_profil TEXT,
            preferences        TEXT,
            duree_jours        INTEGER,
            contraintes_sante  TEXT,
            itineraire_json    TEXT,
            co2_economise      REAL,
            date_creation      TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # ─── Données de base : lieux de Marrakech ───────────────────────────────
    lieux = [
        ("Jardin Majorelle",          "jardin",       "Jardin iconique soutenant la Fondation Berbère et la biodiversité locale",               31.6417, -8.0033, 1, 1, "https://upload.wikimedia.org/wikipedia/commons/thumb/a/a5/Jardin_Majorelle_2.jpg/640px-Jardin_Majorelle_2.jpg", 9),
        ("Palais Bahia",              "histoire",     "Palais du XIXe siècle, patrimoine préservé, revenus directs aux gardiens locaux",        31.6218, -7.9831, 1, 0, "https://upload.wikimedia.org/wikipedia/commons/thumb/2/2e/Bahia_Palace_Marrakesh.jpg/640px-Bahia_Palace_Marrakesh.jpg", 9),
        ("Musée Yves Saint Laurent",  "histoire",     "Musée moderne avec accès PMR complet, soutient les artistes marocains",                  31.6418, -8.0034, 1, 1, "https://upload.wikimedia.org/wikipedia/commons/thumb/4/4e/Muse_YSL_Marrakech.jpg/640px-Muse_YSL_Marrakech.jpg", 7),
        ("Jardins de l'Agdal",        "jardin",       "Jardins royaux historiques irrigués par système traditionnel khettara",                  31.6078, -7.9900, 1, 1, "https://upload.wikimedia.org/wikipedia/commons/thumb/5/5b/Agdal_gardens.jpg/640px-Agdal_gardens.jpg", 10),
        ("Cyber Parc Arsat",          "jardin",       "Jardin public gratuit avec wifi, parfait pour familles et seniors",                      31.6350, -8.0100, 1, 1, "", 9),
        ("Medersa Ben Youssef",       "histoire",     "École coranique médiévale du XIVe siècle, patrimoine UNESCO",                            31.6320, -7.9870, 0, 0, "https://upload.wikimedia.org/wikipedia/commons/thumb/3/3e/Ben_Youssef_Madrasa_Marrakesh.jpg/640px-Ben_Youssef_Madrasa_Marrakesh.jpg", 9),
        ("Musée de Marrakech",        "histoire",     "Musée dans un palais avec larges espaces et exposition d'artisanat local",               31.6308, -7.9875, 1, 1, "", 8),
        ("Souk des Teinturiers",      "artisanat",    "Teinturerie traditionnelle utilisant des colorants naturels, soutien direct aux artisans",31.6315, -7.9860, 0, 0, "", 8),
        ("Place Jemaa el-Fna",        "gastronomie",  "Cuisine de rue locale et authentique, cœur vibrant de la médina",                        31.6258, -7.9892, 0, 0, "https://upload.wikimedia.org/wikipedia/commons/thumb/5/5e/Jemaa_el-Fnaa_at_night.jpg/640px-Jemaa_el-Fnaa_at_night.jpg", 7),
        ("Mellah - Souk des épices",  "artisanat",    "Marché traditionnel soutenant les petits commerçants locaux depuis des siècles",         31.6247, -7.9847, 1, 0, "", 8),
        ("Musée de la Palmeraie",     "histoire",     "Musée en plein air entouré de palmiers, accès PMR facile",                               31.6800, -7.9600, 1, 1, "", 7),
        ("Quartier Gueliz - Galeries","artisanat",    "Galeries d'art locales promouvant les artistes marocains contemporains",                 31.6380, -8.0120, 1, 1, "", 8),
    ]

    cursor.executemany("""
        INSERT OR IGNORE INTO lieux
            (nom, categorie, description, lat, lng, accessible_pmr, ombrage, photo_url, eco_score)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, lieux)

    conn.commit()
    conn.close()
    print("✅ Base de données initialisée avec succès !")


def get_lieux(accessible_pmr=False, ombrage=False, categories=None):
    conn = get_db_connection()
    try:
        query  = "SELECT * FROM lieux WHERE 1=1"
        params = []

        if accessible_pmr:
            query += " AND accessible_pmr = 1"
        if ombrage:
            query += " AND ombrage = 1"
        if categories:
            placeholders = ",".join(["?" for _ in categories])
            query += f" AND categorie IN ({placeholders})"
            params.extend(categories)

        cursor = conn.cursor()
        cursor.execute(query, params)
        lieux = [dict(row) for row in cursor.fetchall()]
        return lieux
    finally:
        conn.close()


def save_itineraire(profil, preferences, duree, contraintes, itineraire_json, co2):
    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO itineraires
                (utilisateur_profil, preferences, duree_jours, contraintes_sante, itineraire_json, co2_economise)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (profil, preferences, duree, contraintes, itineraire_json, co2))
        conn.commit()
    finally:
        conn.close()


# ─── AUTHENTIFICATION ────────────────────────────────────────────────────────
def creer_utilisateur(email, password, nom=""):
    """Crée un nouvel utilisateur. Retourne (success, message)"""
    conn = get_db_connection()
    try:
        password_hash = hash_password(password)
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO utilisateurs (email, password_hash, nom)
            VALUES (?, ?, ?)
        """, (email, password_hash, nom))
        conn.commit()
        return (True, "Utilisateur créé avec succès")
    except sqlite3.IntegrityError:
        return (False, "Cet e-mail existe déjà")
    except Exception as e:
        return (False, str(e))
    finally:
        conn.close()


def authentifier_utilisateur(email, password):
    """Authentifie un utilisateur. Retourne (success, user_id, message)"""
    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT id, password_hash, nom FROM utilisateurs WHERE email=?", (email,))
        user = cursor.fetchone()
        
        if not user:
            return (False, None, "E-mail ou mot de passe incorrect")
        
        if user['password_hash'] != hash_password(password):
            return (False, None, "E-mail ou mot de passe incorrect")
        
        return (True, user['id'], f"Bienvenue {user['nom'] or email}")
    finally:
        conn.close()


def get_utilisateur_by_id(user_id):
    """Récupère les infos d'un utilisateur par son ID."""
    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT id, email, nom FROM utilisateurs WHERE id=?", (user_id,))
        user = cursor.fetchone()
        return dict(user) if user else None
    finally:
        conn.close()


# Test rapide
if __name__ == "__main__":
    init_db()
    lieux = get_lieux()
    print(f"📍 {len(lieux)} lieux chargés depuis la base de données")
