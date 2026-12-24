/* Direction B: Khata. A red cloth-bound account book: ruled pages, columns, double-ruled totals. */
(() => {
  const P = (body, cls) => phone('B', body, cls);
  const cover = (mid, { left = '', right = '<div class="av">A</div>', tabs = '' } = {}) => `<div class="cover"><div class="cr">${left}<div class="mid">${mid}</div>${right}</div>${tabs ? `<div class="tabs">${each(['Summary', 'Entries', 'Analysis', 'Chat'], t => `<span class="${t === tabs ? 'on' : ''}">${t}</span>`)}</div>` : ''}</div>`;
  const ib = n => `<div class="ib">${ic(n)}</div>`;
  const plain = (t, l = 'back', r = '') => cover(`<h3>${t}</h3>`, { left: l ? ib(l) : '', right: r });
  const month = (t, tabs) => cover(`<div class="mon">${ib('back')}<b>${t}</b><div class="ib dim">${ic('next')}</div></div>`, { tabs });
  const btn = (t, c = '') => `<div class="btn ${c}">${t}</div>`;
  const addBar = `<div class="foot">${btn(ic('plus') + 'Add expense')}</div>`;
  const pick = (o, on = 0) => `<div class="pk2">${each(o, (t, i) => `<span class="${i === on ? 'on' : ''}"><i></i>${t}</span>`)}</div>`;
  const ln = (l, v, c = '', e = '') => `<div class="ln ${c}"><label>${l}</label><div>${v}</div></div>${e ? `<p class="er">${ic('warn', 16)}${e}</p>` : ''}`;
  const tog = on => `<div class="tg ${on ? 'on' : ''}">${on ? 'On' : 'Off'}<i></i></div>`;
  const totals = z => `<div class="tot3"><div class="m"><small>My expenses</small><div class="huge">${rsBig(z ? 0 : T.mine)}</div></div><div class="s"><span>Total paid<b>${rs(z ? 0 : T.paid)}</b></span><span>Pending back<b>${rs(z ? 0 : T.pending)}</b></span></div></div>`;

  const form = f => {
    const shared = f.back && f.back !== '0';
    return `${plain(f.title, f.edit ? 'back' : 'close', f.edit ? ib('trash') : '')}
    <div class="scroll page">
      ${ln('Date', f.date + ic('calendar', 18))}
      ${ln('Description', f.desc, 'wide')}
      ${ln('Bill amount', `₹${f.bill}${f.edit || f.open ? '' : '<i class="caret"></i>'}`, 'money')}
      <div class="ln col"><label>Payment mode</label>${`<div class="modes">${each(MODES, m => `<span class="${m === f.mode ? 'on' : ''}">${m}</span>`)}</div>`}</div>
      ${f.open ? `<div class="mr">${ic('up', 18)}Fewer details</div>
        <div class="sum">${ln('Amount paid', '₹' + f.paid, f.err ? 'money bad' : 'money', f.err)}${ln('Less expected back', (shared ? '-' : '') + '₹' + f.back, 'money')}${ln('My expense', f.err ? '<small>Needs a valid amount</small>' : '₹' + f.mine, 'money res')}</div>
        ${shared ? `<div class="ln col"><label>Repayment</label>${pick(['Pending', 'Received', 'Not coming back'])}</div>` : ''}
        ${ln('Category', (f.cat || 'Not chosen') + ic('down', 18))}${ln('Notes', f.notes || 'None', 'wide')}` : `<div class="mr">${ic('down', 18)}Amount paid, expected back, category, notes</div>`}
    </div>
    ${f.off ? `<div class="toast">${ic('offline')}<div><b>${OFFLINE[0]}</b>${OFFLINE[1]}</div></div>` : ''}
    <div class="foot">${btn(f.off ? 'Retry' : f.edit ? 'Save changes' : 'Save expense')}</div>`;
  };
  const over = d => `<div class="scrim"><div class="slip"><h2>${d.t}</h2><p>${d.p}</p>${btn(d.yes)}${d.no ? btn(d.no, 'ghost') : ''}</div></div>`;
  const STAMP = { update: 'Old edition', notopen: 'Not open yet', full: 'Full', noconn: 'No connection', maint: 'Closed' };
  const gate = k => { const g = GATE[k]; return P(`${plain('SpendCairn', '')}<div class="scroll page gate"><div class="stamp">${STAMP[k]}</div><h2>${g.t}</h2><p>${g.p}</p>${g.x ? `<p>${g.x}</p>` : ''}</div>${g.b ? `<div class="foot">${btn(g.b)}</div>` : ''}`); };

  const sub = on => `<div class="subt">${each(['Breakdown', 'Trend', 'Compare'], t => `<span class="${t === on ? 'on' : ''}">${t}</span>`)}</div>`;
  const cal = () => {   // 1 Dec 2026 is a Tuesday, weeks start on Monday
    const max = Math.max(...DAILY), step = v => v === 0 ? 0 : v < 500 ? 1 : v < 1500 ? 2 : v < 5000 ? 3 : 4;
    let c = '<div></div>';
    for (let d = 1; d <= 31; d++) c += d > 23 ? `<div class="fut">${d}</div>` : `<div class="h${step(DAILY[d - 1])}"><span>${d}</span><b>${DAILY[d - 1] >= 1000 ? (DAILY[d - 1] / 1000).toFixed(1).replace('.0', '') + 'k' : Math.round(DAILY[d - 1])}</b></div>`;
    return `<div class="cal"><small>M</small><small>T</small><small>W</small><small>T</small><small>F</small><small>S</small><small>S</small>${c}</div>`;
  };

  const chat = k => P(`${cover('<h3>SpendCairn</h3>', { tabs: 'Chat', right: '<div class="tx">New chat</div>' })}<div class="scroll page cv">${each(CHAT[k], m =>
    m.u ? `<div class="u"><small>You</small>${m.u}</div>` : m.a ? `<div class="a"><small>Assistant</small>${m.a}</div>` :
    m.picks ? `<div class="picks">${each(m.picks, e => `<div><span>${e.day} Dec 2026</span><span class="g">${e.desc}</span><b>${rs(e.mine)}</b></div>`)}</div>` :
    m.total ? `<div class="slip2"><h4>${m.total.t}</h4>${ln('Period', m.total.per)}${ln('View', m.total.view)}${ln('Entries', m.total.n)}${ln('Total', m.total.main, 'money res')}</div>` :
    `<div class="slip2 ${m.card.bad ? 'bad' : ''}"><h4>${m.card.t}</h4>${m.card.sub ? `<p>${m.card.sub}</p>` : ''}${m.card.rows ? each(m.card.rows, r => ln(r[0], r[1])) + ln('Bill amount', m.card.main, 'money res') : `<div class="dft"><span></span><small>Now</small><small>New</small>${each(m.card.diff, r => `<span>${r[0]}</span><s>${r[1]}</s><b>${r[2]}</b>`)}</div>`}<div class="acts">${btn('Confirm')}${btn('Edit', 'ghost')}${btn('Cancel', 'ghost')}</div></div>`)}</div>
    <div class="ask"><div class="in">Write to the assistant</div><div class="snd">${ic('send')}</div></div>`);

  DIR.B = {
    login: () => P(`<div class="book"><div class="plate"><h1>SpendCairn</h1><p>Personal account book</p></div><div class="bt"><p>What you spent, kept apart from what you paid for others.</p><div class="btn goog">${google}Continue with Google</div></div></div>`, 'full'),
    notice: () => P(`${plain('Privacy notice', '')}<div class="scroll page nt">${each(NOTICE, n => `<div><b>${n[0]}</b><p>${n[1]}</p></div>`)}</div><div class="foot"><div class="ck">${ic('check', 18)}<span>I am 18 or older</span></div>${btn('Accept and continue')}</div>`),
    home: () => P(`${month('December 2026', 'Summary')}<div class="scroll page"><div class="pt"><span class="tx">Month ${ic('down', 16)}</span></div>${totals()}${pick(['My expenses', 'Total paid'])}<div class="tb"><div class="th"><span>Category</span><span>Amount</span></div>${each(BYCAT, x => `<div class="tr"><span>${x.name}</span><b>${rs(x.v)}</b><i style="width:${x.v / BYCAT[0].v * 100}%"></i></div>`)}<div class="tr res"><span>Total</span><b>${rs(T.mine)}</b></div></div></div>${addBar}`),
    empty: () => P(`${month('23 December 2026', 'Summary')}<div class="scroll page"><div class="pt"><span class="tx">Date ${ic('down', 16)}</span></div>${totals(1)}<div class="nil"><h2>Nothing written on this page</h2><p>You have no expenses on 23 December 2026.</p>${btn('Add expense')}</div></div>`),
    list: () => P(`${cover('<h3>SpendCairn</h3>', { tabs: 'Entries' })}<div class="flt"><span class="tx">Current month ${ic('down', 16)}</span><span class="tx">All categories ${ic('down', 16)}</span></div><div class="lh"><span>Date</span><span>Details</span><span>Paid</span><span>Mine</span></div><div class="scroll led">${each(DAYS, d => each(d.items, (e, i) => `<div class="le ${i ? '' : 'nd'}"><span class="dt">${i ? '' : `<b>${d.d}</b>${WD(d.d)}`}</span><span class="g">${e.desc}<small>${e.busy ? 'Categorizing…' : CAT[e.cat]}</small>${e.pending ? `<small class="pend">${rs(e.back)} pending back</small>` : e.st ? `<small>${rs(e.back)} received</small>` : ''}</span><span class="n ${e.paid === e.mine ? 'same' : ''}">${num(e.paid)}</span><b class="n">${num(e.mine)}</b></div>`))}</div><div class="lf"><span><small>Pending back</small>${rs(T.pending)}</span><span><small>Total paid</small>${rs(T.paid)}</span><span><small>My expenses</small><b>${rs(T.mine)}</b></span></div>${addBar}`),
    filter: () => P(`${plain('Filter entries', 'close')}<div class="scroll page two"><div class="c1"><h4>Period</h4>${each(PERIODS, p => `<div class="op ${p === 'Current financial year' ? 'on' : ''}"><i></i>${p}</div>`)}</div><div class="c2"><h4>Categories</h4>${each(Object.values(CAT), c => `<div class="op bx ${c === 'Tax payments' ? 'on' : ''}"><i>${c === 'Tax payments' ? ic('check', 14) : ''}</i>${c}</div>`)}</div></div><p class="hint">Tax payments, 1 Apr - 23 Dec 2026</p><div class="foot">${btn('Show entries')}</div>`),
    add: () => P(form(FORM.add)), edit: () => P(form(FORM.edit)), err: () => P(form(FORM.err)), off: () => P(form(FORM.off)),
    del: () => P(form(FORM.edit) + over(DIALOG.del)), conflict: () => P(form(FORM.edit) + over(DIALOG.conflict)),
    breakdown: () => P(`${cover('<h3>SpendCairn</h3>', { tabs: 'Analysis' })}${sub('Breakdown')}<div class="scroll page"><div class="pt"><span class="tx">Current month ${ic('down', 16)}</span><span class="tx">My expenses ${ic('down', 16)}</span></div><div class="tb c3"><div class="th"><span>Category</span><span>Amount</span><span>Share</span></div>${each(BYCAT, x => `<div class="tr"><span>${x.name}</span><b>${rs(x.v)}</b><em>${x.pct}%</em><i style="width:${x.v / BYCAT[0].v * 100}%"></i></div>`)}<div class="tr res"><span>1-23 Dec 2026</span><b>${rs(T.mine)}</b><em></em></div></div></div>`),
    trend: () => P(`${cover('<h3>SpendCairn</h3>', { tabs: 'Analysis' })}${sub('Trend')}<div class="scroll page"><div class="pt"><span class="tx">My expenses ${ic('down', 16)}</span></div><h4>December, in rupees per day</h4>${cal()}<h4>2026, month by month</h4><div class="yr">${each(YEAR, (v, i) => `<div title="${MON[i]}: ${rs(v)}"><span>${MON[i]}</span><i style="width:${v / Math.max(...YEAR) * 150}px" class="${i === 11 ? 'now' : ''}"></i><b>${rs(v)}</b></div>`)}</div><p class="hint">December runs to today, 23 Dec.</p></div>`),
    compare: () => P(`${cover('<h3>SpendCairn</h3>', { tabs: 'Analysis' })}${sub('Compare')}<div class="scroll page"><div class="pt"><span class="tx">My expenses ${ic('down', 16)}</span></div>${pick(['With November', 'With Dec 2025'])}<div class="say">1-23 Dec compared with 1-23 Nov: <b>${rs(T.mine - PREV.nov.total)} more</b>, or ${pctChange(T.mine, PREV.nov.total)}.</div><div class="cmp"><div class="th"><span>Category</span><span>Nov</span><span>Dec</span><span>Change</span></div>${each(CMP, x => `<div><span>${x.name}</span><span>${num(x.was)}</span><span>${num(x.now)}</span><b>${x.diff > 0 ? '+' : x.diff < 0 ? '-' : ''}${num(x.diff)}<small>${pctChange(x.now, x.was)}</small></b></div>`)}<div class="res"><span>Total</span><span>${num(PREV.nov.total)}</span><span>${num(T.mine)}</span><b>+${num(T.mine - PREV.nov.total)}</b></div></div><p class="hint">December 2024: No earlier data</p></div>`),
    profile: () => P(`${plain('Profile')}<div class="scroll page"><div class="plate sm"><h2>Asha Rao</h2><p>as***@example.com</p></div>${ln('Display name', 'Asha Rao' + ic('edit', 18))}${ln('Admin', ic('next', 18))}${ln('Privacy notice', ic('next', 18))}${ln('App version', '1.0.0')}${ln('Log out', ic('logout', 18))}<div class="tx red">Delete account</div></div>`),
    delacc: () => P(`${plain('Delete account')}<div class="scroll page"><h2>Close this book for good?</h2><p class="body">Your account and ${USERS[0].cnt} expenses are deleted and you are logged out. This cannot be undone. Backups may keep copies for a while.</p>${ln('Type DELETE to confirm', 'DELETE<i class="caret"></i>', 'wide')}</div><div class="foot">${btn('Delete account')}</div>`),
    update: () => gate('update'), notopen: () => gate('notopen'), full: () => gate('full'), noconn: () => gate('noconn'), maint: () => gate('maint'),
    admin: () => P(`${plain('Admin')}<div class="scroll page">${ln('Users, of 10', STATS.total)}${ln('Active in the last 48 hours', STATS.active)}${ln('Inactive', STATS.inactive)}${ln('Expenses recorded', STATS.exp)}${ln('Maintenance mode', tog(0))}${ln('Log out all users', ic('next', 18))}<div class="ut"><div class="th"><span>User</span><span>Last active</span><span>Entries</span></div>${each(USERS, u => `<div><span>${u.n}<small>${u.blocked ? 'Blocked' : u.admin ? 'Admin, chat on' : u.chat ? 'Chat on' : 'Chat off'}</small></span><span>${u.seen}</span><b>${u.cnt}</b></div>`)}</div></div>`),
    user: () => P(`${plain('Meera Iyer')}<div class="scroll page">${ln('Contact', 'me***@example.com')}${ln('Signed up', '9 Sep 2026')}${ln('Last active', 'Yesterday')}${ln('Expenses', '198')}${ln('Chat assistant', tog(1))}${ln('Status', 'Active')}${btn('Block this user', 'ghost')}<p class="hint">Blocking logs them out at once and stops them logging in. You can unblock them later.</p><p class="hint">Amounts, descriptions, categories, notes and chats are never shown to admins.</p></div>`),
    chatAdd: () => chat('chatAdd'), chatEdit: () => chat('chatEdit'), chatPick: () => chat('chatPick'), chatAsk: () => chat('chatAsk'),
  };
})();
