// ════════════════════════════════════════════════════════════════════════════
//  MARRAKECH ÉCO-GUIDE IA — app.js
//  Connecté au backend Flask sur http://localhost:5000
// ════════════════════════════════════════════════════════════════════════════

// ── VÉRIFICATION AUTHENTIFICATION ─────────────────────────────────────────
window.addEventListener('DOMContentLoaded', function() {
  const isAuthenticated = localStorage.getItem('isAuthenticated');
  if (!isAuthenticated) {
    window.location.href = 'auth.html';
    return;
  }
  
  // Charger les infos utilisateur
  const user = JSON.parse(localStorage.getItem('user') || '{}');
  if (user.nom) {
    console.log('👤 Connecté en tant que:', user.nom);
  }
  
  // Demander la géolocalisation
  requestUserLocation();
});

const API_URL = 'http://localhost:5000';

// ── Photos de référence pour les lieux principaux ───────────────────────────
const PHOTOS = {
  'Jardin Majorelle':         'https://upload.wikimedia.org/wikipedia/commons/thumb/a/a5/Jardin_Majorelle_2.jpg/480px-Jardin_Majorelle_2.jpg',
  'Palais Bahia':             'https://upload.wikimedia.org/wikipedia/commons/thumb/2/2e/Bahia_Palace_Marrakesh.jpg/480px-Bahia_Palace_Marrakesh.jpg',
  'Medersa Ben Youssef':      'https://upload.wikimedia.org/wikipedia/commons/thumb/3/3e/Ben_Youssef_Madrasa_Marrakesh.jpg/480px-Ben_Youssef_Madrasa_Marrakesh.jpg',
  "Place Jemaa el-Fna":       'https://upload.wikimedia.org/wikipedia/commons/thumb/5/5e/Jemaa_el-Fnaa_at_night.jpg/480px-Jemaa_el-Fnaa_at_night.jpg',
  'Musée Yves Saint Laurent':  'https://upload.wikimedia.org/wikipedia/commons/thumb/e/e4/Muse_YSL_Marrakech_2017.jpg/480px-Muse_YSL_Marrakech_2017.jpg',
};

const DAY_COLORS = ['#1a5c38','#c9973a','#b85c38','#457b9d','#7b2d8b'];

// ── State ────────────────────────────────────────────────────────────────────
let selectedProfile = 'touriste';
let selectedTransport = 'a_pied';
let leafletMap        = null;
let audioText         = '';
let isPlaying         = false;
let currentLang       = 'fr';
let countdownInterval = null;   // pour le timer anti-429
let userLat           = null;   // Position GPS utilisateur
let userLng           = null;   // Position GPS utilisateur

// ════════════════════════════════════════════════════════════════════════════
//  GÉOLOCALISATION
// ════════════════════════════════════════════════════════════════════════════
function requestUserLocation() {
  if (navigator.geolocation) {
    navigator.geolocation.getCurrentPosition(
      position => {
        userLat = position.coords.latitude;
        userLng = position.coords.longitude;
        console.log('📍 Position GPS obtenue:', userLat, userLng);
      },
      error => {
        console.log('⚠️ Géolocalisation non autorisée ou indisponible');
        // Fallback sur Marrakech si pas de position
        userLat = 31.6295;
        userLng = -7.9811;
      },
      { timeout: 5000, enableHighAccuracy: false }
    );
  }
}

// ════════════════════════════════════════════════════════════════════════════
//  LOGOUT
// ════════════════════════════════════════════════════════════════════════════
function logout() {
  localStorage.removeItem('isAuthenticated');
  localStorage.removeItem('user');
  window.location.href = 'auth.html';
}

// ════════════════════════════════════════════════════════════════════════════
//  TRANSLATIONS
// ════════════════════════════════════════════════════════════════════════════
const T = {
  fr: {
    'app-title':'Marrakech Éco-Guide IA','app-sub':'CIRCUIT RESPONSABLE · INCLUSIF · INTELLIGENT',
    'app-desc':'Votre guide propulsé par Gemini IA pour découvrir Marrakech de manière éco-responsable',
    's1':'Lieux curatés','s2':'Profils inclusifs','s3':'Impact positif',
    'form-title':'🎯 Personnalisez votre circuit','lbl-profile':'Profil voyageur',
    'p1':'Solo','p2':'Famille','p3':'Senior','p4':'PMR','p5':'Femme solo',
    'lbl-interests':"Centres d'intérêt",
    'i1':'Artisanat','i2':'Jardins','i3':'Histoire','i4':'Gastronomie','i5':'Nature','i6':'Musées',
    'lbl-duree':'Durée du séjour','lbl-health':'Santé & Accessibilité',
    'ph-health':"ex: mobilité réduite, besoin d'ombre...",
    'hint-health':'Mentionnez "mobilité réduite" pour exclure les zones à escaliers',
    'o1':'Adaptation météo','o1d':'Activités intérieures entre 12h-16h',
    'o2':'Green Route','o2d':'Marche, calèche, bus local uniquement',
    'o3':'Assistant vocal','o3d':'Lecture audio pour malvoyants',
    'btn-gen':'Générer mon circuit éco-responsable',
    'co2-title':'Impact Écologique de votre Circuit',
    'c1':'kg CO₂ économisé','c2':'étapes au total','c3':'Green Route',
    'map-title':'🗺️ Carte du Circuit','map-tip':'Cliquez sur les marqueurs pour voir les détails',
    'itin-title':'📅 Votre Itinéraire Détaillé',
    'urg-title':'🚨 Numéros d\'Urgence — Marrakech',
    'u1':'SAMU','u2':'Police','u3':'Pompiers','u4':'Taxi','u5':'CHU Mohammed VI',
    'tr-title':'🚌 Transports Éco-Responsables',
    't1':'Bus ALSA Marrakech','t1d':'Lignes fréquentes · Départ Jemaa el-Fna',
    't2':'Calèche Traditionnelle','t2d':'Circuit médina · 0 émission CO₂',
    't3':'Petit Taxi Rouge','t3d':'Trajets courts · Demander le compteur',
    'audio-btn':'Audio Guide','err-title':'Erreur',
    'load1':"L'IA analyse vos préférences...",'load2':'Gemini prépare votre circuit sur mesure',
    'quota-title':'⏳ Quota API atteint',
    'quota-sub':"L'IA réfléchit, merci de patienter",
    'jour':'Jour','jours':'jours',
  },
  en: {
    'app-title':'Marrakech Eco-Guide AI','app-sub':'RESPONSIBLE · INCLUSIVE · INTELLIGENT',
    'app-desc':'Your personal guide powered by Gemini AI to discover Marrakech in an eco-responsible way',
    's1':'Curated places','s2':'Inclusive profiles','s3':'Positive impact',
    'form-title':'🎯 Customize your route','lbl-profile':'Traveler profile',
    'p1':'Solo','p2':'Family','p3':'Senior','p4':'Reduced mobility','p5':'Solo woman',
    'lbl-interests':'Interests',
    'i1':'Crafts','i2':'Gardens','i3':'History','i4':'Food','i5':'Nature','i6':'Museums',
    'lbl-duree':'Length of stay','lbl-health':'Health & Accessibility',
    'ph-health':'e.g.: limited mobility, need shade, allergy...',
    'hint-health':'Mention "limited mobility" to exclude areas with stairs',
    'o1':'Weather adaptation','o1d':'Shaded activities between 12pm-4pm',
    'o2':'Green Route','o2d':'Walking, carriage, local bus only',
    'o3':'Voice assistant','o3d':'Audio reading for visually impaired',
    'btn-gen':'Generate my eco-responsible circuit',
    'co2-title':'Ecological Impact of your Route',
    'c1':'kg CO₂ saved','c2':'total stops','c3':'Green Route',
    'map-title':'🗺️ Circuit Map','map-tip':'Click on markers to see details of each step',
    'itin-title':'📅 Your Detailed Itinerary',
    'urg-title':'🚨 Emergency Numbers — Marrakech',
    'u1':'Emergency','u2':'Police','u3':'Fire','u4':'Taxi','u5':'CHU Hospital',
    'tr-title':'🚌 Eco-Friendly Transport',
    't1':'ALSA Marrakech Bus','t1d':'Frequent lines · From Jemaa el-Fna',
    't2':'Traditional Carriage','t2d':'Medina circuit · Zero CO₂',
    't3':'Red Petit Taxi','t3d':'Short trips · Always ask for meter',
    'audio-btn':'Audio Guide','err-title':'Error',
    'load1':'AI is analyzing your preferences...','load2':'Gemini is preparing your custom route',
    'quota-title':'⏳ API quota reached',
    'quota-sub':'AI is thinking, please wait',
    'jour':'Day','jours':'days',
  },
  ar: {
    'app-title':'دليل مراكش الإيكولوجي الذكي','app-sub':'جولة مسؤولة · شاملة · ذكية',
    'app-desc':'دليلك الشخصي المدعوم بالذكاء الاصطناعي Gemini لاكتشاف مراكش بطريقة مسؤولة بيئياً',
    's1':'أماكن مختارة','s2':'ملفات شاملة','s3':'تأثير إيجابي',
    'form-title':'🎯 خصص مسارك','lbl-profile':'ملف المسافر',
    'p1':'منفرد','p2':'عائلة','p3':'كبار السن','p4':'محدودو الحركة','p5':'سيدة منفردة',
    'lbl-interests':'اهتمامات',
    'i1':'الحرف اليدوية','i2':'الحدائق','i3':'التاريخ','i4':'المطبخ','i5':'الطبيعة','i6':'المتاحف',
    'lbl-duree':'مدة الإقامة','lbl-health':'الصحة وإمكانية الوصول',
    'ph-health':'مثال: إعاقة حركية، الحاجة إلى ظل...',
    'hint-health':'اذكر "إعاقة حركية" لاستبعاد المناطق ذات السلالم',
    'o1':'التكيف مع الطقس','o1d':'أنشطة مظللة بين 12 و16 ساعة',
    'o2':'مسار أخضر','o2d':'المشي والعربة والحافلة فقط',
    'o3':'المساعد الصوتي','o3d':'قراءة صوتية لضعاف البصر',
    'btn-gen':'إنشاء مسار سياحي مسؤول بيئياً',
    'co2-title':'الأثر البيئي لمسارك',
    'c1':'كغ CO₂ موفر','c2':'محطات إجمالية','c3':'مسار أخضر',
    'map-title':'🗺️ خريطة المسار','map-tip':'انقر على العلامات لرؤية تفاصيل كل محطة',
    'itin-title':'📅 برنامجك التفصيلي',
    'urg-title':'🚨 أرقام الطوارئ — مراكش',
    'u1':'الإسعاف','u2':'الشرطة','u3':'المطافئ','u4':'تاكسي','u5':'المستشفى الجامعي',
    'tr-title':'🚌 وسائل النقل الصديقة للبيئة',
    't1':'حافلة ALSA مراكش','t1d':'خطوط متكررة · من ساحة جامع الفنا',
    't2':'العربة التقليدية','t2d':'جولة المدينة القديمة · بدون انبعاثات',
    't3':'تاكسي أحمر صغير','t3d':'رحلات قصيرة · اطلب دائماً العداد',
    'audio-btn':'الدليل الصوتي','err-title':'خطأ',
    'load1':'الذكاء الاصطناعي يحلل تفضيلاتك...','load2':'يُعِدّ Gemini مسارك المخصص',
    'quota-title':'⏳ تم استنفاد حصة API',
    'quota-sub':'الذكاء الاصطناعي يفكر، يرجى الانتظار',
    'jour':'يوم','jours':'أيام',
  }
};

function t(key) { return T[currentLang]?.[key] ?? T.fr[key] ?? key; }

// ════════════════════════════════════════════════════════════════════════════
//  LANGUAGE SWITCHER
// ════════════════════════════════════════════════════════════════════════════
function setLang(lang) {
  currentLang = lang;
  const isAr = lang === 'ar';
  document.documentElement.setAttribute('lang', lang);
  document.documentElement.setAttribute('dir', isAr ? 'rtl' : 'ltr');

  document.querySelectorAll('.lang-btn').forEach(b => {
    const match = b.textContent.trim() === lang.toUpperCase()
      || (lang === 'ar' && b.textContent.trim() === 'ع');
    b.classList.toggle('active', match);
  });

  document.querySelectorAll('[data-i18n]').forEach(el => {
    const k = el.getAttribute('data-i18n');
    if (T[lang]?.[k]) el.textContent = T[lang][k];
  });
  document.querySelectorAll('[data-i18n-ph]').forEach(el => {
    const k = el.getAttribute('data-i18n-ph');
    if (T[lang]?.[k]) el.placeholder = T[lang][k];
  });
  updateDuree(document.getElementById('duree').value);
}

// ════════════════════════════════════════════════════════════════════════════
//  FORM HELPERS
// ════════════════════════════════════════════════════════════════════════════
function selectProfile(el) {
  document.querySelectorAll('.profile-card').forEach(c => c.classList.remove('selected'));
  el.classList.add('selected');
  selectedProfile = el.dataset.v;
}

function toggleChip(el) { el.classList.toggle('selected'); }

function selectTransport(el) {
  document.querySelectorAll('.transport-card').forEach(c => c.classList.remove('selected'));
  el.classList.add('selected');
  selectedTransport = el.dataset.v;

  // Update hint message based on eco level
  const hints = {
    a_pied:  { fr:'🌿 Excellent choix ! 0 émission CO₂', en:'🌿 Excellent! Zero CO₂ emissions', ar:'🌿 ممتاز! صفر انبعاثات' },
    velo:    { fr:'🌿 Parfait ! Zéro émission et bonne santé', en:'🌿 Perfect! Zero emission & healthy', ar:'🌿 مثالي! صفر انبعاثات وصحي' },
    caleche: { fr:'🌿 Traditionnel et zéro émission !', en:'🌿 Traditional and zero emission!', ar:'🌿 تقليدي وبدون انبعاثات!' },
    bus:     { fr:'🟡 Bon choix, faibles émissions partagées', en:'🟡 Good choice, low shared emissions', ar:'🟡 خيار جيد، انبعاثات منخفضة مشتركة' },
    moto:    { fr:'🟠 Émissions modérées — pensez au covoiturage', en:'🟠 Moderate emissions — consider sharing', ar:'🟠 انبعاثات معتدلة' },
    voiture: { fr:'🔴 CO₂ élevé — votre score éco sera réduit', en:'🔴 High CO₂ — your eco score will be lower', ar:'🔴 انبعاثات عالية — سينخفض مؤشرك البيئي' }
  };
  const hint = hints[selectedTransport]?.[currentLang] || hints[selectedTransport]?.fr || '';
  const el2 = document.getElementById('transport-hint');
  if (el2) el2.textContent = hint;

  // Update badge in results
  const badges = { a_pied:'🚶', velo:'🚲', caleche:'🐎', bus:'🚌', moto:'🛵', voiture:'🚗' };
  const badge = document.getElementById('transport-badge');
  if (badge) badge.textContent = badges[selectedTransport] || '🚶';
}

function getHealthConstraints() {
  const checked = [...document.querySelectorAll('.health-cb:checked')].map(c => c.value);
  const extra   = document.getElementById('contraintes-extra')?.value?.trim() || '';
  return [...checked, ...(extra ? [extra] : [])].join(', ');
}


function updateDuree(v) {
  document.getElementById('duree-label').textContent =
    v + ' ' + (parseInt(v) > 1 ? t('jours') : t('jour'));
}

function getChips() {
  return [...document.querySelectorAll('.chip.selected')].map(c => c.dataset.v);
}

// ════════════════════════════════════════════════════════════════════════════
//  MAIN GENERATE FUNCTION
// ════════════════════════════════════════════════════════════════════════════
async function generateRoute() {
  const duree       = parseInt(document.getElementById('duree').value);
  const contraintes = getHealthConstraints();
  const preferences = getChips();

  // UI reset
  setLoading(true, false);
  hideError();
  document.getElementById('results').classList.add('hidden');
  document.getElementById('audio-fab').style.display = 'none';

  // Lancer le countdown anti-429 après 8 secondes si toujours en chargement
  const quotaTimer = setTimeout(() => setLoading(true, true), 8000);

  try {
    const res = await fetch(`${API_URL}/api/generer-itineraire`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      credentials: 'include',
      body: JSON.stringify({
        profil: selectedProfile,
        duree,
        contraintes_sante: contraintes,
        preferences,
        transport: selectedTransport,
        user_lat: userLat,
        user_lng: userLng
      })
    });

    clearTimeout(quotaTimer);
    const data = await res.json();
    setLoading(false);

    if (data.error) { showError(data.error); return; }

    renderResults(data);

  } catch (err) {
    clearTimeout(quotaTimer);
    setLoading(false);
    showError(
      currentLang === 'ar'
        ? '❌ تعذر الاتصال بالخادم. تأكد من تشغيل Flask: python app.py'
        : currentLang === 'en'
          ? '❌ Cannot reach server. Make sure Flask is running: python app.py'
          : '❌ Impossible de contacter le serveur. Vérifiez que Flask tourne : python app.py'
    );
  }
}

// ════════════════════════════════════════════════════════════════════════════
//  RENDER ALL RESULTS
// ════════════════════════════════════════════════════════════════════════════
function renderResults(data) {
  const totalSteps = data.itineraire.reduce((a, j) => a + j.etapes.length, 0);
  const co2 = data.co2_economise || 0;

  document.getElementById('results').classList.remove('hidden');

  // CO2
  document.getElementById('co2-text').textContent =
    `✅ ${co2} ${t('c1')} · ${totalSteps} ${t('c2')}`;
  document.getElementById('eco-msg').textContent   = data.message_eco || '';
  document.getElementById('co2-num').textContent   = co2;
  document.getElementById('steps-num').textContent = totalSteps;
  setTimeout(() => {
    document.getElementById('co2-fill').style.width = Math.min((co2 / 8) * 100, 100) + '%';
  }, 400);

  renderMap(data.itineraire);
  renderItinerary(data.itineraire);

  if (document.getElementById('opt-audio').checked) {
    buildAudioText(data);
    document.getElementById('audio-fab').style.display = 'flex';
  }

  setTimeout(() => {
    document.getElementById('results').scrollIntoView({ behavior: 'smooth', block: 'start' });
  }, 100);
}

// ════════════════════════════════════════════════════════════════════════════
//  LEAFLET MAP
// ════════════════════════════════════════════════════════════════════════════
function renderMap(jours) {
  if (leafletMap) { leafletMap.remove(); leafletMap = null; }

  leafletMap = L.map('map').setView([31.6295, -7.9811], 14);
  L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
    attribution: '© OpenStreetMap contributors'
  }).addTo(leafletMap);

  const allPts = [];

  jours.forEach((jour, j) => {
    const color  = DAY_COLORS[j % DAY_COLORS.length];
    const coords = [];

    jour.etapes.forEach(etape => {
      if (!etape.lat || !etape.lng) return;

      const marker = L.circleMarker([etape.lat, etape.lng], {
        radius: 13, fillColor: color, color: '#fff', weight: 3, fillOpacity: 0.92
      }).addTo(leafletMap);

      marker.bindPopup(`
        <div style="font-family:'Nunito',sans-serif;min-width:210px;padding:4px">
          <b style="color:${color};font-size:14px">📍 ${etape.nom}</b><br/>
          <span style="font-size:12px;color:#666">🕐 ${t('jour')} ${jour.jour} — ${etape.heure} (${etape.duree_visite})</span><br/>
          <em style="font-size:12px;color:#444;display:block;margin-top:5px;line-height:1.4">🌿 ${etape.description_eco}</em>
          <span style="font-size:11px;color:#888;display:block;margin-top:5px">🚶 ${etape.transport}</span>
        </div>
      `);

      coords.push([etape.lat, etape.lng]);
      allPts.push([etape.lat, etape.lng]);
    });

    if (coords.length > 1) {
      L.polyline(coords, { color, weight: 3.5, opacity: 0.7, dashArray: '8,6' }).addTo(leafletMap);
    }
  });

  if (allPts.length > 0) leafletMap.fitBounds(allPts, { padding: [32, 32] });

  // ── Position actuelle de l'utilisateur ──────────────────────────────────
  if (navigator.geolocation) {
    navigator.geolocation.getCurrentPosition(
      pos => {
        const userLat = pos.coords.latitude;
        const userLng = pos.coords.longitude;
        // Icône personnalisée position utilisateur
        const userIcon = L.divIcon({
          className: '',
          html: `<div style="
            background:#2563eb;color:white;border:3px solid white;
            width:36px;height:36px;border-radius:50%;
            display:flex;align-items:center;justify-content:center;
            font-size:16px;box-shadow:0 3px 12px rgba(37,99,235,0.5);
          ">📍</div>`,
          iconSize: [36, 36], iconAnchor: [18, 18]
        });
        L.marker([userLat, userLng], { icon: userIcon })
          .addTo(leafletMap)
          .bindPopup(`<b style="color:#2563eb">📍 Votre position actuelle</b>`);
      },
      () => console.log('Géolocalisation refusée ou indisponible')
    );
  }
}

// ════════════════════════════════════════════════════════════════════════════
//  ITINERARY CARDS
// ════════════════════════════════════════════════════════════════════════════
function renderItinerary(jours) {
  const container = document.getElementById('itin-container');
  container.innerHTML = '';

  jours.forEach((jour, j) => {
    const color = DAY_COLORS[j % DAY_COLORS.length];
    const wrap  = document.createElement('div');
    wrap.className = 'day-wrap fade-in';
    wrap.style.animationDelay = (j * 0.12) + 's';

    let html = `
      <div class="day-header">
        <span class="day-pill" style="background:${color};color:${color==='#c9973a'?'#0b2318':'white'}">
          ${t('jour')} ${jour.jour}
        </span>
        <div class="day-line" style="background:linear-gradient(90deg,${color}50,transparent)"></div>
      </div>`;

    jour.etapes.forEach(etape => {
      const photo = etape.photo_url || PHOTOS[etape.nom] || '';
      const imgBlock = photo
        ? `<div class="step-img-wrap">
             <img class="step-img" src="${photo}" alt="${etape.nom}"
               onerror="this.style.display='none';this.nextElementSibling.style.display='flex'">
             <div class="step-img-ph" style="display:none;background:linear-gradient(135deg,#d8f3dc,#b7e4c7)">🌿</div>
           </div>`
        : `<div class="step-img-ph" style="background:linear-gradient(135deg,#d8f3dc,#b7e4c7)">🌿</div>`;

      html += `
        <div class="step-card" style="border-left:4px solid ${color}">
          ${imgBlock}
          <div class="step-body">
            <div class="step-top">
              <div>
                <span class="step-time">${etape.heure}</span>
                <div class="step-name">${etape.nom}</div>
              </div>
              <span class="step-dur" style="background:${color}18;color:${color};border:1px solid ${color}40">
                ⏱ ${etape.duree_visite}
              </span>
            </div>
            <p class="step-eco">🌿 ${etape.description_eco}</p>
            <div class="step-footer">
              <span>🚶 ${etape.transport}</span>
              ${etape.conseil_sante ? `<span class="step-health">💊 ${etape.conseil_sante}</span>` : ''}
            </div>
          </div>
        </div>`;
    });

    wrap.innerHTML = html;
    container.appendChild(wrap);
  });
}

// ════════════════════════════════════════════════════════════════════════════
//  AUDIO GUIDE — Web Speech API
// ════════════════════════════════════════════════════════════════════════════
function buildAudioText(data) {
  const lang = currentLang;
  let text = lang === 'ar'
    ? 'مرحباً بك في دليل مراكش السياحي. '
    : lang === 'en'
      ? 'Welcome to your Marrakech audio guide. '
      : 'Bienvenue dans votre audio-guide de Marrakech. ';

  data.itineraire.forEach(jour => {
    text += `${t('jour')} ${jour.jour}. `;
    jour.etapes.forEach(e => {
      const at        = lang==='ar'?'في الساعة' : lang==='en'?'At'              : 'À';
      const visit     = lang==='ar'?'زيارة'     : lang==='en'?'visit'           : 'visite de';
      const transport = lang==='ar'?'التنقل:'   : lang==='en'?'Transport:'      : 'Transport :';
      text += `${at} ${e.heure}, ${visit} ${e.nom}. ${e.description_eco}. ${transport} ${e.transport}. `;
      if (e.conseil_sante) text += `${e.conseil_sante}. `;
    });
  });

  text += data.message_eco || '';
  audioText = text;
}

function toggleAudio() {
  if (!('speechSynthesis' in window)) {
    alert('Votre navigateur ne supporte pas la synthèse vocale.');
    return;
  }

  const fab = document.getElementById('audio-fab');

  if (isPlaying) {
    window.speechSynthesis.cancel();
    isPlaying = false;
    fab.classList.remove('playing');
    document.getElementById('audio-icon').textContent = '🔊';
    document.getElementById('audio-lbl').textContent  = t('audio-btn');
    return;
  }

  const u   = new SpeechSynthesisUtterance(audioText);
  u.lang    = { fr:'fr-FR', en:'en-US', ar:'ar-SA' }[currentLang] || 'fr-FR';
  u.rate    = 0.88;
  u.pitch   = 1.05;

  u.onstart = () => {
    isPlaying = true;
    fab.classList.add('playing');
    document.getElementById('audio-icon').textContent = '⏹';
    document.getElementById('audio-lbl').textContent  =
      currentLang==='ar'?'إيقاف':currentLang==='en'?'Stop':'Arrêter';
  };
  u.onend = u.onerror = () => {
    isPlaying = false;
    fab.classList.remove('playing');
    document.getElementById('audio-icon').textContent = '🔊';
    document.getElementById('audio-lbl').textContent  = t('audio-btn');
  };

  window.speechSynthesis.speak(u);
}

// ════════════════════════════════════════════════════════════════════════════
//  UI HELPERS
// ════════════════════════════════════════════════════════════════════════════

// ── setLoading : on=afficher, quotaMode=afficher le countdown anti-429 ───────
function setLoading(on, quotaMode = false) {
  document.getElementById('loading').classList.toggle('hidden', !on);
  document.getElementById('btn-gen').disabled = on;

  // Arrêter tout countdown précédent
  if (countdownInterval) {
    clearInterval(countdownInterval);
    countdownInterval = null;
  }

  if (!on) return;

  if (!quotaMode) {
    // Chargement normal
    document.getElementById('load-title').textContent = t('load1');
    document.getElementById('load-sub').textContent   = t('load2');
  } else {
    // Mode quota 429 : afficher un countdown de 60 secondes
    let secs = 60;
    document.getElementById('load-title').textContent = t('quota-title');
    document.getElementById('load-sub').textContent   = `${t('quota-sub')}... (${secs}s)`;

    countdownInterval = setInterval(() => {
      secs--;
      document.getElementById('load-sub').textContent =
        `${t('quota-sub')}... (${secs}s)`;
      if (secs <= 0) {
        clearInterval(countdownInterval);
        countdownInterval = null;
        document.getElementById('load-sub').textContent =
          currentLang==='ar' ? 'جارٍ إعادة المحاولة...'
          : currentLang==='en' ? 'Retrying...'
          : 'Nouvelle tentative en cours...';
      }
    }, 1000);
  }
}

function showError(msg) {
  const box = document.getElementById('err-box');
  box.classList.remove('hidden');
  document.getElementById('err-msg').textContent = msg;
  box.scrollIntoView({ behavior: 'smooth', block: 'center' });
}

function hideError() {
  document.getElementById('err-box').classList.add('hidden');
}

// ── Init ─────────────────────────────────────────────────────────────────────
document.addEventListener('DOMContentLoaded', () => {
  setLang('fr');
  updateDuree(1);
});