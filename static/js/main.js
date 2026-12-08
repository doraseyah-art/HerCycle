// Confirmation avant les actions de suppression
document.addEventListener('submit', function (e) {
  var msg = e.target.getAttribute('data-confirmer');
  if (msg && !window.confirm(msg)) { e.preventDefault(); }
});

// Afficher / masquer les mots de passe
document.querySelectorAll('[data-voir-mdp]').forEach(function (btn) {
  btn.addEventListener('click', function () {
    var champ = document.getElementById(btn.getAttribute('data-voir-mdp'));
    var visible = champ.type === 'text';
    champ.type = visible ? 'password' : 'text';
    btn.setAttribute('aria-label', visible ? 'Afficher le mot de passe' : 'Masquer le mot de passe');
    btn.querySelector('i').className = visible ? 'bi bi-eye' : 'bi bi-eye-slash';
  });
});

// Fermeture automatique des messages de confirmation
setTimeout(function () {
  document.querySelectorAll('.alert-success.alert-dismissible').forEach(function (a) {
    bootstrap.Alert.getOrCreateInstance(a).close();
  });
}, 6000);
