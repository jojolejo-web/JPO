// Bouton « Synchroniser » de la barre du haut : montre si le GDD est à jour avec GitHub,
// et d'un clic enregistre les onglets modifiés, récupère ceux des autres PC et envoie le tout.
// Utilise enregistrer(), modifie, afficherEtat() et chargerListe() d'app.js.
(function () {
  const bouton = document.getElementById('synchro');
  let dernier = null, enCoursSynchro = false;

  const nomsOnglets = fichiers => fichiers.filter(f => f.endsWith('.md'))
    .map(f => f.split('/').pop().replace(/^\d+_/, '').replace(/\.md$/, '').replace(/_/g, ' '));

  function dessiner(e) {
    dernier = e;
    if (!e || !e.git) { bouton.hidden = true; return; }
    bouton.hidden = false;
    bouton.className = 'synchro';
    const aEnvoyer = e.fichiers.length > 0 || e.enAvance > 0 || modifie;
    if (enCoursSynchro || e.occupe) {
      bouton.textContent = '⟳ Synchronisation…';
      bouton.title = 'Synchronisation avec GitHub en cours';
    } else if (e.sansSuivi) {
      bouton.textContent = '⚠ Pas relié à GitHub';
      bouton.title = "Cette copie du dépôt n'a pas de branche sur GitHub à suivre.";
      bouton.classList.add('alerte');
    } else if (aEnvoyer) {
      const n = Math.max(nomsOnglets(e.fichiers).length, modifie ? 1 : 0);
      bouton.textContent = '↑ Envoyer sur GitHub' + (n ? ` (${n})` : '');
      const noms = nomsOnglets(e.fichiers);
      bouton.title = (noms.length ? 'Onglets modifiés : ' + noms.join(', ') + '.\n' : '')
        + (e.enRetard ? `Un autre PC a aussi envoyé ${e.enRetard} changement(s) : ils seront récupérés en même temps.` : 'Enregistre et envoie sur GitHub.');
      bouton.classList.add('attente');
    } else if (e.enRetard > 0) {
      bouton.textContent = `↓ Récupérer (${e.enRetard})`;
      bouton.title = 'Un autre PC a envoyé des changements sur GitHub : clique pour les récupérer.';
      bouton.classList.add('attente');
    } else {
      bouton.textContent = '✓ À jour';
      bouton.title = 'Ce PC a la même version du GDD que GitHub.';
      bouton.classList.add('ok');
    }
  }

  let erreurDemarrageMontree = false;
  async function lireEtat() {
    try {
      const e = await (await fetch('/api/git/etat')).json();
      dessiner(e);
      if (e.erreurDemarrage && !erreurDemarrageMontree) { erreurDemarrageMontree = true; afficherEtat(e.erreurDemarrage, 'erreur'); }
    } catch (e) { /* l'éditeur affiche déjà s'il ne répond plus */ }
  }

  bouton.addEventListener('click', async () => {
    if (enCoursSynchro || (dernier && dernier.sansSuivi)) return;
    enCoursSynchro = true;
    dessiner(dernier);
    try {
      if (modifie) await enregistrer();
      const r = await (await fetch('/api/git/synchroniser', { method: 'POST' })).json();
      if (!r.ok) afficherEtat(r.erreur, 'erreur');
      else if (r.envoye && r.recu) afficherEtat('Envoyé sur GitHub, et changements des autres PC récupérés', 'ok');
      else if (r.envoye) afficherEtat('Envoyé sur GitHub', 'ok');
      else if (r.recu) afficherEtat('Changements des autres PC récupérés', 'ok');
      else afficherEtat('Déjà à jour avec GitHub', 'ok');
      if (r.recu) await chargerListe();   // l'onglet ouvert se recharge tout seul s'il a changé
    } catch (e) {
      afficherEtat("La synchronisation n'a pas répondu", 'erreur');
    } finally {
      enCoursSynchro = false;
      lireEtat();
    }
  });

  lireEtat();
  setInterval(lireEtat, 10000);
  document.getElementById('editeur').addEventListener('input', () => { if (dernier) setTimeout(() => dessiner(dernier), 0); });
})();
