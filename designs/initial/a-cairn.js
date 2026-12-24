/* Direction A: Cairn. Spending is a pile of stones, the biggest at the bottom. */
(() => {
  const P = (body, cls) => phone('A', body, cls);
  const stonePath = (w, h, s) => {
    const a = ((s * 37) % 17) / 100, b = ((s * 53) % 19) / 100;
    return `M0 ${h * .56}C0 ${h * .14} ${w * .1} 0 ${w * (.3 + a)} ${h * .01}S${w * .93} ${h * (.02 + b / 2)} ${w} ${h * .46}S${w * .9} ${h} ${w * (.6 + b)} ${h * .99}S0 ${h * .98} 0 ${h * .56}Z`;
  };
  const stone = (x, y, w, h, s, tone) => `<path class="st s${tone}" transform="translate(${x} ${y})" d="${stonePath(w, h, s)}"/>`;
  const TONE = { ren: 1, tax: 2, gro: 3, din: 4, bil: 1, fue: 5, sho: 2, hea: 3, tra: 4, oth: 5, ent: 1 };

  /* Stone widths use a square root so small categories stay visible */
  function pile(list) {
    const W = 196, rows = [...list].reverse(), max = list[0].v;
    let y = 0, svg = '', labels = '';
    rows.forEach((x, i) => {
      const h = i >= rows.length - 2 ? 54 : 40, w = Math.max(30, Math.sqrt(x.v / max) * W), off = ((i * 29) % 11) - 5;
      svg += stone((W - w) / 2 + (w > 180 ? 0 : off), y, w, h + 1.5, i + 2, TONE[x.c]);
      labels += `<div class="lb" style="height:${h}px"><span>${x.name}</span><b>${rs(x.v)}</b></div>`;
      y += h;
    });
    return `<div class="pile"><svg width="${W}" height="${y + 8}" viewBox="0 0 ${W} ${y + 8}">${svg}</svg><div class="lbs">${labels}</div></div><div class="ground"></div>`;
  }
  const mini = (sizes, w = 150, h = 26) => {   // small decorative pile, top stone first
    let y = 0; const s = sizes.map((k, i) => { const r = stone((w - w * k) / 2 + (i % 2 ? 5 : -4) * (k < .9), y, w * k, h + 1.5, i + 3, (i % 5) + 1); y += h; return r; }).join('');
    return `<svg width="${w}" height="${y + 4}" viewBox="0 0 ${w} ${y + 4}">${s}</svg>`;
  };

  const nav = on => `<div class="nav">${each([['home', 'Home'], ['list', 'Expenses'], 0, ['chart', 'Analysis'], ['chat', 'Chat']], x => x ? `<div class="ni ${x[1] === on ? 'on' : ''}">${ic(x[0])}<span>${x[1]}</span></div>` : `<div class="plus">${ic('plus', 28)}</div>`)}</div>`;
  const sw = (o = ['My expenses', 'Total paid'], on = 0) => `<div class="sw">${each(o, (t, i) => `<span class="${i === on ? 'on' : ''}">${t}</span>`)}</div>`;
  const top = (t, right = '', left = 'back') => `<div class="top">${left ? `<div class="ib">${ic(left)}</div>` : ''}<h3>${t}</h3>${right}</div>`;
  const btn = (t, c = '') => `<div class="btn ${c}">${t}</div>`;
  const fld = (l, v, c = '', e = '') => `<div class="fld ${c}"><label>${l}</label><div class="in">${v || '&nbsp;'}</div>${e ? `<p class="er">${ic('warn', 16)}${e}</p>` : ''}</div>`;
  const tog = on => `<div class="tg ${on ? 'on' : ''}"><i></i></div>`;

  const period = `<div class="per"><div class="ib">${ic('back')}</div><div class="pm">December 2026 ${ic('down', 18)}</div><div class="ib dim">${ic('next')}</div><div class="av">A</div></div>`;

  const row = e => `<div class="ex"><div><b>${e.desc}</b><small>${e.busy ? 'Categorizing…' : CAT[e.cat]}, ${e.mode}</small>${e.pending ? `<em class="pend">${ic('clock', 14)}${rs(e.back)} pending</em>` : ''}</div><div class="am"><b>${rs(e.mine)}</b>${e.paid !== e.mine ? `<small>paid ${rs(e.paid)}</small>` : ''}</div></div>`;

  const form = f => {
    const b = +(f.back || '0').replace(',', ''), p = +(f.paid || '0').replace(',', '');
    return `${top(f.title, f.edit ? `<div class="ib">${ic('trash')}</div>` : '', f.edit ? 'back' : 'close')}
    <div class="scroll pad">
      <div class="amt"><label>Bill amount</label><div><span class="cur">₹</span>${f.bill}${f.edit ? '' : '<i class="caret"></i>'}</div></div>
      ${fld('What was it for?', f.desc)}
      <div class="lbl">Date</div><div class="chips">${f.edit ? `<span>Today</span><span>Yesterday</span><span class="on">${f.date}</span>` : `<span class="on">Today</span><span>Yesterday</span><span>${ic('calendar', 16)}Other date</span>`}</div>
      <div class="lbl">Paid with</div><div class="chips">${each(MODES, m => `<span class="${m === f.mode ? 'on' : ''}">${m}</span>`)}</div>
      ${f.open ? `<div class="more open"><span>Shared, discounted or more details</span>${ic('up')}</div>
        <div class="two">${fld('Amount paid', '₹' + f.paid, f.err ? 'bad' : '')}${fld('Expected back', '₹' + f.back)}</div>
        ${f.err ? `<p class="er">${ic('warn', 16)}${f.err}</p>` : ''}
        ${b ? `<div class="split"><svg width="312" height="62" viewBox="0 0 312 62">${stone(0, 4, 104, 54, 4, 2)}${stone(108, 4, 204, 54, 7, 5)}</svg><div class="l1">Yours<b>₹${f.mine}</b></div><div class="l2">Coming back<b>₹${f.back}</b></div></div>
        <div class="lbl">Has it come back?</div>${sw(['Pending', 'Received', 'Not coming back'], 0)}` : ''}
        ${fld('Category', f.cat || 'Choose, or leave it for later')}${fld('Notes', f.notes)}` : `<div class="more"><span>Shared, discounted or more details</span>${ic('down')}</div>`}
    </div>
    ${f.off ? `<div class="toast">${ic('offline')}<div><b>${OFFLINE[0]}</b>${OFFLINE[1]}</div></div>` : ''}
    <div class="foot">${btn(f.off ? 'Retry' : f.edit ? 'Save changes' : 'Save expense')}</div>`;
  };
  const over = (d) => `<div class="scrim"><div class="sheet"><i class="grab"></i><h2>${d.t}</h2><p>${d.p}</p>${btn(d.yes, d.bad ? 'red' : '')}${d.no ? btn(d.no, 'ghost') : ''}</div></div>`;

  const gateArt = { update: [.3, .5, .72, 1], notopen: [1], full: [.2, .28, .36, .44, .52, .6, .7, .8, .9, 1], noconn: [.34, .6, 1], maint: [.5, 1] };
  const gate = k => { const g = GATE[k]; return P(`<div class="gate"><div class="art ${k}">${mini(gateArt[k], 180, k === 'full' ? 21 : 34)}<div class="ground"></div></div><h2>${g.t}</h2><p>${g.p}</p>${g.x ? `<p class="mono">${g.x}</p>` : ''}</div><div class="foot">${g.b ? btn(g.b) : ''}</div>`); };

  const anaTop = on => `${top('Analysis', '', '')}<div class="tabs">${each(['Breakdown', 'Trend', 'Compare'], t => `<span class="${t === on ? 'on' : ''}">${t}</span>`)}</div>`;

  const chat = k => P(`${top('Chat', `<div class="tx">New chat</div>`, '')}<div class="scroll pad cv">${each(CHAT[k], m =>
    m.u ? `<div class="u">${m.u}</div>` : m.a ? `<div class="a">${m.a}</div>` :
    m.picks ? `<div class="picks">${each(m.picks, e => `<div><span>${e.desc}<small>${e.day} December 2026</small></span><b>${rs(e.mine)}</b></div>`)}</div>` :
    m.total ? `<div class="card tot"><small>${m.total.t}</small><div class="big">${m.total.main}</div><p>${m.total.per}<br>View: ${m.total.view}</p><div class="tx">See these ${m.total.n} expenses</div></div>` :
    `<div class="card ${m.card.bad ? 'bad' : ''}"><h4>${m.card.bad ? ic('trash', 18) : ''}${m.card.t}</h4>${m.card.main ? `<div class="big">${m.card.main}</div>` : `<p>${m.card.sub}</p>`}${m.card.rows ? `<dl>${each(m.card.rows, r => `<dt>${r[0]}</dt><dd>${r[1]}</dd>`)}</dl>` : `<div class="df">${each(m.card.diff, r => `<div><small>${r[0]}</small><s>${r[1]}</s>${ic('next', 16)}<b>${r[2]}</b></div>`)}</div>`}<div class="acts">${btn('Confirm', m.card.bad ? 'red' : '')}${btn('Edit', 'ghost')}${btn('Cancel', 'ghost')}</div></div>`)}</div>
    <div class="ask"><div class="in">Ask, or describe an expense</div><div class="snd">${ic('send')}</div></div>${nav('Chat')}`);

  DIR.A = {
    login: () => P(`<div class="hero">${mini([.16, .26, .36, .5, .66, .82, 1], 230, 42)}<div class="ground"></div></div><div class="pad lg"><h1>SpendCairn</h1><p>Know what you really spent, apart from what you paid for others.</p><div class="btn goog">${google}Continue with Google</div></div>`),
    notice: () => P(`${top('Before you start', '', '')}<div class="scroll pad nt">${each(NOTICE, (n, i) => `<div><svg width="30" height="22" viewBox="0 0 30 22">${stone(0, 2, 30, 18, i + 2, (i % 5) + 1)}</svg><div><b>${n[0]}</b><p>${n[1]}</p></div></div>`)}</div><div class="foot"><div class="ck">${ic('check', 18)}<span>I am 18 or older</span></div>${btn('Accept and continue')}</div>`),
    home: () => P(`${period}<div class="scroll"><div class="hd"><small>My expenses</small><div class="huge">${rsBig(T.mine)}</div><div class="sub"><span>Total paid <b>${rs(T.paid)}</b></span><span>Pending back <b>${rs(T.pending)}</b></span></div></div><div class="pad">${sw()}</div>${pile(BYCAT)}</div>${nav('Home')}`),
    empty: () => P(`${period.replace('December 2026', '23 December 2026').replace(' dim', ' dim')}<div class="scroll"><div class="hd"><small>My expenses</small><div class="huge">${rsBig(0)}</div><div class="sub"><span>Total paid <b>₹0</b></span><span>Pending back <b>₹0</b></span></div></div><div class="nil"><svg width="120" height="34" viewBox="0 0 120 34">${stone(10, 4, 100, 28, 4, 3)}</svg><div class="ground"></div><h2>No expenses on this day</h2><p>Add one and it becomes the first stone.</p>${btn('Add expense')}</div></div>${nav('Home')}`),
    list: () => P(`${top('Expenses', `<div class="av">A</div>`, '')}<div class="chips pad fl"><span class="on">Current month ${ic('down', 16)}</span><span>All categories ${ic('down', 16)}</span></div><div class="tri"><div><small>My expenses</small><b>${rs(T.mine)}</b></div><div><small>Total paid</small><b>${rs(T.paid)}</b></div><div><small>Pending back</small><b>${rs(T.pending)}</b></div></div><div class="scroll trail">${each(DAYS, d => `<div class="dy"><svg class="mk" width="22" height="14" viewBox="0 0 22 14">${stone(0, 0, 22, 14, d.d, (d.d % 5) + 1)}</svg><div class="dh"><b>${d.d === 23 ? 'Today' : d.d === 22 ? 'Yesterday' : `${WD(d.d)} ${d.d} Dec`}</b><span>${rs(d.sum)}</span></div>${each(d.items, row)}</div>`)}</div>${nav('Expenses')}`),
    filter: () => P(`${top('Expenses', '', '')}<div class="scroll"></div><div class="scrim"><div class="sheet tall"><i class="grab"></i><h2>Choose what to show</h2><div class="lbl">Period</div><div class="chips">${each(PERIODS, p => `<span class="${p === 'Current financial year' ? 'on' : ''}">${p}</span>`)}</div><p class="hint">1 Apr - 23 Dec 2026</p><div class="lbl">Categories</div><div class="chips">${each(Object.values(CAT), c => `<span class="${c === 'Tax payments' ? 'on' : ''}">${c === 'Tax payments' ? ic('check', 15) : ''}${c}</span>`)}</div>${btn('Show expenses')}${btn('Clear', 'ghost')}</div></div>`),
    add: () => P(form(FORM.add)), edit: () => P(form(FORM.edit)), err: () => P(form(FORM.err)), off: () => P(form(FORM.off)),
    del: () => P(form(FORM.edit) + over(DIALOG.del)), conflict: () => P(form(FORM.edit) + over(DIALOG.conflict)),
    breakdown: () => P(`${anaTop('Breakdown')}<div class="scroll pad"><div class="chips"><span class="on">Current month ${ic('down', 16)}</span></div>${sw()}<div class="tline"><small>1-23 Dec 2026</small><b>${rs(T.mine)}</b></div>${each(BYCAT, (x, i) => `<div class="br"><div><span>${x.name}</span><span><b>${rs(x.v)}</b><em>${x.pct}%</em></span></div><i style="width:${x.v / BYCAT[0].v * 100}%"></i></div>`)}</div>${nav('Analysis')}`),
    trend: () => P(`${anaTop('Trend')}<div class="scroll pad">${sw()}<div class="pan"><h4>December, day by day</h4>${bars(DAILY, { w: 288, h: 170, r: 6, names: dayNames, ticks: dayTicks })}</div><div class="pan"><h4>2026, month by month</h4>${bars(YEAR, { w: 288, h: 170, r: 8, gap: 6, names: MON, ticks: monTicks })}<p class="hint">December is still running.</p></div></div>${nav('Analysis')}`),
    compare: () => P(`${anaTop('Compare')}<div class="scroll pad"><div class="chips"><span class="on">With November</span><span>With Dec 2025</span></div>${sw()}<div class="pan"><p>1-23 Dec compared with 1-23 Nov</p><div class="huge sm">${signed(T.mine - PREV.nov.total)}</div><p>${pctChange(T.mine, PREV.nov.total)}, from ${rs(PREV.nov.total)} to ${rs(T.mine)}</p></div><div class="key"><span><i class="k1"></i>1-23 Dec</span><span><i class="k2"></i>1-23 Nov</span></div>${each(CMP, x => `<div class="cp"><div><span>${x.name}</span><b>${signed(x.diff)} <em>${pctChange(x.now, x.was)}</em></b></div><i class="k1" style="width:${x.now / 20500 * 100}%"></i><i class="k2" style="width:${x.was / 20500 * 100}%"></i></div>`)}<p class="hint">December 2024: No earlier data</p></div>${nav('Analysis')}`),
    profile: () => P(`${top('Profile')}<div class="scroll pad"><div class="who">${mini([.4, .7, 1], 70, 17)}<div><b>Asha Rao</b><small>as***@example.com</small></div></div>${fld('Display name', 'Asha Rao')}<div class="ls"><div>${ic('people')}Admin${ic('next', 18)}</div><div>${ic('shield')}Privacy notice${ic('next', 18)}</div><div>${ic('info')}App version<span>1.0.0</span></div></div>${btn('Log out', 'ghost')}<div class="tx red">Delete account</div></div>`),
    delacc: () => P(`${top('Delete account')}<div class="scroll pad"><div class="art fall">${mini([.5, 1], 150, 30)}<div class="ground"></div></div><h2>This removes all your expenses</h2><p class="body">Your account and ${USERS[0].cnt} expenses are deleted and you are logged out. This cannot be undone. Backups may keep copies for a while.</p>${fld('Type DELETE to confirm', 'DELETE')}</div><div class="foot">${btn('Delete account', 'red')}</div>`),
    update: () => gate('update'), notopen: () => gate('notopen'), full: () => gate('full'), noconn: () => gate('noconn'), maint: () => gate('maint'),
    admin: () => P(`${top('Admin')}<div class="scroll pad"><div class="q4"><div><b>${STATS.total}</b><small>users, of 10</small></div><div><b>${STATS.active}</b><small>active in 48 hours</small></div><div><b>${STATS.inactive}</b><small>inactive</small></div><div><b>${STATS.exp}</b><small>expenses recorded</small></div></div><div class="ls"><div>${ic('wrench')}<span class="g">Maintenance mode<small>Only admins can use the app</small></span>${tog(0)}</div><div>${ic('logout')}<span class="g">Log out all users<small>Everyone except you, here</small></span>${ic('next', 18)}</div></div><div class="lbl">Users</div><div class="ls us">${each(USERS, u => `<div><span class="av">${u.n[0]}</span><span class="g">${u.n}<small>${u.seen}, ${u.cnt} expenses</small></span>${u.blocked ? `<em class="tag">${ic('lock', 13)}Blocked</em>` : u.chat ? `<em class="tag">${ic('chat', 13)}Chat</em>` : ''}</div>`)}</div></div>`),
    user: () => P(`${top('User')}<div class="scroll pad"><div class="who">${mini([.4, .7, 1], 70, 17)}<div><b>Meera Iyer</b><small>me***@example.com</small></div></div><div class="ls kv"><div>Signed up<span>9 Sep 2026</span></div><div>Last active<span>Yesterday</span></div><div>Expenses<span>198</span></div></div><div class="ls"><div>${ic('chat')}<span class="g">Chat assistant<small>Applies from the next message</small></span>${tog(1)}</div></div>${btn('Block this user', 'red')}<p class="hint">Blocking logs them out at once and stops them logging in. You can unblock them later.</p><p class="hint">Amounts, descriptions, categories, notes and chats are never shown to admins.</p></div>`),
    chatAdd: () => chat('chatAdd'), chatEdit: () => chat('chatEdit'), chatPick: () => chat('chatPick'), chatAsk: () => chat('chatAsk'),
  };
})();
