// Interface de l'éditeur : navigation entre les onglets, édition, enregistrement automatique.
const F = window.GddFormat;
const $ = s => document.querySelector(s);
const ed = $('#editeur'), etat = $('#etat');

let onglets = [];          // liste renvoyée par le serveur
let courant = null;        // { file, mtime }
let reference = '';        // Markdown tel qu'il est sur le disque (normalisé)
let modifie = false, enCours = false, minuteur = null, conflitAffiche = false;
let structureEnCours = false;   // un onglet est en train d'être créé, renommé, déplacé ou supprimé

document.execCommand('defaultParagraphSeparator', false, 'p');
document.execCommand('styleWithCSS', false, false);

// ---------- état ----------
function afficherEtat(texte, classe) { etat.textContent = texte; etat.className = 'etat ' + (classe || ''); }
const mdActuel = () => F.toMd(F.fromDom(ed));

// ---------- liste des onglets ----------
async function chargerListe() {
  const r = await fetch('/api/onglets');
  onglets = await r.json();
  // le nom du jeu est le titre du premier onglet (le sommaire)
  if (onglets[0]) { nomJeu = onglets[0].titre; $('#nomProjet').textContent = 'Dossier Game Design · ' + nomJeu; }
  dessinerArbre();
  return onglets;
}
let nomJeu = 'GDD';

// Onglets dont les sous-onglets sont dépliés (retenu par le navigateur).
// Quand on ouvre un onglet, ses parents se déplient tout seuls.
const ouverts = new Set((() => { try { return JSON.parse(localStorage.getItem('gdd-ouverts')) || []; } catch (e) { return []; } })());
const garderOuverts = () => { try { localStorage.setItem('gdd-ouverts', JSON.stringify([...ouverts])); } catch (e) {} };
let dernierDeplie = null;

function dessinerArbre() {
  const arbre = $('#arbre');
  arbre.innerHTML = '';
  const parStem = {};
  const racine = onglets.filter(o => !o.parent);
  const enfants = p => onglets.filter(o => o.parent === p.stem);
  if (courant && courant.file !== dernierDeplie) {
    dernierDeplie = courant.file;
    let o = onglets.find(x => x.file === courant.file);
    if (o) ouverts.add(o.nom);   // on voit tout de suite ses sous-onglets
    while (o && o.parentNom) { ouverts.add(o.parentNom); o = onglets.find(x => x.nom === o.parentNom); }
    garderOuverts();
  }
  const ajouter = (o, ul, niveau) => {
    const li = document.createElement('li');
    li.className = niveau === 0 ? 'onglet' : 'sous-onglet';
    const sous = enfants(o);
    const deplie = sous.length > 0 && ouverts.has(o.nom);
    const ligne = document.createElement('div');
    ligne.className = 'ligne';
    const fleche = document.createElement(sous.length ? 'button' : 'span');
    fleche.className = 'fleche';
    if (sous.length) {
      fleche.textContent = deplie ? '▾' : '▸';
      fleche.title = (deplie ? 'Replier' : 'Déplier') + ' les ' + sous.length + ' sous-onglets';
      fleche.setAttribute('aria-label', fleche.title);
      fleche.setAttribute('aria-expanded', deplie);
      fleche.addEventListener('click', e => {
        e.stopPropagation();
        if (deplie) ouverts.delete(o.nom); else ouverts.add(o.nom);
        garderOuverts();
        dessinerArbre();
      });
    }
    ligne.append(fleche);
    const a = document.createElement('a');
    a.innerHTML = `<span class="num">${o.num}</span>`;
    a.append(document.createTextNode(o.titre));
    if (sous.length && !deplie) a.insertAdjacentHTML('beforeend', `<span class="compte">${sous.length}</span>`);
    a.title = o.titre;
    a.tabIndex = 0;
    a.dataset.file = o.file;
    a.draggable = true;
    if (courant && courant.file === o.file) a.classList.add('courant');
    a.addEventListener('click', () => ouvrir(o.file));
    a.addEventListener('keydown', e => {
      if (e.key === 'Enter') ouvrir(o.file);
      if (e.key === 'F2') { e.preventDefault(); renommerOnglet(o); }
      if (e.altKey && e.key === 'ArrowUp') { e.preventDefault(); actionsMenu(o).monter.faire(); }
      if (e.altKey && e.key === 'ArrowDown') { e.preventDefault(); actionsMenu(o).descendre.faire(); }
    });
    a.addEventListener('contextmenu', e => { e.preventDefault(); ouvrirMenu(o, e.clientX, e.clientY); });
    brancherGlisser(a, o);
    const bouton = document.createElement('button');
    bouton.className = 'menu-btn';
    bouton.textContent = '⋮';
    bouton.title = 'Organiser cet onglet';
    bouton.setAttribute('aria-label', 'Organiser « ' + o.titre + ' »');
    bouton.addEventListener('click', e => { e.stopPropagation(); const r = bouton.getBoundingClientRect(); ouvrirMenu(o, r.left, r.bottom + 2); });
    ligne.append(a, bouton);
    li.append(ligne);
    if (deplie) { const u = document.createElement('ul'); u.className = 'sous'; sous.forEach(s => ajouter(s, u, niveau + 1)); li.append(u); }
    ul.append(li);
    parStem[o.stem] = li;
  };
  racine.forEach(o => ajouter(o, arbre, 0));
  dessinerPlan();
}

// Clic sur un chapitre : on y va et on le surligne (même s'il est trop bas pour arriver en haut de la page)
let choisi = null, choisiJusque = 0;
function allerAuChapitre(a) {
  a._titre.scrollIntoView({ behavior: 'smooth', block: 'start' });
  choisi = a; choisiJusque = Date.now() + 1200;
  $('#listeChapitres').querySelectorAll('a').forEach(x => x.classList.toggle('ici', x === a));
}
// Chapitres de l'onglet ouvert (ses titres 2 et 3), dans la colonne de droite.
// Le chapitre où l'on se trouve est surligné pendant qu'on fait défiler la page.
function dessinerPlan() {
  const ul = $('#listeChapitres');
  ul.innerHTML = '';
  ed.querySelectorAll('h2, h3').forEach(h => {
    const li = document.createElement('li');
    const a = document.createElement('a');
    a.textContent = h.textContent;
    a.className = h.tagName === 'H3' ? 'n3' : 'n2';
    a.title = h.textContent;
    a.tabIndex = 0;
    a.addEventListener('click', () => allerAuChapitre(a));
    a.addEventListener('keydown', e => { if (e.key === 'Enter') allerAuChapitre(a); });
    a._titre = h;
    li.append(a);
    ul.append(li);
  });
  $('#chapitres').classList.toggle('vide', !ul.children.length);
  suivreChapitre();
}
function suivreChapitre() {
  if (choisi && Date.now() < choisiJusque) return;
  const zone = $('#zone'), haut = zone.getBoundingClientRect().top + 24;
  let actif = null;
  for (const a of $('#listeChapitres').querySelectorAll('a')) {
    if (a._titre.getBoundingClientRect().top <= haut) actif = a; else break;
  }
  if (!actif) actif = $('#listeChapitres').querySelector('a');
  $('#listeChapitres').querySelectorAll('a').forEach(a => a.classList.toggle('ici', a === actif));
}
$('#zone').addEventListener('scroll', suivreChapitre, { passive: true });
let planMinuteur = null;
const rafraichirPlan = () => { clearTimeout(planMinuteur); planMinuteur = setTimeout(dessinerPlan, 600); };

// ---------- ouvrir un onglet ----------
async function ouvrir(file, garderDefilement) {
  if (courant && courant.file !== file && modifie) await enregistrer();
  const r = await fetch('/api/onglet?f=' + encodeURIComponent(file));
  if (!r.ok) { afficherEtat('Onglet introuvable', 'erreur'); return; }
  const { md, mtime } = await r.json();
  const defil = $('#zone').scrollTop;
  courant = { file, mtime };
  ed.innerHTML = F.toHtml(F.parse(md)) || '<p><br></p>';
  reference = mdActuel();
  modifie = false;
  cacherConflit();
  const o = onglets.find(x => x.file === file);
  $('#titreOnglet').textContent = o ? o.titre : file;
  document.title = (o ? o.titre : file) + ' – ' + nomJeu;
  try { history.replaceState(null, '', '#' + file.replace(/\.md$/, '')); } catch (e) {}
  try { localStorage.setItem('gdd-dernier', file); } catch (e) {}
  $('#zone').scrollTop = garderDefilement ? defil : 0;
  dessinerArbre();
  afficherEtat('Enregistré', 'ok');
}

// ---------- enregistrer ----------
async function enregistrer(forcer) {
  if (!courant || enCours) return;
  clearTimeout(minuteur);
  const md = mdActuel();
  if (md === reference && !forcer) { modifie = false; afficherEtat('Enregistré', 'ok'); return; }
  enCours = true;
  afficherEtat('Enregistrement…', 'attente');
  try {
    const r = await fetch('/api/onglet', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ f: courant.file, md, mtime: courant.mtime, forcer: !!forcer }) });
    const data = await r.json();
    if (r.status === 409) { afficherConflit(); afficherEtat('Conflit : choisis une version', 'erreur'); return; }
    if (!r.ok) throw new Error(data.erreur || 'erreur');
    courant.mtime = data.mtime;
    reference = md;
    modifie = mdActuel() !== reference;
    afficherEtat(modifie ? 'Modifications non enregistrées' : 'Enregistré', modifie ? 'attente' : 'ok');
    if (modifie) programmer();
    const o = onglets.find(x => x.file === courant.file);
    const t = ed.querySelector('h1');
    if (o && t && t.textContent.trim() && o.titre !== t.textContent.trim()) { o.titre = t.textContent.trim(); $('#titreOnglet').textContent = o.titre; }
  } catch (e) {
    afficherEtat("Échec de l'enregistrement : l'éditeur tourne-t-il encore ?", 'erreur');
  } finally { enCours = false; }
}
function programmer() { clearTimeout(minuteur); minuteur = setTimeout(() => (structureEnCours ? programmer() : enregistrer()), 1200); }

ed.addEventListener('input', () => {
  modifie = true;
  afficherEtat('Modifications non enregistrées', 'attente');
  programmer();
  rafraichirPlan();
  if (!ed.firstElementChild) ed.innerHTML = '<p><br></p>';
});

// ---------- conflit avec une modification faite ailleurs ----------
function afficherConflit() { $('#conflit').hidden = false; conflitAffiche = true; }
function cacherConflit() { $('#conflit').hidden = true; conflitAffiche = false; }
$('#recharger').addEventListener('click', () => { modifie = false; ouvrir(courant.file, true); });
$('#garder').addEventListener('click', () => { cacherConflit(); enregistrer(true); });

// toutes les 3 s : le fichier a-t-il changé sur le disque ?
setInterval(async () => {
  if (!courant || enCours || structureEnCours) return;
  try {
    const liste = await (await fetch('/api/onglets')).json();
    const avant = JSON.stringify(onglets.map(o => o.file + o.titre));
    onglets = liste;
    if (JSON.stringify(liste.map(o => o.file + o.titre)) !== avant) dessinerArbre();
    const o = liste.find(x => x.file === courant.file);
    if (o && Math.abs(o.mtime - courant.mtime) > 1) {
      if (!modifie) ouvrir(courant.file, true);
      else if (!conflitAffiche) afficherConflit();
    }
  } catch (e) { afficherEtat("L'éditeur ne répond plus : relance-le depuis le raccourci du bureau", 'erreur'); }
}, 3000);

// ---------- barre d'outils ----------
document.querySelectorAll('[data-cmd]').forEach(b => b.addEventListener('mousedown', e => {
  e.preventDefault();
  document.execCommand(b.dataset.cmd, false, null);
  ed.dispatchEvent(new Event('input'));
  majOutils();
}));
$('#style').addEventListener('change', e => {
  ed.focus();
  restaurerSelection();
  document.execCommand('formatBlock', false, '<' + e.target.value + '>');
  ed.dispatchEvent(new Event('input'));
});
$('#enregistrer').addEventListener('click', () => enregistrer());

// garder la sélection quand on clique dans la liste déroulante
let derniereSel = null;
document.addEventListener('selectionchange', () => {
  const s = getSelection();
  if (s.rangeCount && ed.contains(s.anchorNode)) { derniereSel = s.getRangeAt(0).cloneRange(); majOutils(); }
});
function restaurerSelection() { if (derniereSel) { const s = getSelection(); s.removeAllRanges(); s.addRange(derniereSel); } }

function blocCourant() {
  const s = getSelection();
  if (!s.rangeCount) return null;
  let n = s.anchorNode;
  while (n && n !== ed) { if (n.nodeType === 1 && /^(P|H[1-6]|LI|TD|TH|DIV)$/.test(n.tagName)) return n; n = n.parentNode; }
  return null;
}
function majOutils() {
  ['bold', 'italic', 'insertUnorderedList', 'insertOrderedList'].forEach(c => {
    const b = document.querySelector(`[data-cmd="${c}"]`);
    try { b.classList.toggle('on', document.queryCommandState(c)); } catch (e) {}
  });
  const b = blocCourant();
  const v = b && /^H[1-4]$/.test(b.tagName) ? b.tagName.toLowerCase() : 'p';
  $('#style').value = v;
  const cell = celluleCourante();
  ['ligne', 'colonne', 'supLigne', 'supColonne'].forEach(k => (document.querySelector(`[data-table="${k}"]`).disabled = !cell));
}

// ---------- tableaux ----------
function celluleCourante() {
  const s = getSelection();
  let n = s.rangeCount ? s.anchorNode : null;
  while (n && n !== ed) { if (n.nodeType === 1 && (n.tagName === 'TD' || n.tagName === 'TH')) return n; n = n.parentNode; }
  return null;
}
function nouvelleCellule(tag) { const c = document.createElement(tag); c.innerHTML = '<br>'; return c; }
function placer(el) { const r = document.createRange(); r.selectNodeContents(el); r.collapse(true); const s = getSelection(); s.removeAllRanges(); s.addRange(r); }

const actionsTableau = {
  inserer() {
    const html = '<table><tbody><tr><th>Colonne 1</th><th>Colonne 2</th><th>Colonne 3</th></tr>' +
      '<tr><td><br></td><td><br></td><td><br></td></tr><tr><td><br></td><td><br></td><td><br></td></tr></tbody></table><p><br></p>';
    document.execCommand('insertHTML', false, html);
  },
  ligne(c) {
    const tr = c.parentNode, nv = document.createElement('tr');
    [...tr.children].forEach(() => nv.append(nouvelleCellule('td')));
    tr.after(nv); placer(nv.firstChild);
  },
  colonne(c) {
    const i = [...c.parentNode.children].indexOf(c);
    c.closest('table').querySelectorAll('tr').forEach((tr, k) => { const ref = tr.children[i]; const n = nouvelleCellule(k === 0 ? 'th' : 'td'); ref ? ref.after(n) : tr.append(n); });
  },
  supLigne(c) {
    const tr = c.parentNode, table = tr.closest('table');
    if (table.querySelectorAll('tr').length <= 1) { table.remove(); return; }
    const suiv = tr.nextElementSibling || tr.previousElementSibling; tr.remove(); placer(suiv.firstChild);
  },
  supColonne(c) {
    const i = [...c.parentNode.children].indexOf(c), table = c.closest('table');
    if (c.parentNode.children.length <= 1) { table.remove(); return; }
    table.querySelectorAll('tr').forEach(tr => tr.children[i] && tr.children[i].remove());
  }
};
document.querySelectorAll('[data-table]').forEach(b => b.addEventListener('mousedown', e => {
  e.preventDefault();
  const c = celluleCourante();
  const k = b.dataset.table;
  if (k !== 'inserer' && !c) return;
  if (k === 'inserer') { ed.focus(); restaurerSelection(); }
  actionsTableau[k](c);
  ed.dispatchEvent(new Event('input'));
  majOutils();
}));

// ---------- clavier ----------
document.addEventListener('keydown', e => {
  if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 's') { e.preventDefault(); enregistrer(); }
});
ed.addEventListener('keydown', e => {
  if (e.key !== 'Tab') return;
  const c = celluleCourante();
  if (c) {
    e.preventDefault();
    const cells = [...c.closest('table').querySelectorAll('td, th')];
    const i = cells.indexOf(c);
    if (e.shiftKey) { if (i > 0) placer(cells[i - 1]); return; }
    if (i < cells.length - 1) placer(cells[i + 1]);
    else { actionsTableau.ligne(c); ed.dispatchEvent(new Event('input')); }
    return;
  }
  const b = blocCourant();
  if (b && b.tagName === 'LI') { e.preventDefault(); document.execCommand(e.shiftKey ? 'outdent' : 'indent'); ed.dispatchEvent(new Event('input')); }
});

// coller en texte brut, pour ne pas ramener de mise en forme étrangère
ed.addEventListener('paste', e => {
  e.preventDefault();
  const t = (e.clipboardData || window.clipboardData).getData('text/plain');
  document.execCommand('insertText', false, t);
});

// avant de fermer l'onglet du navigateur
window.addEventListener('beforeunload', e => {
  if (modifie && courant) {
    try {
      navigator.sendBeacon('/api/onglet', new Blob([JSON.stringify({ f: courant.file, md: mdActuel(), mtime: courant.mtime })], { type: 'application/json' }));
    } catch (x) {}
  }
});
// la fenêtre se ferme : le serveur s'arrêtera si aucune page ne revient (lancé depuis le raccourci du bureau)
window.addEventListener('pagehide', () => { try { navigator.sendBeacon('/api/au-revoir'); } catch (x) {} });

// ---------- recherche dans tout le GDD ----------
let rechMinuteur = null;
$('#recherche').addEventListener('input', e => {
  clearTimeout(rechMinuteur);
  const q = e.target.value.trim();
  const box = $('#resultats');
  if (q.length < 2) { box.hidden = true; return; }
  rechMinuteur = setTimeout(async () => {
    const res = await (await fetch('/api/recherche?q=' + encodeURIComponent(q))).json();
    box.hidden = false;
    box.innerHTML = '';
    if (!res.length) { box.innerHTML = '<div class="vide">Aucun résultat.</div>'; return; }
    const rx = new RegExp(q.replace(/[.*+?^${}()|[\]\\]/g, '\\$&'), 'ig');
    res.forEach(r => {
      const a = document.createElement('a');
      const o = document.createElement('div'); o.className = 'o'; o.textContent = r.titre;
      const t = document.createElement('div');
      t.innerHTML = r.texte.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(rx, m => '<mark>' + m + '</mark>');
      a.append(o, t);
      a.addEventListener('click', async () => {
        await ouvrir(r.file);
        surligner(q);
      });
      box.append(a);
    });
  }, 250);
});
function surligner(q) {
  const walker = document.createTreeWalker(ed, NodeFilter.SHOW_TEXT);
  let n;
  while ((n = walker.nextNode())) {
    const i = n.nodeValue.toLowerCase().indexOf(q.toLowerCase());
    if (i >= 0) {
      const r = document.createRange(); r.setStart(n, i); r.setEnd(n, i + q.length);
      const s = getSelection(); s.removeAllRanges(); s.addRange(r);
      n.parentElement.scrollIntoView({ block: 'center' });
      return;
    }
  }
}

// changer l'adresse (#nom_de_l_onglet) ouvre l'onglet
window.addEventListener('hashchange', () => {
  const f = decodeURIComponent(location.hash.slice(1)) + '.md';
  if ((!courant || courant.file !== f) && onglets.some(o => o.file === f)) ouvrir(f);
});

// ---------- organiser les onglets : créer, renommer, déplacer, supprimer ----------
// L'arbre est reconstruit ici à partir de la liste, modifié, puis renvoyé au serveur en entier
// (ordre de tous les onglets + parent de chacun). Le serveur renumérote les fichiers.
const NOUVEAU = '__nouveau__';
const titreDe = nom => (onglets.find(o => o.nom === nom) || {}).titre || nom;

function arbreModele() {
  const noeuds = new Map(onglets.map(o => [o.nom, { nom: o.nom, enfants: [] }]));
  const racine = { nom: null, enfants: [] };
  for (const o of onglets) (o.parentNom && noeuds.has(o.parentNom) ? noeuds.get(o.parentNom) : racine).enfants.push(noeuds.get(o.nom));
  return racine;
}
function chercher(n, nom) {
  for (let i = 0; i < n.enfants.length; i++) {
    const e = n.enfants[i];
    if (e.nom === nom) return { noeud: e, parent: n, index: i };
    const r = chercher(e, nom);
    if (r) return r;
  }
  return null;
}
const contient = (n, nom) => n.nom === nom || n.enfants.some(e => contient(e, nom));
function inserer(racine, noeud, cible, position) {
  const c = cible ? chercher(racine, cible) : null;
  if (!c || position === 'fin') { racine.enfants.push(noeud); return; }
  if (position === 'dans') { c.noeud.enfants.push(noeud); ouverts.add(cible); garderOuverts(); }
  else c.parent.enfants.splice(c.index + (position === 'apres' ? 1 : 0), 0, noeud);
}
function aplatir(racine) {
  const ordre = [], parents = {};
  const parcourir = n => n.enfants.forEach(e => { ordre.push(e.nom); parents[e.nom] = n.nom; parcourir(e); });
  parcourir(racine);
  return { ordre, parents };
}

// Après une opération : la liste change, et l'onglet ouvert a peut-être changé de nom de fichier.
function prendreListe(data) {
  onglets = data.liste;
  if (courant && data.renommes && data.renommes[courant.file]) {
    courant.file = data.renommes[courant.file];
    try { history.replaceState(null, '', '#' + courant.file.replace(/\.md$/, '')); } catch (e) {}
    try { localStorage.setItem('gdd-dernier', courant.file); } catch (e) {}
  }
  dessinerArbre();
}

async function avantOperation() {
  if (courant && modifie) await enregistrer();
}

async function changerArbre(modif, extra = {}) {
  if (structureEnCours) return null;
  structureEnCours = true;
  try {
    await avantOperation();
    const racine = arbreModele();
    if (modif(racine) === false) return null;
    const { ordre, parents } = aplatir(racine);
    afficherEtat('Rangement des onglets…', 'attente');
    const r = await fetch('/api/arbre', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ ordre, parents, ...extra }) });
    const data = await r.json();
    if (!r.ok) { afficherEtat(data.erreur || 'Erreur', 'erreur'); await chargerListe(); return null; }
    prendreListe(data);
    afficherEtat('Enregistré', 'ok');
    return data;
  } catch (e) {
    afficherEtat("Échec : l'éditeur tourne-t-il encore ?", 'erreur');
    return null;
  } finally { structureEnCours = false; }
}

function deplacer(nom, cible, position) {
  return changerArbre(r => {
    const s = chercher(r, nom);
    if (!s || nom === cible || (cible && contient(s.noeud, cible))) return false;
    s.parent.enfants.splice(s.index, 1);
    inserer(r, s.noeud, cible, position);
  });
}

async function creerOnglet(cible, position) {
  const titre = await boite({ texte: position === 'dans' ? `Nouveau sous-onglet dans « ${titreDe(cible)} » :` : 'Titre du nouvel onglet :', valeur: 'Nouvel onglet', ok: 'Créer' });
  if (!titre) return;
  const data = await changerArbre(r => inserer(r, { nom: NOUVEAU, enfants: [] }, cible, position), { creer: { titre } });
  if (data && data.cree) await ouvrir(data.cree);
}

async function renommerOnglet(o) {
  const titre = await boite({ texte: 'Nouveau titre de l\'onglet :', valeur: o.titre, ok: 'Renommer' });
  if (!titre || titre === o.titre || structureEnCours) return;
  structureEnCours = true;
  try {
    await avantOperation();
    const r = await fetch('/api/renommer', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ f: o.file, titre }) });
    const data = await r.json();
    if (!r.ok) { afficherEtat(data.erreur || 'Erreur', 'erreur'); return; }
    const etaitOuvert = courant && courant.file === o.file;
    prendreListe(data);
    structureEnCours = false;
    if (etaitOuvert) await ouvrir(data.file, true);   // recharge : le titre en haut de la page a changé
    else afficherEtat('Enregistré', 'ok');
  } catch (e) {
    afficherEtat("Échec : l'éditeur tourne-t-il encore ?", 'erreur');
  } finally { structureEnCours = false; }
}

async function supprimerOnglet(o) {
  const sous = onglets.filter(x => x.parentNom === o.nom).length;
  const ok = await boite({
    texte: `Mettre « ${o.titre} » à la corbeille ?` + (sous ? ` Ses ${sous} sous-onglet(s) remontent d'un niveau et restent dans le GDD.` : '') +
      ' Le fichier est rangé dans Onglets/_corbeille, tu peux le récupérer.',
    ok: 'Mettre à la corbeille', danger: true,
  });
  if (!ok) return;
  const etaitOuvert = courant && courant.file === o.file;
  const voisin = onglets[onglets.indexOf(onglets.find(x => x.file === o.file)) - 1] || onglets.find(x => x.file !== o.file);
  const data = await changerArbre(r => {
    const s = chercher(r, o.nom);
    if (!s) return false;
    s.parent.enfants.splice(s.index, 1, ...s.noeud.enfants);
  }, { supprimer: [o.nom] });
  if (data && etaitOuvert) {
    courant = null; modifie = false;
    const v = voisin && onglets.find(x => x.nom === voisin.nom);
    if (v) await ouvrir(v.file); else { ed.innerHTML = '<p><br></p>'; $('#titreOnglet').textContent = '—'; }
  }
}

// Les actions possibles sur un onglet (servent au menu et aux raccourcis Alt+↑ / Alt+↓).
function actionsMenu(o) {
  const racine = arbreModele();
  const s = chercher(racine, o.nom);
  const freres = s ? s.parent.enfants : [];
  const avant = s && s.index > 0 ? freres[s.index - 1] : null;
  const apres = s && s.index < freres.length - 1 ? freres[s.index + 1] : null;
  const parent = s ? s.parent.nom : null;
  return {
    renommer: { texte: 'Renommer…', raccourci: 'F2', faire: () => renommerOnglet(o) },
    nouveau: { texte: 'Nouvel onglet en dessous', faire: () => creerOnglet(o.nom, 'apres') },
    sous: { texte: 'Nouveau sous-onglet', faire: () => creerOnglet(o.nom, 'dans') },
    monter: { texte: 'Monter', raccourci: 'Alt+↑', off: !avant, faire: () => avant && deplacer(o.nom, avant.nom, 'avant') },
    descendre: { texte: 'Descendre', raccourci: 'Alt+↓', off: !apres, faire: () => apres && deplacer(o.nom, apres.nom, 'apres') },
    dans: { texte: avant ? `Ranger dans « ${titreDe(avant.nom)} »` : 'Ranger dans l\'onglet au-dessus', off: !avant, faire: () => avant && deplacer(o.nom, avant.nom, 'dans') },
    sortir: { texte: parent ? `Sortir de « ${titreDe(parent)} »` : 'Sortir d\'un niveau', off: !parent, faire: () => parent && deplacer(o.nom, parent, 'apres') },
    corbeille: { texte: 'Mettre à la corbeille…', danger: true, faire: () => supprimerOnglet(o) },
  };
}

// ---------- menu d'un onglet ----------
const menu = $('#menu');
function ouvrirMenu(o, x, y) {
  const act = actionsMenu(o);
  menu.innerHTML = '';
  const groupes = [['renommer', 'nouveau', 'sous'], ['monter', 'descendre', 'dans', 'sortir'], ['corbeille']];
  groupes.forEach((g, k) => {
    if (k) { const sep = document.createElement('div'); sep.className = 'sep-menu'; menu.append(sep); }
    g.forEach(cle => {
      const a = act[cle];
      const b = document.createElement('button');
      b.setAttribute('role', 'menuitem');
      b.disabled = !!a.off;
      if (a.danger) b.className = 'danger';
      const t = document.createElement('span'); t.textContent = a.texte; b.append(t);
      if (a.raccourci) { const r = document.createElement('kbd'); r.textContent = a.raccourci; b.append(r); }
      b.addEventListener('click', () => { fermerMenu(); a.faire(); });
      menu.append(b);
    });
  });
  menu.hidden = false;
  const larg = menu.offsetWidth, haut = menu.offsetHeight;
  menu.style.left = Math.min(x, innerWidth - larg - 8) + 'px';
  menu.style.top = Math.min(y, innerHeight - haut - 8) + 'px';
  const premier = menu.querySelector('button:not(:disabled)');
  if (premier) premier.focus();
}
function fermerMenu() { menu.hidden = true; }
document.addEventListener('mousedown', e => { if (!menu.hidden && !menu.contains(e.target)) fermerMenu(); });
menu.addEventListener('keydown', e => {
  const items = [...menu.querySelectorAll('button:not(:disabled)')];
  const i = items.indexOf(document.activeElement);
  if (e.key === 'Escape') { e.preventDefault(); fermerMenu(); }
  if (e.key === 'ArrowDown') { e.preventDefault(); items[(i + 1) % items.length].focus(); }
  if (e.key === 'ArrowUp') { e.preventDefault(); items[(i - 1 + items.length) % items.length].focus(); }
});
$('#zone').addEventListener('scroll', fermerMenu);
$('#nouvelOnglet').addEventListener('click', () => {
  const o = courant && onglets.find(x => x.file === courant.file);
  creerOnglet(o ? o.nom : null, o ? 'apres' : 'fin');
});

// ---------- glisser-déposer dans l'arbre ----------
// Haut de la ligne : avant · milieu : dedans (sous-onglet) · bas : après.
let glisse = null;
const zonesDepot = ['depot-avant', 'depot-dans', 'depot-apres'];
function brancherGlisser(a, o) {
  a.addEventListener('dragstart', e => { glisse = o.nom; e.dataTransfer.effectAllowed = 'move'; e.dataTransfer.setData('text/plain', o.titre); a.classList.add('glisse'); });
  a.addEventListener('dragend', () => { glisse = null; document.querySelectorAll('.glisse,' + zonesDepot.map(z => '.' + z).join(',')).forEach(x => x.classList.remove('glisse', ...zonesDepot)); });
  a.addEventListener('dragover', e => {
    if (!glisse || glisse === o.nom) return;
    const s = chercher(arbreModele(), glisse);
    if (s && contient(s.noeud, o.nom)) return;   // pas dans son propre sous-onglet
    e.preventDefault();
    e.stopPropagation();
    const r = a.getBoundingClientRect(), y = (e.clientY - r.top) / r.height;
    const zone = y < 0.3 ? 'depot-avant' : y > 0.7 ? 'depot-apres' : 'depot-dans';
    a.classList.remove(...zonesDepot);
    a.classList.add(zone);
  });
  a.addEventListener('dragleave', () => a.classList.remove(...zonesDepot));
  a.addEventListener('drop', e => {
    e.preventDefault();
    e.stopPropagation();
    const zone = zonesDepot.find(z => a.classList.contains(z));
    a.classList.remove(...zonesDepot);
    if (!glisse || !zone) return;
    const nom = glisse;
    glisse = null;
    deplacer(nom, o.nom, zone.replace('depot-', ''));
  });
}
// déposer sous le dernier onglet : à la fin, au premier niveau
$('#arbre').addEventListener('dragover', e => { if (glisse) e.preventDefault(); });
$('#arbre').addEventListener('drop', e => { if (!glisse) return; e.preventDefault(); const nom = glisse; glisse = null; deplacer(nom, null, 'fin'); });

// ---------- petite boîte de dialogue (titre à saisir ou confirmation) ----------
function boite({ texte, valeur = null, ok = 'OK', danger = false }) {
  return new Promise(res => {
    const d = $('#boite'), champ = $('#boiteChamp'), oui = $('#boiteOui');
    $('#boiteTexte').textContent = texte;
    champ.hidden = valeur === null;
    champ.value = valeur || '';
    oui.textContent = ok;
    oui.classList.toggle('danger', danger);
    const fin = v => { d.close(); res(v); };
    oui.onclick = e => {
      e.preventDefault();
      if (valeur !== null && !champ.value.trim()) { champ.focus(); return; }
      fin(valeur === null ? true : champ.value.trim());
    };
    $('#boiteNon').onclick = () => fin(valeur === null ? false : null);
    d.oncancel = e => { e.preventDefault(); fin(valeur === null ? false : null); };
    d.showModal();
    if (valeur !== null) { champ.focus(); champ.select(); } else oui.focus();
  });
}

// ---------- démarrage ----------
(async () => {
  try {
    afficherEtat('Récupération de la dernière version sur GitHub…', 'attente');
    await chargerListe();
    afficherEtat('');
    const depuisAdresse = location.hash ? decodeURIComponent(location.hash.slice(1)) + '.md' : null;
    let dernier = null;
    try { dernier = localStorage.getItem('gdd-dernier'); } catch (e) {}
    const choix = [depuisAdresse, dernier, onglets[0] && onglets[0].file].find(f => f && onglets.some(o => o.file === f));
    if (choix) await ouvrir(choix);
  } catch (e) {
    afficherEtat("Impossible de joindre l'éditeur : relance-le depuis le raccourci du bureau", 'erreur');
  }
})();
