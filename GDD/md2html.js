// Convertit un .md du GDD en .html à ouvrir dans le navigateur, puis Ctrl+A / Ctrl+C / Ctrl+V dans Google Docs.
// Usage : node md2html.js Combat.md   → crée Combat.html à côté
const fs = require('fs'), path = require('path');
const src = process.argv[2];
const lines = fs.readFileSync(src, 'utf8').replace(/\r/g, '').split('\n');
const esc = s => s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
const inline = s => esc(s).replace(/\*\*(.+?)\*\*/g, '<b>$1</b>').replace(/\*(.+?)\*/g, '<i>$1</i>').replace(/`(.+?)`/g, '$1');
let out = [], i = 0, title = '';
while (i < lines.length) {
  const l = lines[i];
  let m;
  if (!l.trim()) { i++; continue; }
  if ((m = l.match(/^(#{1,4}) (.*)/))) { const n = m[1].length; if (n === 1 && !title) title = m[2]; out.push(`<h${n}>${inline(m[2])}</h${n}>`); i++; continue; }
  if (l.startsWith('|')) {
    const rows = []; while (i < lines.length && lines[i].startsWith('|')) { rows.push(lines[i]); i++; }
    const cells = r => r.replace(/^\||\|$/g, '').split('|').map(c => c.trim());
    const body = rows.filter(r => !/^\|[\s|:-]+\|$/.test(r));
    out.push('<table>' + body.map((r, k) => '<tr>' + cells(r).map(c => k === 0 ? `<td><b>${inline(c)}</b></td>` : `<td>${inline(c)}</td>`).join('') + '</tr>').join('') + '</table>');
    continue;
  }
  if (/^\s*([-*]|\d+\.) /.test(l)) {
    // listes imbriquées selon l'indentation (2 espaces)
    const stack = [];
    while (i < lines.length && /^\s*([-*]|\d+\.) /.test(lines[i])) {
      const mm = lines[i].match(/^(\s*)([-*]|\d+\.) (.*)/);
      const depth = Math.floor(mm[1].length / 2), tag = /\d/.test(mm[2]) ? 'ol' : 'ul';
      while (stack.length > depth + 1) out.push(`</li></${stack.pop()}>`);
      if (stack.length === depth + 1) out.push('</li>');
      else out.push(`<${tag}>`), stack.push(tag);
      out.push('<li>' + inline(mm[3]));
      i++;
    }
    while (stack.length) out.push(`</li></${stack.pop()}>`);
    continue;
  }
  const para = []; while (i < lines.length && lines[i].trim() && !/^(#|\||\s*([-*]|\d+\.) )/.test(lines[i])) { para.push(lines[i].trim()); i++; }
  out.push(`<p>${inline(para.join(' '))}</p>`);
}
const html = `<!doctype html><html lang="fr"><head><meta charset="utf-8"><title>${esc(title)}</title>
<style>body{font-family:Arial,sans-serif;max-width:800px;margin:24px auto;padding:0 16px;color:#000;background:#fff;line-height:1.4}
table{border-collapse:collapse;margin:8px 0}td{border:1px solid #999;padding:4px 8px;vertical-align:top}</style></head>
<body>${out.join('\n')}</body></html>`;
const dest = src.replace(/\.md$/, '.html');
fs.writeFileSync(dest, html);
console.log('Créé : ' + path.resolve(dest));
