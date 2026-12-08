// Calendrier interactif connecté à la base de données (via /api/calendrier)
(function () {
  var MOIS = ['janvier','février','mars','avril','mai','juin','juillet','août','septembre','octobre','novembre','décembre'];
  var JOURS = ['lun.','mar.','mer.','jeu.','ven.','sam.','dim.'];
  var donnees = { periodes: [], prediction: null, symptomes: [] };
  var auj = new Date();
  var annee = auj.getFullYear(), mois = auj.getMonth();
  var choisi = null;

  function iso(a, m, j) { return a + '-' + String(m + 1).padStart(2, '0') + '-' + String(j).padStart(2, '0'); }
  function dansPlage(d, debut, fin) { return d >= debut && d <= fin; }  // comparaison de chaînes ISO
  function dateFr(s) { var p = s.split('-'); return (p[2] === '01' ? '1er' : parseInt(p[2], 10)) + ' ' + MOIS[parseInt(p[1], 10) - 1] + ' ' + p[0]; }

  function statut(d) {
    var regles = donnees.periodes.some(function (p) { return dansPlage(d, p.debut, p.fin); });
    var estime = donnees.prediction && dansPlage(d, donnees.prediction.debut, donnees.prediction.fin);
    var syms = donnees.symptomes.filter(function (s) { return s.date === d; });
    return { regles: regles, estime: !!estime && !regles, syms: syms };
  }

  function dessiner() {
    var grille = document.getElementById('grille');
    grille.innerHTML = '';
    document.getElementById('titre-mois').textContent = MOIS[mois].charAt(0).toUpperCase() + MOIS[mois].slice(1) + ' ' + annee;
    JOURS.forEach(function (j) {
      var e = document.createElement('div'); e.className = 'cal-nom'; e.textContent = j; grille.appendChild(e);
    });
    var premier = (new Date(annee, mois, 1).getDay() + 6) % 7;  // lundi = 0
    var nb = new Date(annee, mois + 1, 0).getDate();
    for (var i = 0; i < premier; i++) { var v = document.createElement('div'); v.className = 'cal-jour vide'; grille.appendChild(v); }
    var aujIso = iso(auj.getFullYear(), auj.getMonth(), auj.getDate());
    for (var j = 1; j <= nb; j++) {
      var d = iso(annee, mois, j), s = statut(d);
      var b = document.createElement('button');
      b.type = 'button'; b.className = 'cal-jour' + (s.regles ? ' regles' : '') + (s.estime ? ' estime' : '') +
        (d === aujIso ? ' aujourdhui' : '') + (d === choisi ? ' choisi' : '');
      b.textContent = j; b.dataset.date = d;
      var etat = [s.regles ? 'règles enregistrées' : '', s.estime ? 'période estimée' : '', s.syms.length ? s.syms.length + ' symptôme(s)' : ''].filter(Boolean).join(', ');
      b.setAttribute('aria-label', dateFr(d) + (etat ? ' : ' + etat : ''));
      if (s.syms.length) { var p = document.createElement('span'); p.className = 'point'; b.appendChild(p); }
      b.addEventListener('click', function () { choisi = this.dataset.date; dessiner(); detail(choisi); });
      grille.appendChild(b);
    }
  }

  function detail(d) {
    var s = statut(d), titre = document.getElementById('detail-titre'), c = document.getElementById('detail-contenu');
    titre.textContent = dateFr(d);
    var html = '';
    if (s.regles) html += '<p class="mb-2"><i class="bi bi-droplet-fill" style="color:var(--rose)"></i> Règles enregistrées.</p>';
    if (s.estime) html += '<p class="mb-2"><i class="bi bi-calendar-heart" style="color:var(--mauve)"></i> Période estimée des prochaines règles.</p>';
    if (s.syms.length) {
      html += '<p class="mb-1 fw-bold">Symptômes :</p><ul class="mb-2">';
      s.syms.forEach(function (x) { var li = document.createElement('li'); li.textContent = x.nom + ' (' + x.intensite.toLowerCase() + ')'; html += li.outerHTML; });
      html += '</ul>';
    }
    if (!html) html = '<p class="mb-2">Rien d\'enregistré ce jour-là.</p>';
    if (d <= iso(auj.getFullYear(), auj.getMonth(), auj.getDate())) {
      html += '<a class="btn btn-hc btn-sm me-1" href="/cycles?dateDebut=' + d + '#nouveau">Règles</a>' +
              '<a class="btn btn-hc-outline btn-sm" href="/symptomes?dateSymptome=' + d + '#nouveau">Symptôme</a>';
    }
    c.innerHTML = html;
  }

  document.getElementById('mois-precedent').addEventListener('click', function () { mois--; if (mois < 0) { mois = 11; annee--; } dessiner(); });
  document.getElementById('mois-suivant').addEventListener('click', function () { mois++; if (mois > 11) { mois = 0; annee++; } dessiner(); });
  document.getElementById('aujourdhui-btn').addEventListener('click', function () {
    annee = auj.getFullYear(); mois = auj.getMonth(); choisi = iso(annee, mois, auj.getDate()); dessiner(); detail(choisi);
  });

  fetch('/api/calendrier', { headers: { 'Accept': 'application/json' } })
    .then(function (r) { if (!r.ok) throw new Error(); return r.json(); })
    .then(function (d) { donnees = d; dessiner(); })
    .catch(function () {
      dessiner();
      document.getElementById('detail-contenu').textContent = 'Impossible de charger vos données. Actualisez la page.';
    });
})();
