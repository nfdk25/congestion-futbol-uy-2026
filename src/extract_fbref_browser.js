/*
 * Extracción de datos de FBref desde el navegador (consola de DevTools).
 *
 * Por qué en el navegador: FBref está detrás de una verificación anti-bots que bloquea
 * requests/pandas.read_html desde scripts. En una pestaña normal de fbref.com, en cambio,
 * fetch() a otras páginas del mismo sitio funciona. El script respeta el límite de FBref
 * (≈10 solicitudes por minuto) con pausas de 6 s.
 *
 * Uso:
 *   1. Abrí https://fbref.com/en/comps/45/Liga-AUF-Uruguaya-Stats y esperá que cargue.
 *   2. Pegá este archivo en la consola (F12 → Console) y presioná Enter.
 *   3. Al terminar se descargan tres archivos: liga_auf_2026.csv, conmebol_2026.csv,
 *      player_minutes_2026.csv. Copialos a data/raw/.
 *
 * La Copa AUF Uruguay no está en FBref: se toma de RSSSF (https://rsssf.org/tablesu/uru2026.html),
 * archivo data/raw/copa_auf_2026.csv.
 */
(async () => {
  const SEASON = 2026;
  const PLAYER_CLUBS = { 'Torque': '03d0f9c5', 'Juventud–LP': 'd1b83524', 'Peñarol': 'e2d73ee6', 'Nacional': '26ebba72' };
  const sleep = ms => new Promise(r => setTimeout(r, ms));
  // FBref esconde varias tablas dentro de comentarios HTML: se quitan antes de parsear.
  const parse = html => new DOMParser().parseFromString(html.replace(/<!--|-->/g, ''), 'text/html');
  const get = async url => { const r = await fetch(url); if (r.status !== 200) throw new Error(url + ' ' + r.status); await sleep(6000); return parse(await r.text()); };
  const cell = (row, stat) => { const c = row.querySelector(`[data-stat="${stat}"]`); return c ? c.innerText.trim() : ''; };
  const download = (name, text) => { const a = document.createElement('a'); a.href = URL.createObjectURL(new Blob([text], { type: 'text/csv' })); a.download = name; a.click(); };

  // 1) Calendario y resultados del Campeonato uruguayo
  const sched = await get(`/en/comps/45/schedule/Liga-AUF-Uruguaya-Scores-and-Fixtures`);
  const rows = [...sched.querySelector('#sched_all').querySelectorAll('tbody tr')].filter(r => cell(r, 'date'));
  const ids = {};
  const liga = rows.map(r => {
    for (const side of ['home_team', 'away_team']) { const a = r.querySelector(`[data-stat=${side}] a`); if (a) ids[cell(r, side)] = a.href.split('/')[5]; }
    return [cell(r, 'date'), cell(r, 'start_time'), cell(r, 'round').replace('Torneo ', ''), cell(r, 'gameweek'),
            cell(r, 'home_team'), cell(r, 'score'), cell(r, 'away_team'), cell(r, 'venue').slice(0, 30), cell(r, 'notes')].join('|');
  });
  download('liga_auf_2026.csv', 'date|time|round|gw|home|score|away|venue|notes\n' + liga.join('\n') + '\n');

  // 2) Partidos de copas CONMEBOL de cada club + links a las fichas de partido
  const conmebol = [], reports = {};
  for (const [team, id] of Object.entries(ids)) {
    const d = await get(`/en/squads/${id}/${SEASON}/all_comps/x`);
    for (const r of d.querySelectorAll('#matchlogs_for tbody tr')) {
      if (!cell(r, 'date')) continue;
      const comp = cell(r, 'comp');
      if (comp !== 'Liga AUF') conmebol.push([team, cell(r, 'date'), cell(r, 'start_time'), comp, cell(r, 'round'), cell(r, 'venue'),
        cell(r, 'goals_for'), cell(r, 'goals_against'), cell(r, 'opponent'), cell(r, 'notes')].join('|'));
      const a = r.querySelector('[data-stat=match_report] a');
      if (team in PLAYER_CLUBS && a) (reports[a.getAttribute('href')] ??= []).push([team, cell(r, 'date'), comp]);
    }
  }
  download('conmebol_2026.csv', 'team|date|time|comp|round|venue|gf|ga|opponent|notes\n' + conmebol.join('\n') + '\n');

  // 3) Minutos por jugador en cada ficha de partido
  const minutes = [];
  for (const [url, owners] of Object.entries(reports)) {
    const d = await get(url);
    for (const [team, date, comp] of owners) {
      const t = d.querySelector(`#stats_${PLAYER_CLUBS[team]}_summary`);
      if (!t) { console.warn('Sin tabla de jugadores', url, team); continue; }
      for (const r of t.querySelectorAll('tbody tr')) {
        const a = r.querySelector('th a');
        minutes.push([date, comp, team, url.split('/')[3], a ? a.getAttribute('href').split('/')[3] : '',
                      r.querySelector('th').innerText.trim(), cell(r, 'position'), cell(r, 'minutes')].join('|'));
      }
    }
  }
  download('player_minutes_2026.csv', 'date|comp|team|match_id|player_id|player|pos|minutes\n' + minutes.join('\n') + '\n');
  console.log('Listo:', liga.length, 'partidos del Campeonato uruguayo,', conmebol.length, 'de copas,', minutes.length, 'filas de minutos');
})();
