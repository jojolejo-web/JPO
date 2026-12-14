// Petit serveur local pour l'éditeur du GDD. Aucune dépendance : seulement Node.
// Lancement : double-clic sur le raccourci du bureau (« Ouvrir l'éditeur.vbs », sans fenêtre noire),
//             ou « Ouvrir l'éditeur.bat » (fenêtre noire visible, pour dépanner), ou node serveur.js.
// Il lit et écrit les .md de GDD/Onglets, puis régénère le .html avec md2html.js.
// Options : --app (ouvre l'éditeur dans sa propre fenêtre de Brave, ou d'Edge, et s'arrête quand on la ferme ;
//           les messages vont dans le fichier « gdd-editeur (nom du projet).log » du dossier temporaire de Windows),
//           --ouvrir (ouvre le navigateur par défaut), --dossier <chemin> (autre dossier d'onglets, pour les essais),
//           --port <n>.
const http = require('http');
const fs = require('fs');
const os = require('os');
const path = require('path');
const { execFileSync, exec, spawn } = require('child_process');

const arg = (nom, defaut) => { const i = process.argv.indexOf(nom); return i >= 0 ? process.argv[i + 1] : defaut; };
const APP = process.argv.includes('--app');

// Cet éditeur est installé dans plusieurs projets (kit « editeur-gdd »). Chaque copie a donc son propre port,
// tiré du chemin de son dossier GDD : deux éditeurs peuvent tourner en même temps sans que le raccourci
// de l'un ouvre l'autre, et le navigateur garde des réglages séparés pour chacun (dernier onglet ouvert…).
const DOSSIER_GDD = path.resolve(__dirname, '..');
const PROJET = path.basename(path.resolve(DOSSIER_GDD, '..'));
const portDuDossier = d => 4400 + [...d.toLowerCase()].reduce((h, c) => (h * 31 + c.charCodeAt(0)) >>> 0, 7) % 500;
let PORT = Number(arg('--port', portDuDossier(DOSSIER_GDD)));

// En mode application, il n'y a pas de fenêtre noire : les messages vont dans un fichier.
const JOURNAL = path.join(os.tmpdir(), `gdd-editeur (${PROJET}).log`);
if (APP) {
  try { if (fs.statSync(JOURNAL).size > 1 << 20) fs.unlinkSync(JOURNAL); } catch (e) { /* pas encore de journal */ }
  const ecrire = (...a) => { try { fs.appendFileSync(JOURNAL, `[${new Date().toLocaleString('fr-FR')}] ${a.map(String).join(' ')}\n`); } catch (e) {} };
  console.log = ecrire;
  console.error = ecrire;
}
const ONGLETS = path.resolve(arg('--dossier', path.resolve(__dirname, '..', 'Onglets')));
const MD2HTML = path.resolve(__dirname, '..', 'md2html.js');
const PUBLIC = __dirname;
// Synchronisation avec GitHub (voir depot.js). Coupée pour un autre dossier d'onglets (les essais).
const depot = arg('--dossier') ? null : require('./depot').creer(path.resolve(__dirname, '..'), titreDe);

// L'arbre des onglets (qui est le sous-onglet de qui) est rangé dans _structure.json, par nom de fichier
// sans le numéro : { "parents": { "Ennemis_Boss": "Ennemis", "Combat": null, ... } }.
// L'ordre, lui, vient des numéros des fichiers : déplacer un onglet renumérote les fichiers.
const STRUCTURE = path.join(ONGLETS, '_structure.json');
const CORBEILLE = path.join(ONGLETS, '_corbeille');

const decouper = f => {
  const stem = f.replace(/\.md$/, '');
  const num = stem.split('_')[0];
  return { file: f, stem, num, nom: stem.slice(num.length + 1) };
};

function fichiersMd() {
  return fs.readdirSync(ONGLETS)
    .filter(f => /^\d+_.+\.md$/.test(f))
    .map(decouper)
    .sort((a, b) => Number(a.num) - Number(b.num) || a.nom.localeCompare(b.nom));
}

function lireStructure() {
  try { return JSON.parse(fs.readFileSync(STRUCTURE, 'utf8')); } catch (e) { return null; }
}
function ecrireStructure(s) { fs.writeFileSync(STRUCTURE, JSON.stringify(s, null, 2) + '\n', 'utf8'); }

// Onglet absent de _structure.json (ajouté à la main) : sous-onglet de celui dont le nom commence le sien
// (« Ennemis_Boss » va sous « Ennemis »), sinon onglet principal.
function devinerParent(it, items) {
  const p = items.find(o => o !== it && it.nom.startsWith(o.nom + '_'));
  return p ? p.nom : null;
}

function listeOnglets() {
  const items = fichiersMd();
  let s = lireStructure();
  if (!s) {
    s = { parents: {} };
    for (const it of items) s.parents[it.nom] = devinerParent(it, items);
    ecrireStructure(s);
  }
  const noms = new Set(items.map(o => o.nom));
  for (const it of items) {
    const p = Object.prototype.hasOwnProperty.call(s.parents, it.nom) ? s.parents[it.nom] : devinerParent(it, items);
    const parent = p && noms.has(p) && p !== it.nom ? items.find(o => o.nom === p) : null;
    const premiere = fs.readFileSync(path.join(ONGLETS, it.file), 'utf8').split(/\r?\n/).find(l => /^# /.test(l));
    it.titre = premiere ? premiere.slice(2).trim() : it.nom;
    it.parent = parent ? parent.stem : null;
    it.parentNom = parent ? parent.nom : null;
    it.mtime = fs.statSync(path.join(ONGLETS, it.file)).mtimeMs;
  }
  return items;
}

const fichierSur = f => {
  if (!/^\d+_[^\\/]+\.md$/.test(f || '')) return null;
  const p = path.join(ONGLETS, f);
  return fs.existsSync(p) ? p : null;
};

// « Bêtes corrompues » → « Betes_corrompues »
function slug(titre) {
  const s = String(titre).normalize('NFD').replace(/[̀-ͯ]/g, '')
    .replace(/[^A-Za-z0-9]+/g, '_').replace(/^_+|_+$/g, '');
  return s ? s[0].toUpperCase() + s.slice(1) : 'Onglet';
}
function slugLibre(base, pris) {
  let s = base, n = 2;
  while (pris.has(s)) s = `${base}_${n++}`;
  return s;
}

function genererHtml(file) {
  try { execFileSync(process.execPath, [MD2HTML, file], { cwd: ONGLETS }); }
  catch (e) { console.error('md2html a échoué pour ' + file, e.message); }
}

// Donne à chaque onglet le numéro de sa place dans « ordre » (liste de noms), en renommant .md et .html.
// Renvoie { ancienFichier: nouveauFichier } pour ceux qui ont changé.
function renumeroter(ordre) {
  const items = fichiersMd();
  const parNom = new Map(items.map(o => [o.nom, o]));
  const largeur = Math.max(2, String(ordre.length - 1).length);
  const changements = [];
  ordre.forEach((nom, i) => {
    const it = parNom.get(nom);
    const nouveau = `${String(i).padStart(largeur, '0')}_${nom}`;
    if (it.stem !== nouveau) changements.push({ ancien: it.stem, nouveau });
  });
  // en deux temps, pour ne jamais écraser un fichier qui n'a pas encore bougé
  const ext = ['.md', '.html'];
  for (const c of changements) for (const e of ext) {
    const p = path.join(ONGLETS, c.ancien + e);
    if (fs.existsSync(p)) fs.renameSync(p, path.join(ONGLETS, `~${c.nouveau}${e}.tmp`));
  }
  for (const c of changements) for (const e of ext) {
    const p = path.join(ONGLETS, `~${c.nouveau}${e}.tmp`);
    if (fs.existsSync(p)) fs.renameSync(p, path.join(ONGLETS, c.nouveau + e));
  }
  const renommes = {};
  for (const c of changements) renommes[c.ancien + '.md'] = c.nouveau + '.md';
  return renommes;
}

const NOUVEAU = '__nouveau__';

// Applique un nouvel arbre envoyé par l'interface : ordre complet des noms + parent de chacun.
// Peut aussi créer un onglet (le nom NOUVEAU dans l'ordre) et en mettre à la corbeille.
function appliquerArbre({ ordre, parents, creer, supprimer }) {
  const items = fichiersMd();
  const existants = new Set(items.map(o => o.nom));
  supprimer = (supprimer || []).filter(n => existants.has(n));
  if (!Array.isArray(ordre) || typeof parents !== 'object' || !parents) throw new Error('Arbre invalide');

  let nouveauNom = null;
  if (creer) {
    const titre = String(creer.titre || '').trim() || 'Nouvel onglet';
    nouveauNom = slugLibre(slug(titre), existants);
    const fichierTemp = `~${nouveauNom}.md.tmp`;
    fs.writeFileSync(path.join(ONGLETS, fichierTemp), `# ${titre}\r\n`, 'utf8');
    ordre = ordre.map(n => (n === NOUVEAU ? nouveauNom : n));
    if (Object.prototype.hasOwnProperty.call(parents, NOUVEAU)) { parents[nouveauNom] = parents[NOUVEAU]; delete parents[NOUVEAU]; }
    for (const k of Object.keys(parents)) if (parents[k] === NOUVEAU) parents[k] = nouveauNom;
    // on lui donne un numéro provisoire très grand, renumeroter() le mettra à sa place
    fs.renameSync(path.join(ONGLETS, fichierTemp), path.join(ONGLETS, `9999_${nouveauNom}.md`));
  }

  const attendus = new Set([...existants].filter(n => !supprimer.includes(n)));
  if (nouveauNom) attendus.add(nouveauNom);
  const recus = new Set(ordre);
  if (recus.size !== ordre.length || recus.size !== attendus.size || [...attendus].some(n => !recus.has(n))) {
    if (nouveauNom) fs.unlinkSync(path.join(ONGLETS, `9999_${nouveauNom}.md`));
    throw new Error("La liste des onglets a changé entre-temps : recharge la page et recommence.");
  }

  // corbeille : on ne supprime jamais vraiment, on range dans Onglets/_corbeille
  const corbeille = {};
  if (supprimer.length) {
    fs.mkdirSync(CORBEILLE, { recursive: true });
    const date = new Date().toISOString().slice(0, 19).replace(/[:T]/g, '-');
    for (const n of supprimer) {
      const it = items.find(o => o.nom === n);
      for (const e of ['.md', '.html']) {
        const p = path.join(ONGLETS, it.stem + e);
        if (fs.existsSync(p)) fs.renameSync(p, path.join(CORBEILLE, `${date}_${it.stem}${e}`));
      }
      corbeille[it.file] = true;
    }
  }

  // parents : seulement des noms qui existent, et pas de boucle
  const propre = {};
  for (const n of ordre) {
    let p = parents[n];
    if (!p || !recus.has(p) || p === n) p = null;
    propre[n] = p;
  }
  for (const n of ordre) {
    const vus = new Set([n]);
    let p = propre[n];
    while (p) { if (vus.has(p)) { propre[n] = null; break; } vus.add(p); p = propre[p]; }
  }
  ecrireStructure({ parents: propre });

  const renommes = renumeroter(ordre);
  let cree = null;
  if (nouveauNom) {
    cree = fichiersMd().find(o => o.nom === nouveauNom).file;
    genererHtml(cree);
  }
  return { renommes, cree, corbeille };
}

// Change le titre d'un onglet (la ligne « # … ») et le nom de son fichier.
function renommer(f, titre) {
  const p = fichierSur(f);
  if (!p) throw Object.assign(new Error('Onglet introuvable'), { code: 404 });
  titre = String(titre || '').trim();
  if (!titre) throw new Error('Le titre est vide');
  const it = decouper(f);
  const md = fs.readFileSync(p, 'utf8');
  const nl = md.includes('\r\n') ? '\r\n' : '\n';
  const lignes = md.split(/\r?\n/);
  const i = lignes.findIndex(l => /^# /.test(l));
  if (i >= 0) lignes[i] = '# ' + titre; else lignes.unshift('# ' + titre, '');
  fs.writeFileSync(p, lignes.join(nl), 'utf8');

  let file = f;
  const autres = new Set(fichiersMd().filter(o => o.nom !== it.nom).map(o => o.nom));
  const nom = slugLibre(slug(titre), autres);
  if (nom !== it.nom) {
    const stem = `${it.num}_${nom}`;
    fs.renameSync(p, path.join(ONGLETS, stem + '.md'));
    const h = path.join(ONGLETS, it.stem + '.html');
    if (fs.existsSync(h)) fs.unlinkSync(h);
    file = stem + '.md';
    const s = lireStructure() || { parents: {} };
    const parents = {};
    for (const [k, v] of Object.entries(s.parents)) parents[k === it.nom ? nom : k] = v === it.nom ? nom : v;
    ecrireStructure({ parents });
  }
  genererHtml(file);
  return { file, renommes: file !== f ? { [f]: file } : {}, mtime: fs.statSync(path.join(ONGLETS, file)).mtimeMs };
}

// Le titre d'un onglet d'après son fichier (pour les messages de commit).
function titreDe(file) {
  const it = fichiersMd().find(o => o.file === file);
  if (it) { try { return listeOnglets().find(o => o.file === file).titre; } catch (e) {} }
  return file.replace(/^d+_/, '').replace(/.md$/, '').replace(/_/g, ' ');
}

function json(res, code, data) {
  res.writeHead(code, { 'Content-Type': 'application/json; charset=utf-8', 'Cache-Control': 'no-store' });
  res.end(JSON.stringify(data));
}

function lireCorps(req) {
  return new Promise((ok, ko) => {
    let s = '';
    req.setEncoding('utf8');
    req.on('data', d => (s += d));
    req.on('end', () => { try { ok(JSON.parse(s)); } catch (e) { ko(e); } });
  });
}

const TYPES = { '.html': 'text/html; charset=utf-8', '.js': 'text/javascript; charset=utf-8', '.css': 'text/css; charset=utf-8', '.ico': 'image/x-icon' };

// ---------- arrêt automatique (mode application) ----------
// Quand la fenêtre de l'éditeur se ferme, la page envoie /api/au-revoir. Si aucune page ne se manifeste
// dans les secondes qui suivent (un simple rechargement en redemande une), le serveur s'arrête,
// mais jamais au milieu d'une synchronisation avec GitHub.
let departDemande = 0;
const ARRET_APRES = 5000;
if (APP) setInterval(() => {
  if (!departDemande || Date.now() - departDemande < ARRET_APRES) return;
  if (depot && depot.occupe()) return;
  console.log("Fenêtre de l'éditeur fermée : arrêt du serveur.");
  process.exit(0);
}, 1000);

// Au lancement, le GDD est d'abord récupéré sur GitHub : les demandes de la page attendent que ce soit fait.
let finDemarrage;
const pret = new Promise(ok => (finDemarrage = ok));
let erreurDemarrage = null;

const serveur = http.createServer(async (req, res) => {
  const url = new URL(req.url, 'http://localhost');
  if (url.pathname === '/api/au-revoir') { departDemande = Date.now(); res.writeHead(204); return res.end(); }
  if (url.pathname === '/api/identite') return json(res, 200, { gdd: DOSSIER_GDD });
  if (req.method === 'GET') departDemande = 0;   // une page est (encore) ouverte
  try {
    if (url.pathname.startsWith('/api/')) await pret;
    if (url.pathname === '/api/onglets') return json(res, 200, listeOnglets());

    if (url.pathname === '/api/onglet' && req.method === 'GET') {
      const p = fichierSur(url.searchParams.get('f'));
      if (!p) return json(res, 404, { erreur: 'Onglet introuvable' });
      return json(res, 200, { md: fs.readFileSync(p, 'utf8'), mtime: fs.statSync(p).mtimeMs });
    }

    if (url.pathname === '/api/onglet' && req.method === 'POST') {
      const { f, md, mtime, forcer } = await lireCorps(req);
      const p = fichierSur(f);
      if (!p) return json(res, 404, { erreur: 'Onglet introuvable' });
      const actuel = fs.statSync(p).mtimeMs;
      if (!forcer && Math.abs(actuel - mtime) > 1) {
        return json(res, 409, { erreur: 'Le fichier a été modifié ailleurs', md: fs.readFileSync(p, 'utf8'), mtime: actuel });
      }
      const ancien = fs.readFileSync(p, 'utf8');
      const texte = ancien.includes('\r\n') ? md.replace(/\r?\n/g, '\r\n') : md.replace(/\r\n/g, '\n');
      fs.writeFileSync(p, texte, 'utf8');
      genererHtml(path.basename(p));
      return json(res, 200, { mtime: fs.statSync(p).mtimeMs });
    }

    if (url.pathname === '/api/arbre' && req.method === 'POST') {
      const r = appliquerArbre(await lireCorps(req));
      return json(res, 200, { ...r, liste: listeOnglets() });
    }

    if (url.pathname === '/api/renommer' && req.method === 'POST') {
      const { f, titre } = await lireCorps(req);
      const r = renommer(f, titre);
      return json(res, 200, { ...r, liste: listeOnglets() });
    }

    if (url.pathname === '/api/recherche') {
      const q = (url.searchParams.get('q') || '').trim().toLowerCase();
      if (q.length < 2) return json(res, 200, []);
      const out = [];
      for (const it of listeOnglets()) {
        const lignes = fs.readFileSync(path.join(ONGLETS, it.file), 'utf8').split(/\r?\n/);
        lignes.forEach((l, n) => {
          if (l.toLowerCase().includes(q) && out.length < 200) out.push({ file: it.file, titre: it.titre, ligne: n, texte: l.replace(/[*`#|]/g, ' ').replace(/\s+/g, ' ').trim().slice(0, 160) });
        });
      }
      return json(res, 200, out);
    }

    if (url.pathname === '/api/git/etat') return json(res, 200, { ...(depot ? await depot.etat() : { git: false }), erreurDemarrage });
    if (url.pathname === '/api/git/synchroniser' && req.method === 'POST') {
      if (!depot) return json(res, 200, { ok: false, erreur: 'Synchronisation coupée pour ce dossier.' });
      return json(res, 200, await depot.synchroniser());
    }

    // fichiers de l'interface ; l'icône est le premier .ico du dossier de l'éditeur, quel que soit son nom
    if (url.pathname === '/logo.ico') {
      const ico = fs.readdirSync(PUBLIC).find(f => /\.ico$/i.test(f));
      if (!ico) { res.writeHead(404); return res.end(); }
      res.writeHead(200, { 'Content-Type': TYPES['.ico'], 'Cache-Control': 'no-store' });
      return res.end(fs.readFileSync(path.join(PUBLIC, ico)));
    }
    const nom = url.pathname === '/' ? 'index.html' : url.pathname.slice(1);
    if (!['index.html', 'app.js', 'format.js', 'synchro.js', 'style.css'].includes(nom)) { res.writeHead(404); return res.end(); }
    res.writeHead(200, { 'Content-Type': TYPES[path.extname(nom)], 'Cache-Control': 'no-store' });
    res.end(fs.readFileSync(path.join(PUBLIC, nom)));
  } catch (e) {
    console.error(e);
    json(res, e.code === 404 ? 404 : 500, { erreur: e.message });
  }
});

// Le dossier GDD servi par l'éditeur qui écoute sur ce port (null si ce n'est pas un éditeur du GDD).
function identiteSur(port) {
  return new Promise(ok => {
    const req = http.get({ host: '127.0.0.1', port, path: '/api/identite', timeout: 2000 }, r => {
      let s = '';
      r.on('data', d => (s += d));
      r.on('end', () => { try { ok(JSON.parse(s).gdd || null); } catch (e) { ok(null); } });
    });
    req.on('timeout', () => req.destroy());
    req.on('error', () => ok(null));
  });
}

// Port déjà pris : si c'est cet éditeur-ci, on ouvre simplement sa fenêtre. Si c'est autre chose
// (l'éditeur d'un autre projet, un autre programme), on essaie le port suivant.
let essais = 0;
serveur.on('error', async e => {
  if (e.code !== 'EADDRINUSE') throw e;
  const gdd = await identiteSur(PORT);
  if (gdd && gdd.toLowerCase() === DOSSIER_GDD.toLowerCase()) {
    console.log("L'éditeur tourne déjà : http://localhost:" + PORT);
    ouvrirFenetre();
    setTimeout(() => process.exit(0), 500);
  } else if (++essais <= 10) {
    console.log(`Le port ${PORT} est pris par un autre programme${gdd ? ` (l'éditeur de ${gdd})` : ''} : essai du port ${PORT + 1}.`);
    PORT++;
    serveur.listen(PORT, '127.0.0.1');
  } else {
    console.error('Aucun port libre trouvé pour l\'éditeur.');
    process.exit(1);
  }
});

// Brave en priorité, sinon Edge (présent sur tout Windows) ou Chrome, sinon le navigateur par défaut.
function navigateurApp() {
  if (process.platform === 'darwin') {
    return ['Brave Browser', 'Microsoft Edge', 'Google Chrome'].map(n => `/Applications/${n}.app/Contents/MacOS/${n}`).find(p => fs.existsSync(p)) || null;
  }
  if (process.platform !== 'win32') return null;
  const bases = [process.env.ProgramFiles, process.env['ProgramFiles(x86)'], process.env.LOCALAPPDATA].filter(Boolean);
  const exes = [['BraveSoftware', 'Brave-Browser', 'Application', 'brave.exe'], ['Microsoft', 'Edge', 'Application', 'msedge.exe'], ['Google', 'Chrome', 'Application', 'chrome.exe']];
  for (const exe of exes) for (const base of bases) {
    const p = path.join(base, ...exe);
    if (fs.existsSync(p)) return p;
  }
  return null;
}

// --app : une fenêtre à part, sans barre d'adresse ni onglets. --ouvrir : un onglet du navigateur par défaut.
function ouvrirFenetre() {
  const url = `http://localhost:${PORT}`;
  if (APP) {
    const exe = navigateurApp();
    if (exe) {
      spawn(exe, [`--app=${url}`], { detached: true, stdio: 'ignore' }).unref();
      return;
    }
    console.log('Ni Brave, ni Edge, ni Chrome trouvés : ouverture dans le navigateur par défaut.');
  }
  if (!APP && !process.argv.includes('--ouvrir')) return;
  const commande = process.platform === 'win32' ? `start "" ${url}` : process.platform === 'darwin' ? `open ${url}` : `xdg-open ${url}`;
  exec(commande);
}

// Au lancement : la fenêtre s'ouvre tout de suite, et la dernière version du GDD est récupérée
// sur GitHub avant que la page ne reçoive les onglets.
serveur.listen(PORT, '127.0.0.1', async () => {
  console.log("Éditeur du GDD : http://localhost:" + PORT);
  console.log('Dossier des onglets : ' + ONGLETS);
  if (!APP) console.log('Laisse cette fenêtre ouverte pendant que tu travailles. Ferme-la pour arrêter l\'éditeur.');
  ouvrirFenetre();
  if (depot) {
    console.log('Récupération de la dernière version sur GitHub…');
    const r = await depot.recuperer();
    if (!r.ok) erreurDemarrage = 'Version de GitHub non récupérée : ' + r.erreur;
    console.log(r.ok ? (r.change ? 'GDD mis à jour depuis GitHub.' : 'GDD déjà à jour.') : 'Attention : ' + r.erreur);
  }
  finDemarrage();
});
