// Graphiques Chart.js alimentés par les données réelles (via /api/statistiques)
(function () {
  var ROSE = '#D98BA8', MAUVE = '#A77B9B', CLAIR = '#E9DCE5', FONCE = '#514653';
  Chart.defaults.font.family = "'Nunito', sans-serif";
  Chart.defaults.color = FONCE;

  function vide(id, valeurs) {
    var vide = !valeurs.length || valeurs.every(function (v) { return v === 0; });
    var canvas = document.getElementById('graph-' + id), msg = document.getElementById('vide-' + id);
    if (vide) { canvas.classList.add('d-none'); if (msg) msg.classList.remove('d-none'); }
    return vide;
  }
  var entiers = { beginAtZero: true, ticks: { precision: 0 } };

  fetch('/api/statistiques', { headers: { 'Accept': 'application/json' } })
    .then(function (r) { if (!r.ok) throw new Error(); return r.json(); })
    .then(function (d) {
      if (!vide('longueurs', d.longueurs.valeurs)) {
        new Chart('graph-longueurs', { type: 'line',
          data: { labels: d.longueurs.labels, datasets: [{ label: 'Durée du cycle (jours)', data: d.longueurs.valeurs,
            borderColor: MAUVE, backgroundColor: 'rgba(167,123,155,.2)', fill: true, tension: .3, pointBackgroundColor: ROSE, pointRadius: 5 }] },
          options: { plugins: { legend: { display: false } }, scales: { y: { beginAtZero: false, ticks: { precision: 0 } } } } });
      }
      if (!vide('durees', d.durees.valeurs)) {
        new Chart('graph-durees', { type: 'bar',
          data: { labels: d.durees.labels, datasets: [{ label: 'Durée des règles (jours)', data: d.durees.valeurs, backgroundColor: ROSE, borderRadius: 10 }] },
          options: { plugins: { legend: { display: false } }, scales: { y: entiers } } });
      }
      if (!vide('symptomes', d.symptomes.valeurs)) {
        new Chart('graph-symptomes', { type: 'bar',
          data: { labels: d.symptomes.labels, datasets: [{ label: 'Nombre de fois', data: d.symptomes.valeurs, backgroundColor: MAUVE, borderRadius: 10 }] },
          options: { indexAxis: 'y', plugins: { legend: { display: false } }, scales: { x: entiers } } });
      }
      if (!vide('intensites', d.intensites.valeurs)) {
        new Chart('graph-intensites', { type: 'doughnut',
          data: { labels: d.intensites.labels, datasets: [{ data: d.intensites.valeurs, backgroundColor: [CLAIR, ROSE, MAUVE], borderColor: '#fff', borderWidth: 3 }] },
          options: { plugins: { legend: { position: 'bottom' } } } });
      }
      new Chart('graph-mois', { type: 'bar',
        data: { labels: d.parMois.labels, datasets: [{ label: 'Symptômes', data: d.parMois.valeurs, backgroundColor: ROSE, borderRadius: 8 }] },
        options: { plugins: { legend: { display: false } }, scales: { y: entiers } } });
    })
    .catch(function () {
      document.querySelectorAll('canvas').forEach(function (c) {
        var p = document.createElement('p'); p.className = 'text-muted small'; p.textContent = 'Impossible de charger les statistiques.'; c.replaceWith(p);
      });
    });
})();
