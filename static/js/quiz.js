// Quiz de sensibilisation à la santé féminine
(function () {
  var QUESTIONS = [
    { q: "Quelle est la durée moyenne d'un cycle menstruel ?", o: ["14 jours", "28 jours", "45 jours"], r: 1,
      e: "La moyenne est de 28 jours, mais un cycle de 21 à 35 jours chez l'adulte est généralement considéré comme normal." },
    { q: "À partir de quel jour compte-t-on le début d'un cycle ?", o: ["Le premier jour des règles", "Le jour de l'ovulation", "Le dernier jour des règles"], r: 0,
      e: "Le cycle commence le premier jour des règles et se termine la veille des règles suivantes." },
    { q: "Quelle hormone déclenche l'ovulation ?", o: ["La progestérone", "La LH (hormone lutéinisante)", "L'insuline"], r: 1,
      e: "Un pic de LH provoque la libération de l'ovocyte par l'ovaire." },
    { q: "Combien de phases comporte le cycle menstruel ?", o: ["Deux", "Trois", "Quatre"], r: 2,
      e: "Phase menstruelle, phase folliculaire, ovulation et phase lutéale." },
    { q: "Que signifie SOPK ?", o: ["Syndrome des ovaires polykystiques", "Symptômes ovariens persistants et kystiques", "Suivi ovarien post-kystique"], r: 0,
      e: "Le SOPK est un trouble hormonal fréquent qui peut s'accompagner de cycles irréguliers." },
    { q: "L'endométriose est :", o: ["Une infection sexuellement transmissible", "Une maladie où un tissu proche de la muqueuse utérine se développe hors de l'utérus", "Une simple fatigue liée aux règles"], r: 1,
      e: "Cette maladie chronique touche environ une femme sur dix et peut provoquer des douleurs importantes." },
    { q: "Des règles très douloureuses qui perturbent votre vie quotidienne sont :", o: ["Toujours normales", "Un motif de consultation médicale", "Sans importance"], r: 1,
      e: "Une douleur qui empêche de vivre normalement mérite l'avis d'un professionnel de santé." },
    { q: "Une application de suivi de cycle peut-elle poser un diagnostic ?", o: ["Oui, si les données sont régulières", "Non, elle donne des estimations indicatives", "Oui, pour le SOPK uniquement"], r: 1,
      e: "Seul un professionnel de santé peut poser un diagnostic. Les applications offrent un suivi personnel et des estimations." }
  ];
  var zone = document.getElementById('quiz'), index = 0, score = 0;

  function el(tag, cls, txt) { var e = document.createElement(tag); if (cls) e.className = cls; if (txt) e.textContent = txt; return e; }

  function afficher() {
    zone.innerHTML = '';
    var Q = QUESTIONS[index];
    zone.appendChild(el('div', 'etiquette mb-2', 'Question ' + (index + 1) + ' sur ' + QUESTIONS.length));
    var prog = el('div', 'progress progression mb-4'), barre = el('div', 'progress-bar');
    barre.style.width = (index / QUESTIONS.length * 100) + '%'; prog.appendChild(barre); zone.appendChild(prog);
    zone.appendChild(el('h2', 'h4 mb-3', Q.q));
    var retour = el('div', 'mt-3');
    Q.o.forEach(function (txt, i) {
      var b = el('button', 'quiz-option', txt); b.type = 'button';
      b.addEventListener('click', function () {
        var boutons = zone.querySelectorAll('.quiz-option');
        boutons.forEach(function (x, k) { x.disabled = true; if (k === Q.r) x.classList.add('juste'); });
        if (i === Q.r) { score++; } else { b.classList.add('faux'); }
        retour.appendChild(el('p', 'mb-3', (i === Q.r ? 'Bonne réponse ! ' : 'Pas tout à fait. ') + Q.e));
        var suite = el('button', 'btn btn-hc', index < QUESTIONS.length - 1 ? 'Question suivante' : 'Voir mon résultat');
        suite.type = 'button'; suite.addEventListener('click', function () { index++; index < QUESTIONS.length ? afficher() : resultat(); });
        retour.appendChild(suite); suite.focus();
      });
      zone.appendChild(b);
    });
    zone.appendChild(retour);
  }

  function resultat() {
    zone.innerHTML = '';
    zone.appendChild(el('div', 'chiffre mb-2', score + ' / ' + QUESTIONS.length));
    var msg = score >= 7 ? 'Excellent ! Vous connaissez très bien le sujet.' : score >= 4 ? 'Bien joué ! Le guide éducatif vous aidera à approfondir.' : 'Bon début ! Découvrez nos articles pour en apprendre davantage.';
    zone.appendChild(el('p', 'mb-4', msg));
    var rejouer = el('button', 'btn btn-hc me-2', 'Recommencer'); rejouer.type = 'button';
    rejouer.addEventListener('click', function () { index = 0; score = 0; afficher(); });
    var lien = el('a', 'btn btn-hc-outline', 'Lire les articles'); lien.href = '/guide';
    zone.appendChild(rejouer); zone.appendChild(lien);
  }
  afficher();
})();
