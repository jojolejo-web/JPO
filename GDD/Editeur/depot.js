// Synchronisation du GDD avec GitHub, côté serveur. Une seule responsabilité : parler à Git.
// Seul le dossier GDD est enregistré et envoyé : les changements du projet Unity ne sont jamais touchés.
//   etat()          : ce qui reste à envoyer, ce qui est à récupérer (le dépôt distant est consulté toutes les minutes)
//   recuperer()     : git pull (au lancement de l'éditeur)
//   synchroniser()  : commit des onglets modifiés, pull, puis push
const { execFile } = require('child_process');
const path = require('path');
const fs = require('fs');

const FETCH_TOUTES_LES = 60 * 1000;

function creer(dossierGdd, titreDe) {
  let racine = null, gdd = 'GDD', dernierFetch = 0, occupe = false;

  const git = (args, options = {}) => new Promise(ok => {
    execFile('git', args, { cwd: racine || dossierGdd, windowsHide: true, timeout: options.timeout || 60000, maxBuffer: 1 << 22 },
      (err, stdout, stderr) => ok({ ok: !err, out: String(stdout), err: String(stderr || (err && err.message) || '') }));
  });

  // Trouve le dépôt une fois : null si Git n'est pas installé ou si le GDD n'est pas dans un dépôt.
  async function preparer() {
    if (racine) return true;
    const r = await git(['rev-parse', '--show-toplevel']);
    if (!r.ok) return false;
    racine = r.out.trim();
    gdd = path.relative(racine, dossierGdd).split(path.sep).join('/') || '.';
    return true;
  }

  // Un verrou de Git laissé par une fenêtre fermée en pleine synchronisation bloquerait tout :
  // s'il a plus de 3 minutes (nos commandes s'arrêtent avant), on le retire.
  function retirerVieuxVerrou() {
    const verrou = path.join(racine, '.git', 'index.lock');
    try { if (Date.now() - fs.statSync(verrou).mtimeMs > 3 * 60 * 1000) fs.unlinkSync(verrou); } catch (e) { /* pas de verrou */ }
  }

  // Les fichiers du GDD modifiés depuis le dernier commit.
  async function fichiersModifies() {
    const r = await git(['status', '--porcelain=v1', '-z', '--untracked-files=all', '--', gdd]);
    if (!r.ok) return [];
    const out = [];
    const parts = r.out.split('\0').filter(Boolean);
    for (let i = 0; i < parts.length; i++) {
      const code = parts[i].slice(0, 2);
      out.push(parts[i].slice(3));
      if (code.includes('R') || code.includes('C')) i++;   // renommage : le nom d'origine suit
    }
    return out;
  }

  // Commits pas encore envoyés (enAvance) et commits de GitHub pas encore récupérés (enRetard).
  async function ecart() {
    const r = await git(['rev-list', '--left-right', '--count', 'HEAD...@{u}']);
    if (!r.ok) return { enAvance: 0, enRetard: 0, sansSuivi: true };
    const [a, b] = r.out.trim().split(/\s+/).map(Number);
    return { enAvance: a || 0, enRetard: b || 0 };
  }

  async function etat() {
    if (!(await preparer())) return { git: false };
    if (!occupe && Date.now() - dernierFetch > FETCH_TOUTES_LES) {
      dernierFetch = Date.now();
      git(['fetch', '--quiet'], { timeout: 30000 });   // en fond : la réponse ne l'attend pas
    }
    const fichiers = (await fichiersModifies()).filter(f => f.endsWith('.md') || f.endsWith('.json'));
    return { git: true, occupe, fichiers, ...(await ecart()) };
  }

  // Message du commit : les titres des onglets touchés.
  function message(fichiers) {
    const titres = [...new Set(fichiers.filter(f => f.endsWith('.md')).map(f => titreDe(path.basename(f))))];
    if (titres.length === 0) return 'GDD : arbre des onglets';
    const liste = titres.length > 5 ? titres.slice(0, 5).join(', ') + '…' : titres.join(', ');
    return 'GDD : ' + liste;
  }

  async function tirer() {
    const r = await git(['pull', '--rebase', '--autostash', '--quiet'], { timeout: 120000 });
    if (r.ok) return null;
    await git(['rebase', '--abort']);
    if (/conflict|conflit/i.test(r.out + r.err))
      return "Conflit : le même onglet a été modifié sur un autre PC. Rien n'est perdu, mais il faut le régler à la main (ou demander à Claude).";
    return 'Impossible de récupérer la version de GitHub : ' + premiereLigne(r.err);
  }

  async function recuperer() {
    if (!(await preparer())) return { ok: false, erreur: "Git n'est pas installé, ou le GDD n'est pas dans le dépôt." };
    if (occupe) return { ok: false, erreur: 'Une synchronisation est déjà en cours.' };
    occupe = true;
    retirerVieuxVerrou();
    try {
      const avant = (await git(['rev-parse', 'HEAD'])).out.trim();
      const err = await tirer();
      dernierFetch = Date.now();
      if (err) return { ok: false, erreur: err };
      const apres = (await git(['rev-parse', 'HEAD'])).out.trim();
      return { ok: true, change: avant !== apres };
    } finally { occupe = false; }
  }

  async function synchroniser() {
    if (!(await preparer())) return { ok: false, erreur: "Git n'est pas installé, ou le GDD n'est pas dans le dépôt." };
    if (occupe) return { ok: false, erreur: 'Une synchronisation est déjà en cours.' };
    occupe = true;
    retirerVieuxVerrou();
    try {
      const fichiers = await fichiersModifies();
      let commit = null;
      if (fichiers.length > 0) {
        commit = message(fichiers);
        await git(['add', '-A', '--', gdd]);
        const c = await git(['commit', '--quiet', '-m', commit, '--', gdd]);
        if (!c.ok) {
          if (/user\.(name|email)|Please tell me who you are/i.test(c.err))
            return { ok: false, erreur: 'Git ne connaît pas ton nom sur ce PC : voir « Installer sur un autre PC », étape 3.' };
          return { ok: false, erreur: "Impossible d'enregistrer dans Git : " + premiereLigne(c.err) };
        }
      }
      const avant = (await git(['rev-parse', 'HEAD'])).out.trim();
      const errPull = await tirer();
      if (errPull) return { ok: false, erreur: errPull, commit };
      const recu = (await git(['rev-list', '--count', `${avant}..HEAD`])).out.trim() !== '0';
      const { enAvance } = await ecart();
      if (enAvance > 0) {
        const p = await git(['push', '--quiet'], { timeout: 120000 });
        if (!p.ok) return { ok: false, erreur: "Enregistré sur ce PC, mais pas envoyé sur GitHub : " + premiereLigne(p.err), commit };
      }
      dernierFetch = Date.now();
      return { ok: true, commit, envoye: enAvance > 0, recu };
    } finally { occupe = false; }
  }

  return { etat, recuperer, synchroniser, occupe: () => occupe };
}

const premiereLigne = s => (String(s).split(/\r?\n/).find(l => l.trim()) || 'erreur inconnue').replace(/^(fatal|error): /, '').trim();

module.exports = { creer };
