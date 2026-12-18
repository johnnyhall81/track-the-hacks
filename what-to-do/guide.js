// Fills <div id="recent" data-tags="A|B" data-types="X|Y" data-sectors="S|T" data-region="UK"> with the latest matching incidents.
(() => {
  const box = document.getElementById('recent');
  if (!box) return;
  const list = (k) => (box.dataset[k] || '').split('|').filter(Boolean);
  const TAGS = list('tags'), TYPES = list('types'), SECTORS = list('sectors'), REGION = box.dataset.region || '';
  const ANY = TAGS.includes('*');
  const NOT_DATA = ['Not disclosed', 'None reported'];
  function parseCSV(text) {
    const rows = []; let row = [], f = '', q = false;
    for (let i = 0; i < text.length; i++) {
      const c = text[i];
      if (q) { if (c === '"') { if (text[i + 1] === '"') { f += '"'; i++; } else q = false; } else f += c; }
      else if (c === '"') q = true;
      else if (c === ',') { row.push(f); f = ''; }
      else if (c === '\n' || c === '\r') { if (c === '\r' && text[i + 1] === '\n') i++; row.push(f); f = ''; if (row.length > 1 || row[0] !== '') rows.push(row); row = []; }
      else f += c;
    }
    if (f !== '' || row.length) { row.push(f); rows.push(row); }
    const head = rows.shift() || [];
    return rows.map((r) => Object.fromEntries(head.map((h, i) => [h, r[i] ?? ''])));
  }
  const el = (t, c, s) => { const e = document.createElement(t); if (c) e.className = c; if (s != null) e.textContent = s; return e; };
  const tagsOf = (r) => (r.data_taken || '').split(/;\s*/).filter((k) => k && !NOT_DATA.includes(k));
  function match(r) {
    if (REGION && !r.region.startsWith(REGION)) return false;
    if (SECTORS.length && !SECTORS.includes(r.sector)) return false;
    if (TYPES.length && !TYPES.includes(r.attack_type)) return false;
    if (ANY) return tagsOf(r).length > 0;
    if (TAGS.length) return tagsOf(r).some((k) => TAGS.includes(k));
    return true;
  }
  fetch('../../data/incidents.csv', {cache: 'no-cache'}).then((r) => r.text()).then((t) => {
    const rows = parseCSV(t).filter(match).sort((a, b) => b.date.localeCompare(a.date)).slice(0, 5);
    if (!rows.length) { box.replaceChildren(el('div', 'small', 'None logged recently.')); return; }
    box.replaceChildren(...rows.map((r) => {
      const d = el('div');
      const dt = new Date(r.date + 'T00:00:00Z').toLocaleDateString('en-GB', {day: 'numeric', month: 'short', timeZone: 'UTC'});
      const shown = TAGS.length && !ANY ? tagsOf(r).filter((k) => TAGS.includes(k)) : tagsOf(r);
      d.append(el('div', 'm', [dt, r.region, shown.join(', ') || r.attack_type].filter(Boolean).join(' · ')));
      const txt = r.event.length > 150 ? r.event.slice(0, 145).replace(/\s\S*$/, '') + '…' : r.event;
      d.append(document.createTextNode(txt + ' '));
      if (r.url) { const a = el('a', null, (r.source || 'Source') + ' ↗'); a.href = r.url; a.target = '_blank'; a.rel = 'noopener'; d.append(a); }
      return d;
    }));
  }).catch(() => box.replaceChildren(el('div', 'small', 'Could not load recent incidents.')));
})();
