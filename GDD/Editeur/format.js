// Conversion entre le Markdown des onglets et l'éditeur.
// Même sous-ensemble que md2html.js : titres (# à ####), paragraphes, listes à puces ou numérotées
// (imbriquées par 2 espaces), tableaux, gras (**), italique (*) et code (`).
// Utilisable dans le navigateur (window.GddFormat) et dans Node (require).
(function (root) {
  const LIST_RE = /^\s*([-*]|\d+\.) /;

  // ---------- Markdown -> modèle ----------
  function parse(md) {
    const lines = md.replace(/\r/g, '').split('\n');
    const blocks = [];
    let i = 0;
    while (i < lines.length) {
      const l = lines[i];
      let m;
      if (!l.trim()) { i++; continue; }
      if ((m = l.match(/^(#{1,6}) (.*)/))) { blocks.push({ t: 'h', n: Math.min(m[1].length, 4), text: m[2].trim() }); i++; continue; }
      if (l.startsWith('|')) {
        const rows = [];
        while (i < lines.length && lines[i].startsWith('|')) { rows.push(lines[i]); i++; }
        const body = rows.filter(r => !/^\|[\s|:-]+\|\s*$/.test(r));
        blocks.push({ t: 'table', rows: body.map(r => r.trim().replace(/^\||\|$/g, '').split('|').map(c => c.trim())) });
        continue;
      }
      if (LIST_RE.test(l)) {
        const items = [];
        while (i < lines.length && LIST_RE.test(lines[i])) {
          const mm = lines[i].match(/^(\s*)([-*]|\d+\.) (.*)/);
          items.push({ depth: Math.floor(mm[1].length / 2), ordered: /\d/.test(mm[2]), text: mm[3].trim() });
          i++;
        }
        blocks.push({ t: 'list', items });
        continue;
      }
      const para = [];
      while (i < lines.length && lines[i].trim() && !/^(#|\||\s*([-*]|\d+\.) )/.test(lines[i])) { para.push(lines[i].trim()); i++; }
      blocks.push({ t: 'p', text: para.join(' ') });
    }
    return blocks;
  }

  // ---------- modèle -> Markdown ----------
  function toMd(blocks) {
    const out = [];
    for (const b of blocks) {
      if (b.t === 'h') out.push('#'.repeat(b.n) + ' ' + b.text);
      else if (b.t === 'p') out.push(b.text);
      else if (b.t === 'table') {
        const cols = Math.max(...b.rows.map(r => r.length));
        const line = r => '| ' + Array.from({ length: cols }, (_, k) => (r[k] || '').replace(/\|/g, '/')).join(' | ') + ' |';
        const rows = b.rows.map(line);
        rows.splice(1, 0, '|' + '---|'.repeat(cols));
        out.push(rows.join('\n'));
      } else if (b.t === 'list') {
        const counters = [];
        const lines = b.items.map(it => {
          counters.length = it.depth + 1;
          counters[it.depth] = (counters[it.depth] || 0) + 1;
          return '  '.repeat(it.depth) + (it.ordered ? counters[it.depth] + '.' : '-') + ' ' + it.text;
        });
        out.push(lines.join('\n'));
      }
    }
    return out.join('\n\n') + '\n';
  }

  // ---------- modèle -> HTML de l'éditeur ----------
  const esc = s => s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
  function inlineHtml(s) {
    return esc(s)
      .replace(/`(.+?)`/g, '<code>$1</code>')
      .replace(/\*\*(.+?)\*\*/g, '<b>$1</b>')
      .replace(/\*(.+?)\*/g, '<i>$1</i>');
  }
  function toHtml(blocks) {
    const out = [];
    for (const b of blocks) {
      if (b.t === 'h') out.push(`<h${b.n}>${inlineHtml(b.text) || '<br>'}</h${b.n}>`);
      else if (b.t === 'p') out.push(`<p>${inlineHtml(b.text) || '<br>'}</p>`);
      else if (b.t === 'table') {
        out.push('<table><tbody>' + b.rows.map((r, k) => '<tr>' + r.map(c => {
          const tag = k === 0 ? 'th' : 'td';
          return `<${tag}>${inlineHtml(c) || '<br>'}</${tag}>`;
        }).join('') + '</tr>').join('') + '</tbody></table>');
      } else if (b.t === 'list') {
        const stack = [];
        let html = '';
        for (const it of b.items) {
          const tag = it.ordered ? 'ol' : 'ul';
          while (stack.length > it.depth + 1) html += `</li></${stack.pop()}>`;
          if (stack.length === it.depth + 1) html += '</li>';
          while (stack.length < it.depth + 1) { html += `<${tag}>`; stack.push(tag); if (stack.length < it.depth + 1) html += '<li>'; }
          html += '<li>' + (inlineHtml(it.text) || '<br>');
        }
        while (stack.length) html += `</li></${stack.pop()}>`;
        out.push(html);
      }
    }
    return out.join('');
  }

  // ---------- DOM de l'éditeur -> modèle ----------
  function wrap(inner, mk) {
    const m = inner.match(/^(\s*)([\s\S]*?)(\s*)$/);
    if (!m[2]) return inner;
    return m[1] + mk + m[2] + mk + m[3];
  }
  function inlineOf(node, skipLists) {
    let s = '';
    for (const c of node.childNodes) {
      if (c.nodeType === 3) { s += c.nodeValue.replace(/[ \n\t]/g, ' '); continue; }
      if (c.nodeType !== 1) continue;
      const tag = c.tagName;
      if (skipLists && (tag === 'UL' || tag === 'OL')) continue;
      if (tag === 'BR') { s += ' '; continue; }
      let inner = inlineOf(c, skipLists);
      const st = c.style || {};
      const bold = tag === 'B' || tag === 'STRONG' || st.fontWeight === 'bold' || +st.fontWeight >= 600;
      const ital = tag === 'I' || tag === 'EM' || st.fontStyle === 'italic';
      if (tag === 'CODE') inner = wrap(inner, '`');
      if (ital) inner = wrap(inner, '*');
      if (bold) inner = wrap(inner, '**');
      s += inner;
    }
    return s;
  }
  const clean = s => s.replace(/\s+/g, ' ').replace(/\*\*\*\*/g, '').replace(/\*\*\s*\*\*/g, ' ').replace(/\s+/g, ' ').trim();

  function listItems(el, depth, items) {
    const ordered = el.tagName === 'OL';
    for (const c of el.childNodes) {
      if (c.nodeType === 3) { const t = clean(c.nodeValue); if (t) items.push({ depth, ordered, text: t }); continue; }
      if (c.nodeType !== 1) continue;
      if (c.tagName === 'UL' || c.tagName === 'OL') { listItems(c, depth + 1, items); continue; }
      const text = clean(inlineOf(c, true));
      const nested = [...c.children].filter(x => x.tagName === 'UL' || x.tagName === 'OL');
      if (text || !nested.length) items.push({ depth, ordered, text });
      for (const n of nested) listItems(n, depth + 1, items);
    }
  }

  function fromDom(root) {
    const blocks = [];
    const pushP = text => { const t = clean(text); if (t) blocks.push({ t: 'p', text: t }); };
    const walk = parent => {
      let loose = '';
      const flush = () => { pushP(loose); loose = ''; };
      for (const c of parent.childNodes) {
        if (c.nodeType === 3) { loose += c.nodeValue; continue; }
        if (c.nodeType !== 1) continue;
        const tag = c.tagName;
        if (/^H[1-6]$/.test(tag)) { flush(); const t = clean(inlineOf(c)); if (t) blocks.push({ t: 'h', n: Math.min(+tag[1], 4), text: t }); }
        else if (tag === 'UL' || tag === 'OL') {
          flush();
          const items = [];
          listItems(c, 0, items);
          // une liste qui commence en profondeur > 0 est remontée à 0
          const min = Math.min(...items.map(x => x.depth));
          items.forEach(x => (x.depth -= min));
          const kept = items.filter(x => x.text);
          if (kept.length) {
            // pas de saut de plus d'un niveau
            for (let k = 0; k < kept.length; k++) { const prev = k ? kept[k - 1].depth : -1; if (kept[k].depth > prev + 1) kept[k].depth = prev + 1; }
            blocks.push({ t: 'list', items: kept });
          }
        } else if (tag === 'TABLE') {
          flush();
          const rows = [...c.querySelectorAll('tr')].map(tr => [...tr.children].map(td => clean(inlineOf(td))));
          if (rows.length) blocks.push({ t: 'table', rows });
        } else if (tag === 'P' || tag === 'DIV' || tag === 'BLOCKQUOTE' || tag === 'SECTION') {
          flush();
          const hasBlock = [...c.children].some(x => /^(H[1-6]|UL|OL|TABLE|P|DIV)$/.test(x.tagName));
          if (hasBlock) walk(c); else pushP(inlineOf(c));
        } else if (tag === 'BR') { flush(); }
        else { loose += inlineOf({ childNodes: [c] }); }
      }
      flush();
    };
    walk(root);
    return blocks;
  }

  const api = { parse, toMd, toHtml, fromDom, inlineHtml };
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
  else root.GddFormat = api;
})(typeof window !== 'undefined' ? window : globalThis);
