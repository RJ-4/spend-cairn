/* Every screen, built from one set of parts. Colours come only from theme.css. */
const TONE = { ren: 1, tax: 2, gro: 3, din: 4, bil: 1, fue: 5, sho: 2, hea: 3, tra: 4, oth: 5, ent: 1 };

/* ---- Stones ---- */
const stonePath = (w, h, s) => {
  const a = ((s * 37) % 17) / 100, b = ((s * 53) % 19) / 100;
  return `M0 ${h * .56}C0 ${h * .14} ${w * .1} 0 ${w * (.3 + a)} ${h * .01}S${w * .93} ${h * (.02 + b / 2)} ${w} ${h * .46}S${w * .9} ${h} ${w * (.6 + b)} ${h * .99}S0 ${h * .98} 0 ${h * .56}Z`;
};
const stone = (x, y, w, h, s, tone) => `<path class="st s${tone}" transform="translate(${x} ${y})" d="${stonePath(w, h, s)}"/>`;
/* Decorative pile: widths from 0 to 1, top stone first */
const mini = (sizes, w = 150, h = 26) => {
  let y = 0;
  const s = sizes.map((k, i) => { const r = stone((w - w * k) / 2 + (i % 2 ? 5 : -4) * (k < .9), y, w * k, h + 1.5, i + 3, (i % 5) + 1); y += h; return r; }).join('');
  return `<svg width="${w}" height="${y + 4}" viewBox="0 0 ${w} ${y + 4}" aria-hidden="true">${s}</svg>`;
};
/* Home pile. Widths use a square root so small categories stay visible */
function pile(list) {
  const W = 196, rows = [...list].reverse(), max = list[0].v;
  let y = 0, svg = '', labels = '';
  rows.forEach((x, i) => {
    const h = i >= rows.length - 2 ? 54 : 40, w = Math.max(30, Math.sqrt(x.v / max) * W), off = ((i * 29) % 11) - 5;
    svg += stone((W - w) / 2 + (w > 180 ? 0 : off), y, w, h + 1.5, i + 2, TONE[x.c]);
    labels += `<div class="lb" style="height:${h}px"><span>${x.name}</span><b>${rs(x.v)}</b></div>`;
    y += h;
  });
  return `<div class="pile"><svg width="${W}" height="${y + 8}" viewBox="0 0 ${W} ${y + 8}" aria-hidden="true">${svg}</svg><div>${labels}</div></div><div class="ground"></div>`;
}

/* ---- Parts ---- */
const cur = t => t.replace('₹', '<span class="cur">₹</span>');   // Hind has the clearer rupee sign, so large Laila amounts borrow it
const lbl = t => `<span class="t">${t}</span>`;   // nudged down, because Hind sits high in its line
const btn = (t, c = '', icon = '') => `<div class="btn ${c}">${icon ? ic(icon, 20) : ''}${lbl(t)}</div>`;
const ib = (n, c = '') => `<div class="ib ${c}">${ic(n)}</div>`;
const av = (l = 'A') => `<span class="av">${l}</span>`;
const head = (t, right = '', left = 'back') => `<div class="top">${left ? ib(left) : ''}<h3>${t}</h3>${right}</div>`;
const nav = on => `<div class="nav">${each([['home', 'Home'], ['list', 'Expenses'], 0, ['chart', 'Analysis'], ['chat', 'Chat']], x => x ? `<div class="ni ${x[1] === on ? 'on' : ''}">${ic(x[0])}<span>${x[1]}</span></div>` : `<div class="plus">${ic('plus', 28)}</div>`)}</div>`;
const seg = (o, on = 0, cols = `repeat(${o.length},1fr)`, icon = {}) => `<div class="seg" style="--c:${cols}">${each(o, (t, i) => `<span class="${i === on ? 'on' : ''}">${icon[i] ? ic(icon[i], 16) : ''}${lbl(t)}</span>`)}</div>`;
const fbar = (a, b) => `<div class="fbar"><span>${a}${ic('down', 18)}</span><span>${b}${ic('down', 18)}</span></div>`;
const badge = c => `<span class="bdg k${TONE[c]}">${ic(c, 20)}</span>`;
const tog = on => `<div class="tg ${on ? 'on' : ''}"><i></i></div>`;
const row = (i, t, right = '', sub = '') => `<div class="rw">${ic(i)}<span class="g ${sub ? '' : 't1'}">${t}${sub ? `<small>${sub}</small>` : ''}</span>${right}</div>`;
const val = (v, icon = '') => `<span class="vl"><span class="t1">${v}</span>${icon ? ic(icon, 18) : ''}</span>`;
const go = ic('next', 18);
const fld = (l, v) => `<div class="fld"><label>${l}</label><div>${v}</div></div>`;
const tabs = on => `${head('Analysis', av(), '')}<div class="tabs">${each(['Breakdown', 'Trend', 'Compare'], t => `<span class="${t === on ? 'on' : ''}">${t}</span>`)}</div>`;
const period = label => `<div class="per">${ib('back')}<div class="pm">${label}${ic('down', 18)}</div>${ib('next', 'dim')}${av()}</div>`;
const hero = (m, p, b) => `<div class="hd"><small>My expenses</small><div class="huge">${rsBig(m)}</div><div class="sub"><span>Total paid <b>${rs(p)}</b></span><span>Pending back <b>${rs(b)}</b></span></div></div>`;
const who = (n, m) => `<div class="who">${mini([.4, .7, 1], 70, 17)}<div><b>${n}</b><small>${m}</small></div></div>`;

/* ---- Expense form: one layout for add, edit, error and offline ----
   The strip shows only when amount paid differs from the bill or something is expected back (or the user opens it).
   The repayment choice shows only when something is expected back (MON-4). */
function form(f) {
  const cell = (l, v, c = '') => `<div class="${c}"><small>${l}</small><b>${v}</b></div>`;
  const shared = f.back && f.back !== '0';
  return `${head(f.title, f.edit ? ib('trash') : '', f.edit ? 'back' : 'close')}
  <div class="scroll pad">
    <div class="amt"><label>Bill amount</label><div><span class="cur">₹</span>${f.bill}${f.edit || f.err ? '' : '<i class="caret"></i>'}</div></div>
    ${f.open ? `<div class="strip">${cell('Amount paid', '₹' + f.paid)}${cell('Expected back', '₹' + f.back, f.err ? 'bad' : '')}${f.err ? '' : cell('My expense', '₹' + f.mine, 'res')}</div>` : ''}
    ${f.err ? `<p class="er">${ic('warn', 18)}<span>${f.err}</span></p>` : ''}
    ${shared ? `<label class="lbl">Has it come back?</label>${seg(['Pending', 'Received', 'Not coming back'], 0, '1fr 1fr 1.35fr')}` : ''}
    ${fld('Description', f.desc)}
    <label class="lbl">Date</label>${seg(['Today', 'Yesterday', f.date || 'Other date'], f.day, '1fr 1fr 1.2fr', { 2: 'calendar' })}
    <label class="lbl">Payment mode</label>${seg(MODES.map(m => m.replace('/', '/<wbr>')), MODES.indexOf(f.mode), 'repeat(3,1fr)')}
    ${f.open || f.edit ? `<div class="fld pick"><label>Category</label><div>${f.c ? badge(f.c) + CAT[f.c] : 'Not chosen'}${ic('down', 18)}</div></div>` : ''}
    ${f.open ? fld('Notes', f.notes || '<span class="ph0">Add a note</span>') : `<div class="mr">${ic('plus', 20)}${f.edit ? 'Amount paid, sharing or notes' : 'Amount paid, sharing, category or notes'}</div>`}
  </div>
  ${f.off ? `<div class="toast">${ic('offline')}<div><b>${OFFLINE[0]}</b>${OFFLINE[1]}</div></div>` : ''}
  <div class="foot">${btn(f.off ? 'Retry' : f.edit ? 'Save changes' : 'Save expense')}</div>`;
}
const over = d => `<div class="scrim"><div class="slip ${d.bad ? 'bad' : ''}"><h2>${d.t}</h2><p>${d.p}</p>${btn(d.yes, d.bad ? 'red' : '')}${d.no ? btn(d.no, 'ghost') : ''}</div></div>`;

/* ---- Message screens ---- */
const ART = { update: [.3, .5, .72, 1], notopen: [1], full: [.2, .28, .36, .44, .52, .6, .7, .8, .9, 1], noconn: [.34, .6, 1], maint: [.5, 1] };
const gate = k => { const g = GATE[k]; return `<div class="gate"><div class="art">${mini(ART[k], 180, k === 'full' ? 21 : 34)}<div class="ground"></div></div><h2>${g.t}</h2><p>${g.p}</p>${g.x ? `<p>${g.x}</p>` : ''}</div>${g.b ? `<div class="foot">${btn(g.b)}</div>` : ''}`; };

/* ---- Analysis ---- */
const headTotal = (t, v) => `<div class="ht"><h4>${t}</h4><b>${cur(rs(v))}</b></div>`;
const calendar = () => {   // 1 Dec 2026 is a Tuesday, weeks start on Monday
  const step = v => v === 0 ? 0 : v < 500 ? 1 : v < 1500 ? 2 : v < 5000 ? 3 : 4;
  const short = v => v >= 1000 ? (v / 1000).toFixed(1).replace('.0', '') + 'k' : Math.round(v);
  let c = '<div></div>';
  for (let d = 1; d <= 31; d++) c += d > 23 ? `<div class="fut"><span>${d}</span></div>` : `<div class="h${step(DAILY[d - 1])}" title="${d} Dec: ${rs(DAILY[d - 1])}"><span>${d}</span><b>${short(DAILY[d - 1])}</b></div>`;
  return `<div class="cal">${each([...'MTWTFSS'], x => `<small>${x}</small>`)}${c}</div>`;
};

/* ---- Chat ---- */
const chatScreen = k => `${head('Chat', '<div class="tx">New chat</div>', '')}<div class="scroll cv"><div class="pad">${each(CHAT[k], m => {
  if (m.u) return `<div class="u">${m.u}</div>`;
  if (m.a) return `<div class="a">${m.a}</div>`;
  if (m.picks) return `<div class="crd np">${each(m.picks, e => `<div class="ex">${badge(e.cat)}<span class="g">${e.desc}<small>${e.day} December 2026</small></span><b>${rs(e.mine)}</b></div>`)}</div>`;
  if (m.total) return `<div class="crd"><small>${m.total.t}</small><div class="big">${cur(m.total.main)}</div><p>${m.total.per}</p><p>View: ${m.total.view}</p><div class="acts"><span class="tb">See these ${m.total.n} expenses</span></div></div>`;
  const c = m.card;
  return `<div class="crd ${c.bad ? 'bad' : ''}"><small>${c.t}</small>${c.main ? `<div class="big">${cur(c.main)}</div>` : `<p class="nm">${c.sub}</p>`}${c.rows ? each(c.rows, r => `<div class="kv"><span>${r[0]}</span><b>${r[1]}</b></div>`) : each(c.diff, r => `<div class="df"><span>${r[0]}</span><s>${r[1]}</s>${ic('next', 16)}<b>${r[2]}</b></div>`)}<div class="acts"><span class="tb">Cancel</span><span class="tb">Edit</span>${btn('Confirm', c.bad ? 'red' : '')}</div></div>`;
})}</div></div><div class="ask"><div class="in">Ask, or describe an expense</div><div class="snd">${ic('send')}</div></div>${nav('Chat')}`;

/* ---- Screens ---- */
const SCREEN = {
  login: () => `<div class="lgart">${mini([.16, .26, .36, .5, .66, .82, 1], 230, 42)}</div><div class="lg"><h1>SpendCairn</h1><p>Know what you really spent, apart from what you paid for others.</p><div class="btn goog">${google}${lbl('Continue with Google')}</div><small>By continuing, you confirm you are 18 or older and accept the <u>privacy notice</u>.</small></div>`,

  home: () => `${period('December 2026')}<div class="scroll">${hero(T.mine, T.paid, T.pending)}<div class="pad">${seg(['My expenses', 'Total paid'])}</div>${pile(BYCAT)}</div>${nav('Home')}`,
  empty: () => `${period('23 December 2026')}<div class="scroll">${hero(0, 0, 0)}<div class="nil"><svg width="120" height="34" viewBox="0 0 120 34" aria-hidden="true">${stone(10, 4, 100, 28, 4, 3)}</svg><div class="ground"></div><h2>No expenses on this day</h2><p>Add one and it becomes the first stone.</p>${btn('Add expense')}</div></div>${nav('Home')}`,

  list: () => `${head('Expenses', av(), '')}<div class="srch"><div class="find">${ic('search', 20)}<span>Search expenses</span></div><div class="sortb">${ic('sort')}</div></div>${fbar('Current month', 'All categories')}
    <div class="tri"><div><small>My expenses</small><b>${rs(T.mine)}</b></div><div><small>Total paid</small><b>${rs(T.paid)}</b></div><div><small>Pending back</small><b>${rs(T.pending)}</b></div></div>
    <div class="scroll led">${each(DAYS, d => `<div class="dh"><b>${d.d}</b><span>Dec<small>${d.d === 23 ? 'Today, ' : d.d === 22 ? 'Yesterday, ' : ''}${WD(d.d)}</small></span><b>${rs(d.sum)}</b></div>${each(d.items, e => `<div class="ex">${badge(e.cat)}<span class="g">${e.desc}<small>${e.busy ? 'Categorizing…' : CAT[e.cat]}, ${e.mode}</small>${e.pending ? `<small class="pend">${ic('clock', 14)}${rs(e.back)} pending back</small>` : ''}</span><span class="am"><b>${rs(e.mine)}</b>${e.paid !== e.mine ? `<small>of ${rs(e.paid)}</small>` : ''}</span></div>`)}`)}</div>${nav('Expenses')}`,

  filter: () => `${head('Filter expenses', '<div class="tx">Clear</div>', 'close')}<div class="scroll pad two"><div><h4>Period</h4>${each(PERIODS, p => `<div class="op ${p === 'Custom dates' ? 'on' : ''}"><i></i>${p}</div>`)}</div><div><h4>Categories</h4>${each(Object.values(CAT), c => { const on = c === 'Tax payments'; return `<div class="op bx ${on ? 'on' : ''}"><i>${on ? ic('check', 14) : ''}</i>${c}</div>`; })}</div></div><p class="say">Tax payments, 1 Apr - 23 Dec 2026</p><div class="foot">${btn('Show expenses')}</div>`,

  add: () => form(FORM.add), plain: () => form(FORM.plain), less: () => form(FORM.less), edit: () => form(FORM.edit), err: () => form(FORM.err), off: () => form(FORM.off),
  del: () => form(FORM.edit) + over(DIALOG.del), conflict: () => form(FORM.edit) + over(DIALOG.conflict),

  breakdown: () => `${tabs('Breakdown')}${fbar('Current month', 'My expenses')}<div class="scroll pad">${headTotal('1-23 Dec 2026', T.mine)}${each(BYCAT, x => `<div class="br">${badge(x.c)}<div class="g"><div><span>${x.name}</span><b>${rs(x.v)}</b></div><div><span class="pb"><i style="width:${x.pct}%"></i></span><em>${x.pct}%</em></div></div></div>`)}</div>${nav('Analysis')}`,

  trend: () => `${tabs('Trend')}${fbar('December 2026', 'My expenses')}<div class="scroll pad">${headTotal('December, day by day', T.mine)}${calendar()}${headTotal('2026, month by month', YEAR.reduce((a, b) => a + b, 0))}<div class="yr">${each(YEAR, (v, i) => `<div><span>${MON[i]}</span><p><i style="width:${v / Math.max(...YEAR) * 100}%" class="${i === 11 ? 'now' : ''}"></i></p><b>${rs(v)}</b></div>`)}</div><p class="hint">December runs to today, 23 Dec.</p></div>${nav('Analysis')}`,

  compare: () => `${tabs('Compare')}${fbar('With November', 'My expenses')}<div class="scroll pad"><div class="cmpt"><small>1-23 Dec compared with 1-23 Nov</small><div class="huge">+${rsBig(T.mine - PREV.nov.total)}</div><p>${pctChange(T.mine, PREV.nov.total)}, from ${rs(PREV.nov.total)} to ${rs(T.mine)}</p></div><div class="cmp"><div class="th"><span>Category</span><span>Nov</span><span>Dec</span><span>Change</span></div>${each(CMP, x => `<div><span>${x.name}</span><span>${num(x.was)}</span><span>${num(x.now)}</span><b>${x.diff > 0 ? '+' : x.diff < 0 ? '-' : ''}${num(x.diff)}<small>${pctChange(x.now, x.was)}</small></b></div>`)}<div class="res"><span>Total</span><span>${num(PREV.nov.total)}</span><span>${num(T.mine)}</span><b>+${num(T.mine - PREV.nov.total)}<small>${pctChange(T.mine, PREV.nov.total)}</small></b></div></div></div>${nav('Analysis')}`,

  chatAdd: () => chatScreen('chatAdd'), chatEdit: () => chatScreen('chatEdit'), chatPick: () => chatScreen('chatPick'), chatAsk: () => chatScreen('chatAsk'),

  profile: () => `${head('Profile')}<div class="scroll">${who('Asha Rao', 'as***@example.com')}<div class="rows">${row('user', 'Display name', val('Asha Rao', 'edit'))}${row('people', 'Admin', go)}${row('shield', 'Privacy notice', go)}${row('info', 'App version', val('1.0.0'))}</div><div class="pad out">${btn('Log out', 'ghost', 'logout')}<div class="tx red">Delete account</div></div></div>`,
  delacc: () => `${head('')}<div class="wipe"><h1>Delete everything?</h1><div class="art">${mini([.5, 1], 150, 30)}<div class="ground"></div></div><p>Your account and ${USERS[0].cnt} expenses are deleted and you are logged out. This cannot be undone. Backups may keep copies for a while.</p><label>Type DELETE to confirm</label><div class="in">DELETE</div>${btn('Delete account')}</div>`,

  admin: () => `${head('Admin')}<div class="scroll"><div class="q4 pad">${each([['people', STATS.total, 'users, of 10'], ['clock', STATS.active, 'active in 48 hours'], ['user', STATS.inactive, 'inactive'], ['list', STATS.exp, 'expenses recorded']], q => `<div>${ic(q[0], 20)}<b>${q[1]}</b><small>${q[2]}</small></div>`)}</div><div class="rows">${row('wrench', 'Maintenance mode', tog(0), 'Only admins can use the app')}${row('logout', 'Log out all users', '', 'Ends every session except this one')}</div><div class="ut pad"><div class="th"><span>User</span><span>Last active</span><span>Expenses</span></div>${each(USERS, u => `<div>${av(u.n[0])}<span>${u.n}<small>${u.blocked ? ic('lock', 13) + 'Blocked' : u.admin ? 'Admin, chat on' : u.chat ? 'Chat on' : 'Chat off'}</small></span><span>${u.seen}</span><b>${u.cnt}</b>${go}</div>`)}</div></div>`,
  user: () => `${head('User')}<div class="scroll">${who('Meera Iyer', 'me***@example.com')}<div class="rows">${row('calendar', 'Signed up', val('9 Sep 2026'))}${row('clock', 'Last active', val('Yesterday'))}${row('list', 'Expenses', val('198'))}${row('chat', 'Chat assistant', tog(0), 'Applies from the next message')}</div><div class="pad out">${btn('Block this user', 'red', 'lock')}<p class="hint">Blocking logs them out at once and stops them logging in. You can unblock them later.</p><p class="hint">Amounts, descriptions, categories, notes and chats are never shown to admins.</p></div></div>`,

  update: () => gate('update'), noconn: () => gate('noconn'), notopen: () => gate('notopen'), full: () => gate('full'), maint: () => gate('maint'),
};
const phone = id => `<div class="ph p-${id}">${statusBar}${SCREEN[id]()}${gesture}</div>`;
