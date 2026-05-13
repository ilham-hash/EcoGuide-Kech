from flask import Flask, request, jsonify, session
from flask_cors import CORS
from database import (
    init_db, get_lieux, save_itineraire,
    creer_utilisateur, authentifier_utilisateur, get_utilisateur_by_id, hash_password
)
from gemini_service import generer_itineraire
import json
import secrets

app = Flask(__name__)
CORS(app, supports_credentials=True)
app.secret_key = secrets.token_hex(16)
init_db()


# ════════════════════════════════════════════════════════════════════════════
#  AUTHENTIFICATION
# ════════════════════════════════════════════════════════════════════════════

@app.route("/api/auth/signup", methods=["POST"])
def api_signup():
    """Créer un nouvel utilisateur"""
    data = request.json
    email = data.get("email", "").strip()
    password = data.get("password", "")
    nom = data.get("nom", "").strip()
    
    if not email or not password:
        return jsonify({"error": "Email et mot de passe requis"}), 400
    
    if len(password) < 6:
        return jsonify({"error": "Mot de passe minimum 6 caractères"}), 400
    
    success, message = creer_utilisateur(email, password, nom)
    if success:
        return jsonify({"success": True, "message": message}), 201
    else:
        return jsonify({"error": message}), 400


@app.route("/api/auth/login", methods=["POST"])
def api_login():
    """Authentifier un utilisateur"""
    data = request.json
    email = data.get("email", "").strip()
    password = data.get("password", "")
    
    if not email or not password:
        return jsonify({"error": "Email et mot de passe requis"}), 400
    
    success, user_id, message = authentifier_utilisateur(email, password)
    if success:
        session['user_id'] = user_id
        user = get_utilisateur_by_id(user_id)
        return jsonify({
            "success": True,
            "message": message,
            "user": user
        }), 200
    else:
        return jsonify({"error": message}), 401


@app.route("/api/auth/logout", methods=["POST"])
def api_logout():
    """Déconnecter l'utilisateur"""
    session.pop('user_id', None)
    return jsonify({"success": True, "message": "Déconnecté"}), 200


@app.route("/api/auth/me", methods=["GET"])
def api_me():
    """Récupérer les infos de l'utilisateur courant"""
    user_id = session.get('user_id')
    if not user_id:
        return jsonify({"error": "Non authentifié"}), 401
    
    user = get_utilisateur_by_id(user_id)
    if not user:
        return jsonify({"error": "Utilisateur non trouvé"}), 404
    
    return jsonify(user), 200


# ════════════════════════════════════════════════════════════════════════════
#  ITINÉRAIRES
# ════════════════════════════════════════════════════════════════════════════

@app.route("/api/generer-itineraire", methods=["POST"])
def api_generer():
    data = request.json

    preferences       = data.get("preferences", [])
    duree             = data.get("duree", 1)
    contraintes       = data.get("contraintes_sante", "")
    profil            = data.get("profil", "touriste")
    transport         = data.get("transport", "a_pied")
    user_lat          = data.get("user_lat")  # Position de l'utilisateur
    user_lng          = data.get("user_lng")  # Position de l'utilisateur

    pmr   = "mobilité réduite" in contraintes.lower() or profil == "pmr"
    ombre = "ombre" in contraintes.lower() or profil == "senior"

    lieux = get_lieux(
        accessible_pmr=pmr,
        ombrage=ombre,
        categories=preferences if preferences else None
    )
    if not lieux:
        lieux = get_lieux(accessible_pmr=pmr)

    # Passer le transport et la position au service IA
    resultat = generer_itineraire(
        preferences, duree, contraintes, profil, lieux, transport,
        user_lat=user_lat, user_lng=user_lng
    )

    if "error" not in resultat:
        save_itineraire(
            profil,
            json.dumps(preferences, ensure_ascii=False),
            duree, contraintes,
            json.dumps(resultat, ensure_ascii=False),
            resultat.get("co2_economise", 0)
        )

    return jsonify(resultat)


@app.route("/api/lieux", methods=["GET"])
def api_lieux():
    return jsonify(get_lieux())


if __name__ == "__main__":
    print("🚀 Serveur Marrakech Éco-Guide démarré !")
    print("📡 http://localhost:5000")
    app.run(debug=True, port=5000)