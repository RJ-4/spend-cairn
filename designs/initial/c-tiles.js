/* Direction C: Tiles. Painted colour blocks sized by spending, and a keypad for fast entry. */
(() => {
  const P = (body, cls) => phone('C', body, cls);
  const btn = (t, c = '') => `<div class="btn ${c}">${t}</div>`;
  const ib = n => `<div class="ib">${ic(n)}</div>`;
  const top = (t, r = '', l = 'back') => `<div class="top">${l ? ib(l) : ''}<h3>${t}</h3>${r}</div>`;
  const sw = (o = ['My expenses', 'Total paid'], on = 0) => `<div class="sw">${each(o, (t, i) => `<span class="${i === on ? 'on' : ''}">${t}</span>`)}</div>`;
  const dock = on => `<div class="dock"><span class="${on === 'e' ? 'on' : ''}">${ic(on === 'e' ? 'home' : 'list')}${on === 'e' ? 'Home' : 'Expenses'}</span><span class="ad">${ic('plus', 26)}Add</span><span class="${on === 'a' ? 'on' : ''}">${ic(on === 'a' ? 'home' : 'chart')}${on === 'a' ? 'Home' : 'Analysis'}</span></div>`;
  const tog = on => `<div class="tg ${on ? 'on' : ''}"><i></i></div>`;

  /* Squarified treemap: tile area is proportional to the amount */
  function squarify(items, x, y, w, h) {
    const total = items.reduce((s, i) => s + i.v, 0), out = []; let rest = items.map(i => ({ ...i, a: i.v / total * w * h }));
    while (rest.length) {
      const side = Math.min(w, h); let row = [], best = Infinity;
      while (rest.length) {
        const t = [...row, rest[0]], s = t.reduce((q, i) => q + i.a, 0), worst = Math.max(...t.map(i => Math.max(side * side * i.a / (s * s), s * s / (side * side * i.a))));
        if (worst > best) break; best = worst; row = t; rest = rest.slice(1);
      }
      const s = row.reduce((q, i) => q + i.a, 0), d = s / side; let o = 0;
      row.forEach(i => { const l = i.a / d; out.push(w >= h ? { ...i, x, y: y + o, w: d, h: l } : { ...i, x: x + o, y, w: l, h: d }); o += l; });
      if (w >= h) { x += d; w -= d; } else { y += d; h -= d; }
    }
    return out;
  }
  const tiles = H => {
    const big = BYCAT.slice(0, 6), small = BYCAT.slice(6);
    return `<div class="map" style="height:${H}px">${each(squarify(big, 0, 0, 360, H), t => `<div class="tl c-${t.c} ${t.w < 100 || t.h < 80 ? 'xs' : ''}" style="left:${t.x}px;top:${t.y}px;width:${t.w - 2}px;height:${t.h - 2}px"><span>${t.name}</span><b>${rs(t.v)}</b></div>`)}</div><div class="smh">Smaller amounts, not to scale</div><div class="sml">${each(small, t => `<div class="c-${t.c}"><span>${t.name}</span><b>${rs(t.v)}</b></div>`)}</div>`;
  };
  const keys = lab => `<div class="keys">${each(['1', '2', '3', '⌫', '4', '5', '6', '7', '8', '9', '.', '0', '00'], k => k === '⌫' ? `<span class="bk">${ic('backspace', 26)}</span>` : `<span>${k}</span>`)}<span class="sv">${lab}</span></div>`;
  const chips = (l, on) => `<div class="chips">${each(l, m => `<span class="${m === on ? 'on' : ''}">${m}</span>`)}</div>`;

  const form = f => f.open ? `${top(f.title, f.edit ? ib('trash') : '', f.edit ? 'back' : 'close')}
    <div class="scroll">
      <div class="tri3"><div><small>Bill</small><b>₹${f.bill}</b></div><div class="${f.err ? 'bad' : ''}"><small>Paid</small><b>₹${f.paid}</b></div><div class="${f.err ? '' : 'on'}"><small>Expected back</small><b>₹${f.back}</b></div></div>
      ${f.err ? `<p class="er">${ic('warn', 18)}${f.err}</p>` : `<div class="split"><div class="y1" style="flex:1"><small>My expense</small><b>₹${f.mine}</b></div><div class="y2" style="flex:2"><small>To come back</small><b>₹${f.back}</b></div></div><div class="pad"><label>Repayment</label>${sw(['Pending', 'Received', 'Not coming back'])}</div>`}
      <div class="pad"><label>Description</label><div class="in">${f.desc}</div><div class="duo"><div><label>Date</label><div class="in">${f.date.replace('Today, ', '')}</div></div><div><label>Category</label><div class="in ${f.c ? 'c-' + f.c : ''}">${f.cat || 'Not chosen'}</div></div></div><label>Paid with</label>${chips(MODES, f.mode)}<label>Notes</label><div class="in">${f.notes || '&nbsp;'}</div></div>
    </div><div class="foot">${btn(f.edit ? 'Save changes' : 'Save')}</div>`
    : `${top(f.title, `<div class="dtc">${ic('calendar', 18)}Today</div>`, 'close')}
    <div class="giant"><small>Bill amount</small><div><span class="cur">₹</span>${f.bill}<i class="caret"></i></div></div>
    <div class="pad gr"><div class="in">${f.desc}</div>${chips(MODES, f.mode)}<div class="mr">${ic('plus', 18)}Paid less, shared it, category or notes</div></div>
    ${f.off ? `<div class="toast">${ic('offline')}<div><b>${OFFLINE[0]}</b>${OFFLINE[1]}</div></div>` : ''}
    ${keys(f.off ? 'Retry' : 'Save')}`;
  const over = d => `<div class="scrim"><div class="block ${d.bad ? 'c-din' : 'c-ren'}"><h2>${d.t}</h2><p>${d.p}</p>${btn(d.yes, 'inv')}${d.no ? btn(d.no, 'out') : ''}</div></div>`;
  const GC = { update: 'c-ren', notopen: 'c-tax', full: 'c-sho', noconn: 'c-oth', maint: 'c-bil' };
  const gate = k => { const g = GATE[k]; return P(`<div class="gate"><h1>${g.t}</h1><p>${g.p}</p>${g.x ? `<p>${g.x}</p>` : ''}${g.b ? btn(g.b, 'inv') : ''}</div>`, 'fill ' + GC[k]); };
  const atop = on => `${top('Analysis', ib('user'), '')}<div class="tabs">${each(['Breakdown', 'Trend', 'Compare'], t => `<span class="${t === on ? 'on' : ''}">${t}</span>`)}</div>`;
  const mxd = Math.max(...CMP.map(x => Math.abs(x.diff)));

  const chat = k => P(`${top('Chat', '<div class="tx">New chat</div>', 'back')}<div class="scroll cv">${each(CHAT[k], m =>
    m.u ? `<div class="u">${m.u}</div>` : m.a ? `<div class="a">${m.a}</div>` :
    m.picks ? `<div class="picks">${each(m.picks, e => `<div><b class="c-din">${rs(e.mine)}</b><span>${e.desc}<small>${e.day} December 2026</small></span></div>`)}</div>` :
    m.total ? `<div class="cd c-tax"><small>${m.total.t}</small><div class="big">${m.total.main}</div><p>${m.total.per}<br>View: ${m.total.view}</p></div>` :
    `<div class="cd ${m.card.bad ? 'c-din' : m.card.rows ? 'c-fue' : 'c-ren'}"><small>${m.card.t}</small>${m.card.main ? `<div class="big">${m.card.main}</div>` : ''}${m.card.sub ? `<p>${m.card.sub}</p>` : ''}${m.card.rows ? `<p>${m.card.rows[1][1]}<br>${m.card.rows[0][1]}<br>${m.card.rows[2][1]}, ${m.card.rows[3][1]}</p>` : each(m.card.diff, r => `<div class="df"><span>${r[0]}</span><s>${r[1]}</s>${ic('next', 18)}<b>${r[2]}</b></div>`)}<div class="acts">${btn('Confirm', 'inv')}${btn('Edit', 'out')}${btn('Cancel', 'out')}</div></div>`)}</div>
    <div class="ask"><div class="in">Type a message</div><div class="snd">${ic('send')}</div></div>`);

  DIR.C = {
    login: () => P(`<div class="wall">${each([['ren', 0, 0, 220, 190], ['bil', 222, 0, 138, 120], ['din', 222, 122, 138, 170], ['tax', 0, 192, 130, 210], ['hea', 132, 192, 88, 100], ['gro', 132, 294, 228, 108]], t => `<i class="c-${t[0]}" style="left:${t[1]}px;top:${t[2]}px;width:${t[3]}px;height:${t[4]}px"></i>`)}</div><div class="pad lg"><h1>Spend<br>Cairn</h1><p>Your spending, sized up. What you paid for others stays out of it.</p><div class="btn goog">${google}Continue with Google</div></div>`),
    notice: () => P(`${top('Before you start', '', '')}<div class="scroll nt">${each(NOTICE, (n, i) => `<div><i class="c-${['ren', 'gro', 'din', 'bil', 'tax'][i]}"></i><div><b>${n[0]}</b><p>${n[1]}</p></div></div>`)}</div><div class="ck">${ic('check', 18)}<span>I am 18 or older</span></div><div class="foot">${btn('Accept and continue')}</div>`),
    home: () => P(`<div class="ht"><div class="pm">December 2026 ${ic('down', 18)}</div>${ib('back')}<div class="ib dim">${ic('next')}</div>${ib('chat')}${ib('user')}</div><div class="hd"><div class="huge">${rsBig(T.mine)}</div><div class="sub"><span>Total paid <b>${rs(T.paid)}</b></span><span>Pending back <b>${rs(T.pending)}</b></span></div>${sw()}</div><div class="scroll">${tiles(352)}</div>${dock()}`),
    empty: () => P(`<div class="ht"><div class="pm">23 December 2026 ${ic('down', 18)}</div>${ib('back')}<div class="ib dim">${ic('next')}</div>${ib('chat')}${ib('user')}</div><div class="hd"><div class="huge">${rsBig(0)}</div><div class="sub"><span>Total paid <b>₹0</b></span><span>Pending back <b>₹0</b></span></div></div><div class="nil"><h2>No expenses on this day</h2><p>Categories appear here as coloured tiles once you add something.</p>${btn('Add expense')}</div>${dock()}`),
    list: () => P(`${top('Expenses', ib('chat') + ib('user'), '')}<div class="flr"><span>Current month ${ic('down', 16)}</span><span>All categories ${ic('down', 16)}</span></div><div class="t3"><span>My expenses<b>${rs(T.mine)}</b></span><span>Total paid<b>${rs(T.paid)}</b></span><span>Pending back<b>${rs(T.pending)}</b></span></div><div class="scroll">${each(DAYS, d => `<div class="dh">${d.d === 23 ? 'Today' : d.d === 22 ? 'Yesterday' : `${WD(d.d)} ${d.d} December`}</div>${each(d.items, e => `<div class="ex"><b class="c-${e.cat}">${rs(e.mine)}</b><span>${e.desc}<small>${e.busy ? 'Categorizing…' : CAT[e.cat]}${e.paid !== e.mine ? `, paid ${rs(e.paid)}` : ''}</small>${e.pending ? `<small class="pend">${ic('clock', 13)}${rs(e.back)} pending back</small>` : ''}</span></div>`)}`)}</div>${dock('e')}`),
    filter: () => P(`${top('Filter', '<div class="tx">Clear</div>', 'close')}<div class="scroll"><div class="pad"><label>Period</label><div class="pl">${each(PERIODS, p => `<span class="${p === 'Current financial year' ? 'on' : ''}">${p}${p === 'Current financial year' ? '<small>1 Apr - 23 Dec 2026</small>' : ''}</span>`)}</div><label>Categories</label></div><div class="ct">${each(Object.keys(CAT), c => `<div class="${c === 'tax' ? 'on c-tax' : ''}"><i class="c-${c}">${c === 'tax' ? ic('check', 16) : ''}</i>${CAT[c]}</div>`)}</div></div><div class="foot">${btn('Show expenses')}</div>`),
    add: () => P(form(FORM.add)), edit: () => P(form(FORM.edit)), err: () => P(form(FORM.err)), off: () => P(form(FORM.off)),
    del: () => P(form(FORM.edit) + over(DIALOG.del)), conflict: () => P(form(FORM.edit) + over(DIALOG.conflict)),
    breakdown: () => P(`${atop('Breakdown')}<div class="flr"><span>Current month ${ic('down', 16)}</span><span>My expenses ${ic('down', 16)}</span></div><div class="scroll">${each(BYCAT, x => `<div class="bb"><i class="c-${x.c}" style="width:${x.v / BYCAT[0].v * 100}%"></i><div><span>${x.name}</span><span><b>${x.pct}%</b>${rs(x.v)}</span></div></div>`)}<div class="bt"><span>1-23 Dec 2026</span><b>${rs(T.mine)}</b></div></div>${dock('a')}`),
    trend: () => P(`${atop('Trend')}<div class="scroll pad">${sw()}<h2>December</h2>${bars(DAILY, { w: 328, h: 190, r: 0, names: dayNames, ticks: dayTicks })}<h2>2026</h2>${bars(YEAR, { w: 328, h: 190, r: 0, gap: 2, names: MON, ticks: monTicks })}<p class="hint">The marked bar is still running: today, and this month.</p></div>${dock('a')}`),
    compare: () => P(`${atop('Compare')}<div class="scroll"><div class="pad">${sw(['With November', 'With Dec 2025'])}${sw()}<div class="huge">${signed(T.mine - PREV.nov.total)}</div><p class="body">1-23 Dec compared with 1-23 Nov. ${rs(T.mine)} against ${rs(PREV.nov.total)}, ${pctChange(T.mine, PREV.nov.total)}.</p></div><div class="dv"><div class="dvh"><span>Spent less</span><span>Spent more</span></div>${each(CMP, x => `<div class="dr"><div><span>${x.name}</span><span><b>${signed(x.diff)}</b> ${pctChange(x.now, x.was)}</span></div><p><i class="${x.diff < 0 ? 'neg' : 'pos'}" style="width:${Math.abs(x.diff) / mxd * 50}%"></i></p></div>`)}</div><p class="hint pad">December 2024: No earlier data</p></div>${dock('a')}`),
    profile: () => P(`${top('Profile')}<div class="scroll"><div class="who c-ren"><h2>Asha Rao</h2><p>as***@example.com</p></div><div class="ls"><div>Display name<span>Asha Rao ${ic('edit', 18)}</span></div><div>Admin<span>${ic('next', 18)}</span></div><div>Privacy notice<span>${ic('next', 18)}</span></div><div>App version<span>1.0.0</span></div><div>Log out<span>${ic('logout', 18)}</span></div><div class="red">Delete account<span>${ic('trash', 18)}</span></div></div></div>`),
    delacc: () => P(`${ib('back')}<div class="gate"><h1>Delete everything?</h1><p>Your account and ${USERS[0].cnt} expenses are deleted and you are logged out. This cannot be undone. Backups may keep copies for a while.</p><label>Type DELETE to confirm</label><div class="in">DELETE</div>${btn('Delete account', 'inv')}</div>`, 'fill c-din'),
    update: () => gate('update'), notopen: () => gate('notopen'), full: () => gate('full'), noconn: () => gate('noconn'), maint: () => gate('maint'),
    admin: () => P(`${top('Admin')}<div class="scroll"><div class="q4"><div class="c-ren"><b>${STATS.total}</b>users, of 10</div><div class="c-gro"><b>${STATS.active}</b>active in 48 hours</div><div class="c-oth"><b>${STATS.inactive}</b>inactive</div><div class="c-bil"><b>${STATS.exp}</b>expenses recorded</div></div><div class="ls"><div>Maintenance mode<span>${tog(0)}</span></div><div>Log out all users<span>${ic('next', 18)}</span></div></div><div class="dh">Users</div><div class="ls">${each(USERS, u => `<div><p>${u.n}<small>${u.seen}, ${u.cnt} expenses</small></p><span>${u.blocked ? ic('lock', 16) + 'Blocked' : u.chat ? ic('chat', 16) + 'Chat' : ''}</span></div>`)}</div></div>`),
    user: () => P(`${top('User')}<div class="scroll"><div class="who c-tax"><h2>Meera Iyer</h2><p>me***@example.com</p></div><div class="ls"><div>Signed up<span>9 Sep 2026</span></div><div>Last active<span>Yesterday</span></div><div>Expenses<span>198</span></div><div>Chat assistant<span>${tog(1)}</span></div></div><div class="pad">${btn('Block this user', 'red')}<p class="hint">Blocking logs them out at once and stops them logging in. You can unblock them later.</p><p class="hint">Amounts, descriptions, categories, notes and chats are never shown to admins.</p></div></div>`),
    chatAdd: () => chat('chatAdd'), chatEdit: () => chat('chatEdit'), chatPick: () => chat('chatPick'), chatAsk: () => chat('chatAsk'),
  };
})();
