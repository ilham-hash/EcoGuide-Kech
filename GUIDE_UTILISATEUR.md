# 🗺️ Marrakech Éco-Guide IA — Guide d'utilisation

## ✨ Nouvelles fonctionnalités implémentées

### 1. **Authentification utilisateur** 🔐
- **Page de connexion/inscription** : Accédez à `http://localhost:8080/auth.html`
- Créez un compte avec votre email et mot de passe
- Vos itinéraires sont personnalisés selon votre profil

### 2. **Géolocalisation** 📍
- L'app demande votre permission pour accéder à votre position GPS
- Le circuit commence automatiquement depuis **votre position actuelle**
- Les lieux sont triés par proximité pour un parcours naturel
- Si la géolocalisation est désactivée, Marrakech est utilisée par défaut

### 3. **Images des étapes** 🖼️
- Chaque lieu dans votre itinéraire affiche une photo réelle
- Les images s'affichent à côté de chaque étape pour une meilleure visualisation
- Si une image ne se charge pas, un emoji placeholder s'affiche

---

## 🚀 Démarrage rapide

### Backend
```bash
cd backend
python app.py
# Le serveur démarre sur http://localhost:5000
```

### Frontend
```bash
cd frontend
python -m http.server 8080
# Ouvrez http://localhost:8080/auth.html
```

---

## 📱 Étapes d'utilisation

1. **S'inscrire ou se connecter**
   - Allez sur `http://localhost:8080/auth.html`
   - Créez un compte ou connectez-vous

2. **Autoriser la géolocalisation**
   - Une popup vous demande de permettre l'accès à votre position
   - Cliquez sur "Autoriser"

3. **Créer votre circuit**
   - Sélectionnez votre profil (Solo, Famille, Senior, PMR, Femme solo)
   - Choisissez vos intérêts (Artisanat, Jardins, Histoire, etc.)
   - Sélectionnez la durée (1-5 jours)
   - Choisissez votre mode de transport
   - Cliquez sur "Générer mon circuit"

4. **Consulter votre itinéraire**
   - Voyez la carte interactive avec les étapes
   - Lisez l'itinéraire détaillé avec les photos de chaque lieu
   - Activez l'audio-guide si souhaité

5. **Se déconnecter**
   - Cliquez sur le bouton "Déconnexion" en haut à droite

---

## 🛠️ Architecture technique

### Backend (`backend/`)
- **app.py** : Routes Flask pour authentification et itinéraires
  - `POST /api/auth/signup` : Créer un compte
  - `POST /api/auth/login` : Se connecter
  - `POST /api/generer-itineraire` : Générer un circuit (avec position GPS)
  
- **database.py** : Gestion SQLite
  - Table `utilisateurs` : Stockage des comptes
  - Table `lieux` : Points d'intérêt à Marrakech
  - Table `itineraires` : Circuits générés

- **gemini_service.py** : Intégration Gemini IA
  - Optimise les trajets selon la position utilisateur (distance)
  - Génère des descriptions écologiques

### Frontend (`frontend/`)
- **auth.html** : Page d'authentification (login/signup)
- **index.html** : Interface principale
- **app.js** : Logique JavaScript
  - Géolocalisation via Navigator API
  - Envoi de la position GPS au backend
  - Affichage des images des lieux
  
- **style.css** : Design Marrakech luxe

---

## 🔑 Variables d'environnement

### Backend
- `GEMINI_API_KEY` : Clé API Google Gemini (dans `gemini_service.py`)
  - Remplacez `"COLLE_TA_CLE_ICI"` par votre vraie clé

### Frontend
- `API_URL = 'http://localhost:5000'` : URL du serveur backend

---

## 📊 Flux de données

```
[Utilisateur] 
    ↓
[auth.html] → Login/Signup → [app.py /auth/login] → SQLite
    ↓
[index.html] → Géolocalisation GPS
    ↓
[app.js] → POST /generer-itineraire + {lat, lng}
    ↓
[app.py] → gemini_service.py → optimise trajet par proximité
    ↓
[Base de lieux] → calcul distance Haversine
    ↓
[Itinéraire JSON] → affichage des photos + étapes
```

---

## 🐛 Dépannage

### API Gemini ne répond pas
- Vérifiez que `GEMINI_API_KEY` est correctement configurée
- L'app utilisera un fallback dynamique en cas d'erreur

### Position GPS non détectée
- Vérifiez les permissions du navigateur
- Marrakech (31.6295, -7.9811) sera utilisée par défaut

### Images ne s'affichent pas
- Vérifiez la connexion internet (images depuis Wikimedia)
- Les emojis placeholder s'afficheront sinon

### Erreur "Impossible de contacter le serveur"
- Vérifiez que Flask tourne : `python app.py` dans `backend/`
- Vérifiez que le frontend est sur le bon port : `python -m http.server 8080`

---

## ✅ Checklist de fonctionnalités

- ✅ Authentification utilisateur (login/signup)
- ✅ Geolocalisation GPS
- ✅ Trajet optimisé depuis votre position
- ✅ Images des lieux étape par étape
- ✅ Multilingue (FR, EN, AR)
- ✅ Support pour profils spécialisés (PMR, Senior, Familles)
- ✅ Calcul CO2 selon transport
- ✅ Audio-guide sur demande
- ✅ Sauvegarde des itinéraires

---

## 📞 Support

Pour toute question ou bug, vérifiez :
1. Les logs de la console (F12 dans le navigateur)
2. La console Python du backend
3. La base de données SQLite dans `backend/marrakech.db`

Bon voyage virtuel à Marrakech ! 🎉
