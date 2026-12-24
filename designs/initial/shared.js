/* Shared by all four directions: icons, made-up data and the money rules from docs/spec.md.
   Totals are calculated from one list of expenses, so every screen shows matching numbers. */

const ICON = {
  home: 'M3 11l9-8 9 8v9a1 1 0 0 1-1 1h-5v-6H9v6H4a1 1 0 0 1-1-1z',
  list: 'M8 6h13M8 12h13M8 18h13M3.5 6h.01M3.5 12h.01M3.5 18h.01',
  chart: 'M5 20v-8M12 20V4M19 20v-5',
  chat: 'M21 12a8 8 0 0 1-8 8H4l2-3.2A8 8 0 1 1 21 12z',
  plus: 'M12 5v14M5 12h14',
  back: 'M15 5l-7 7 7 7',
  next: 'M9 5l7 7-7 7',
  down: 'M6 9l6 6 6-6',
  up: 'M6 15l6-6 6 6',
  close: 'M6 6l12 12M18 6L6 18',
  check: 'M5 12.5l4.5 4.5L19 7.5',
  user: 'M12 12a4 4 0 1 0 0-8 4 4 0 0 0 0 8zM4 21c.6-4 4-6 8-6s7.4 2 8 6',
  shield: 'M12 3l8 3v6c0 5-3.5 8-8 9-4.500-1-8-4-8-9V6z',
  calendar: 'M4 6h16v15H4zM4 10.500h16M8 3v4M16 3v4',
  filter: 'M4 6h16M7 12h10M10 18h4',
  trash: 'M4 7h16M9 7V4h6v3M6 7l1 14h10l1-14M10 11v6M14 11v6',
  edit: 'M4 20l1-4L16 5l3 3L8 19z',
  send: 'M4 12l16-8-6 16-3-6z',
  offline: 'M3 3l18 18M8.500 15.500a5 5 0 0 1 7 0M5 12a10 10 0 0 1 4-2.400M15 9.600a10 10 0 0 1 4 2.400M2 8.500A15 15 0 0 1 6 6M11 5a15 15 0 0 1 11 3.500M12 19h.01',
  wrench: 'M14.500 6.500a4 4 0 0 0-5 5L4 17l3 3 5.500-5.500a4 4 0 0 0 5-5L15 12l-3-3z',
  lock: 'M6 11h12v10H6zM8.500 11V7.500a3.500 3.500 0 0 1 7 0V11',
  download: 'M12 4v11M7 11l5 5 5-5M5 20h14',
  clock: 'M12 21a9 9 0 1 0 0-18 9 9 0 0 0 0 18zM12 7v5l3.500 2',
  info: 'M12 21a9 9 0 1 0 0-18 9 9 0 0 0 0 18zM12 11v5M12 8h.01',
  warn: 'M12 4l9 16H3zM12 10v4.500M12 17h.01',
  people: 'M9 11a3.500 3.500 0 1 0 0-7 3.500 3.500 0 0 0 0 7zM2.500 20c.4-3.500 3-5.500 6.500-5.500s6.100 2 6.500 5.500M16 4.500a3.500 3.500 0 0 1 0 6.500M18 15c2 .8 3.200 2.600 3.500 5',
  logout: 'M14 4h5v16h-5M4 12h11M11 8l4 4-4 4',
  backspace: 'M8 5h13v14H8l-6-7zM12 9.500l5 5M17 9.500l-5 5',
  gro: 'M3 9h18l-2.500 11h-13zM8 9l4-6 4 6',
  din: 'M7 3v18M4 3v5a3 3 0 0 0 6 0V3M17 21V3c-2.200 1-3.500 4-3.500 7v3H17',
  bil: 'M6 3h12v18l-3-2-3 2-3-2-3 2zM9 8h6M9 12h6',
  fue: 'M4 21V5a2 2 0 0 1 2-2h5a2 2 0 0 1 2 2v16M3 21h11M7 7h3M13 11h2a2 2 0 0 1 2 2v3a1.700 1.700 0 0 0 3.400 0V9L17 5.500',
  sho: 'M5 8h14l1 13H4zM9 11V6a3 3 0 0 1 6 0v5',
  ent: 'M3 7h18v3.500a1.700 1.700 0 0 0 0 3.400V18H3v-4.100a1.700 1.700 0 0 0 0-3.400zM14 7v11',
  hea: 'M9 3h6v6h6v6h-6v6H9v-6H3V9h6z',
  tra: 'M4 8h16v12H4zM9 8V4h6v4M9 8v12M15 8v12',
  ren: 'M3 11l9-8 9 8v9a1 1 0 0 1-1 1H4a1 1 0 0 1-1-1zM9 21v-7h6v7',
  tax: 'M3 21h18M4 9.500h16L12 3zM6.500 10v8M12 10v8M17.500 10v8',
  oth: 'M5 12h.01M12 12h.01M19 12h.01',
};
const ic = (n, s = 22) => `<svg class="ic" width="${s}" height="${s}" viewBox="0 0 24 24" aria-hidden="true"><path d="${ICON[n]}"/></svg>`;
const google = `<svg width="20" height="20" viewBox="0 0 48 48" aria-hidden="true"><path fill="#EA4335" d="M24 9.500c3.500 0 6.700 1.200 9.200 3.600l6.900-6.900C35.900 2.400 30.500 0 24 0 14.600 0 6.500 5.400 2.600 13.200l8 6.200C12.400 13.700 17.700 9.500 24 9.500z"/><path fill="#4285F4" d="M47 24.500c0-1.600-.2-3.100-.4-4.500H24v9h12.900c-.6 3-2.200 5.500-4.800 7.200l7.700 6C44.400 38 47 31.800 47 24.500z"/><path fill="#FBBC05" d="M10.500 28.600a14.500 14.500 0 0 1 0-9.200l-8-6.200a24 24 0 0 0 0 21.600z"/><path fill="#34A853" d="M24 48c6.500 0 11.900-2.100 15.900-5.800l-7.700-6c-2.200 1.500-5 2.300-8.200 2.300-6.300 0-11.600-4.200-13.500-9.900l-8 6.200C6.500 42.600 14.600 48 24 48z"/></svg>`;

const CAT = { gro: 'Groceries', din: 'Dining', bil: 'Bills & recharges', fue: 'Fuel & transport', sho: 'Shopping', ent: 'Entertainment', hea: 'Health', tra: 'Travel', ren: 'Rent & home', tax: 'Tax payments', oth: 'Other' };
const MODES = ['UPI', 'Cash', 'Credit card', 'Debit card', 'Bank transfer', 'Wallet/gift card'];
const PERIODS = ['Today', 'Current month', 'Current year', 'Last year', 'Last 12 months', 'Current financial year', 'Last financial year', 'Custom dates'];

/* day of December 2026, description, category, mode, bill, paid, expected back, status */
const EXP = [
  [23, 'Phone cover', 'oth', 'UPI', 349, 349, 0, '', 'busy'],
  [23, 'Zepto milk, bread and eggs', 'gro', 'UPI', 286.5],
  [22, 'Fuel filled in car 1499', 'fue', 'Credit card', 2000],
  [22, 'Lunch with team', 'din', 'UPI', 640],
  [21, 'Dinner with college friends', 'din', 'Credit card', 3000, 3000, 2000, 'Pending'],
  [20, 'Vegetables and fruit', 'gro', 'Cash', 420],
  [20, 'Pizza night with cousins', 'din', 'UPI', 900, 900, 450, 'Received'],
  [19, 'Winter jacket', 'sho', 'Credit card', 2000, 1800],
  [18, 'Broadband bill', 'bil', 'UPI', 1179],
  [17, 'Swiggy order, biryani', 'din', 'UPI', 468],
  [16, 'Medicines', 'hea', 'UPI', 735],
  [15, 'Advance tax, third instalment', 'tax', 'Bank transfer', 12500],
  [14, 'Swiggy order, thali', 'din', 'UPI', 612],
  [13, 'Atta, rice and dal', 'gro', 'Debit card', 2340],
  [12, 'Train tickets to Pune', 'tra', 'UPI', 1860, 1860, 930, 'Pending'],
  [11, 'Electricity bill', 'bil', 'UPI', 1842],
  [10, 'Swiggy order, dosa', 'din', 'UPI', 245],
  [9, 'Bookshop gift card', 'sho', 'UPI', 1000, 900],
  [8, 'Books', 'sho', 'Wallet/gift card', 600, 0],
  [7, 'Dentist', 'hea', 'Debit card', 1500],
  [6, 'Ghee, tea and sugar', 'gro', 'UPI', 518],
  [5, 'Mobile recharge', 'bil', 'UPI', 349],
  [5, 'House cleaning', 'ren', 'Cash', 2500],
  [3, 'Metro card and autos', 'fue', 'UPI', 860],
  [1, 'Rent for December', 'ren', 'Bank transfer', 18000],
].map(([day, desc, cat, mode, bill, paid = bill, back = 0, st = '', busy]) => ({
  day, desc, cat, mode, bill, paid, back, st, busy,
  mine: st === 'Not coming back' ? paid : paid - back,   // MON-5
  pending: st === 'Pending' ? back : 0,                  // MON-6
}));

const add = (list, k) => list.reduce((s, e) => s + e[k], 0);
const T = { mine: add(EXP, 'mine'), paid: add(EXP, 'paid'), pending: add(EXP, 'pending') };
const BYCAT = Object.keys(CAT).map(c => ({ c, name: CAT[c], v: add(EXP.filter(e => e.cat === c), 'mine') })).filter(x => x.v > 0).sort((a, b) => b.v - a.v);
BYCAT.forEach(x => x.pct = (x.v / T.mine * 100).toFixed(1));
const DAYS = [...new Set(EXP.map(e => e.day))].map(d => ({ d, items: EXP.filter(e => e.day === d), sum: add(EXP.filter(e => e.day === d), 'mine') }));
const WD = d => ['Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun', 'Mon'][(d - 1) % 7];   // 1 Dec 2026 is a Tuesday
const DAILY = Array.from({ length: 23 }, (_, i) => add(EXP.filter(e => e.day === i + 1), 'mine'));

const MON = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];
const YEAR = [41200, 38950, 52300, 39800, 44100, 56700, 40350, 43800, 55200, 61400, 44870, T.mine];
const PREV = {
  nov: { label: '1-23 Nov 2026', short: '1-23 Nov', v: { ren: 20500, sho: 4650, gro: 3890, bil: 3120, din: 2740, fue: 2210, ent: 600, hea: 480 } },
  y25: { label: '1-23 Dec 2025', short: '1-23 Dec 2025', v: { ren: 19000, tax: 9000, din: 3350, gro: 3100, bil: 2890, fue: 2640, tra: 2400, sho: 1200, ent: 800 } },
};
Object.values(PREV).forEach(p => p.total = Object.values(p.v).reduce((a, b) => a + b, 0));
const CMP = Object.keys(CAT).map(c => ({ c, name: CAT[c], now: (BYCAT.find(x => x.c === c) || { v: 0 }).v, was: PREV.nov.v[c] || 0 }))
  .filter(x => x.now || x.was).map(x => ({ ...x, diff: x.now - x.was })).sort((a, b) => b.now - a.now);
const pctChange = (now, was) => was && now !== was ? `${now >= was ? '+' : '-'}${Math.abs((now - was) / was * 100).toFixed(1)}%` : '';   // ANA-5: none when earlier is 0

/* MON-9: Indian grouping, paise hidden when zero */
const num = n => Math.abs(n).toLocaleString('en-IN', Number.isInteger(+n.toFixed(2)) ? {} : { minimumFractionDigits: 2, maximumFractionDigits: 2 });
const rs = n => (n < 0 ? '-' : '') + '₹' + num(n);
const rsBig = n => { const [a, b] = num(n).split('.'); return `<span class="cur">₹</span>${a}${b ? `<span class="ps">.${b}</span>` : ''}`; };
const signed = n => n ? (n > 0 ? '+' : '-') + '₹' + num(n) : 'No change';

/* What the expense form contains in each state */
const FORM = {
  add: { title: 'Add expense', bill: '180', desc: 'Auto to the station', date: 'Today, 23 Dec 2026', mode: 'UPI' },
  edit: { title: 'Edit expense', edit: 1, open: 1, bill: '3,000', paid: '3,000', back: '2,000', mine: '1,000', st: 'Pending', desc: 'Dinner with college friends', date: '21 Dec 2026', mode: 'Credit card', cat: 'Dining', c: 'din', notes: 'Three of us. I paid by card.' },
  err: { title: 'Add expense', open: 1, bill: '500', paid: '600', back: '0', st: '', desc: 'Cricket bat', date: 'Today, 23 Dec 2026', mode: 'UPI', cat: '', notes: '', err: 'Amount paid cannot be more than the bill amount, ₹500.' },
  off: { title: 'Add expense', bill: '180', desc: 'Auto to the station', date: 'Today, 23 Dec 2026', mode: 'UPI', off: 1 },
};
const OFFLINE = ['Not saved. There is no connection.', 'What you typed stays here while the app is open.'];
const DIALOG = {
  del: { t: 'Delete this expense?', p: 'Dinner with college friends, ₹3,000, 21 Dec 2026. This is permanent.', yes: 'Delete', no: 'Keep it', bad: 1 },
  conflict: { t: 'This expense was changed elsewhere', p: 'Your changes were not saved. Load the latest version, then edit it again.', yes: 'Show latest version', no: '' },
};

const NOTICE = [
  ['A private hobby project', 'SpendCairn is run by one person for family and friends. It may be shut down at any time.'],
  ['What is stored', 'Your name, your email address and the expenses you enter.'],
  ['What leaves our server', 'Descriptions and chat messages go to an AI provider outside India. Phone, card and ID numbers are hidden first. Names and partial numbers such as "car 1499" are not.'],
  ['After you delete', 'Backups and the AI provider may keep copies for a while.'],
  ['Please leave out', 'Passwords, PINs and other sensitive details.'],
];
const GATE = {
  update: { ic: 'download', t: 'Install the new version', p: 'This version no longer works. Ask the person who shared SpendCairn for the latest APK, and install it over this one. Your expenses are safe.', x: 'Installed 1.0.0, needed 1.2.0', b: '' },
  notopen: { ic: 'lock', t: 'SpendCairn is not open yet', p: 'Only approved Google accounts can log in for now.', b: 'Use another account' },
  full: { ic: 'people', t: 'SpendCairn is full', p: 'All 10 accounts are taken. Someone has to leave before you can join.', b: 'Use another account' },
  noconn: { ic: 'offline', t: 'No connection', p: 'SpendCairn needs the internet to load your expenses.', b: 'Retry' },
  maint: { ic: 'wrench', t: 'Down for maintenance', p: 'Your expenses are safe. Try again in a little while.', b: 'Try again' },
};

const USERS = [
  { n: 'Asha Rao', m: 'as***@example.com', join: '4 Sep 2026', seen: 'Just now', cnt: 312, chat: 1, admin: 1 },
  { n: 'Vikram Shetty', m: 'vi***@example.com', join: '9 Sep 2026', seen: '2 hours ago', cnt: 246, chat: 1 },
  { n: 'Meera Iyer', m: 'me***@example.com', join: '9 Sep 2026', seen: 'Yesterday', cnt: 198 },
  { n: 'Farhan Qureshi', m: 'fa***@example.com', join: '15 Sep 2026', seen: 'Yesterday', cnt: 87 },
  { n: 'Leela Das', m: 'le***@example.com', join: '2 Oct 2026', seen: '9 days ago', cnt: 41 },
  { n: 'Unknown Visitor', m: 'un***@example.com', join: '6 Oct 2026', seen: '12 days ago', cnt: 0, blocked: 1 },
];
const STATS = { total: 6, active: 4, inactive: 2, exp: USERS.reduce((s, u) => s + u.cnt, 0) };

/* Conversations use the acceptance examples in spec section 4.8 */
const SWIGGY = EXP.filter(e => e.desc.startsWith('Swiggy'));
const CHAT = {
  chatAdd: [
    { u: 'Please add an expense for 22nd December for fuel filled in car 1499 of ₹2,000.' },
    { a: 'Here is the draft. Press Confirm to save it.' },
    { card: { t: 'New expense', main: '₹2,000', rows: [['Date', '22 December 2026'], ['Description', 'Fuel filled in car 1499'], ['Category', 'Fuel & transport'], ['Payment mode', 'UPI']] } },
    { u: 'Yes, save it.' },
    { a: 'Nothing is saved yet. Press Confirm on the card above.' },
  ],
  chatEdit: [
    { u: 'The team lunch yesterday was actually 680.' },
    { a: 'I found it. Check the change below.' },
    { card: { t: 'Change expense', sub: 'Lunch with team, 22 December 2026', diff: [['Bill amount', '₹640', '₹680'], ['Amount paid', '₹640', '₹680']] } },
  ],
  chatPick: [
    { u: 'Delete the Swiggy order' },
    { a: 'Three expenses match. Which one do you mean?' },
    { picks: SWIGGY },
    { u: 'The thali' },
    { card: { t: 'Delete expense', bad: 1, main: '₹612', rows: [['Date', '14 December 2026'], ['Description', 'Swiggy order, thali'], ['Category', 'Dining'], ['Payment mode', 'UPI']] } },
  ],
  chatAsk: [
    { u: 'How much tax have I paid in the current financial year?' },
    { total: { t: 'Tax payments', main: '₹37,500', per: '1 Apr - 23 Dec 2026', view: 'My expenses', n: 3 } },
    { a: 'That is your total for the current financial year, from 3 expenses.' },
    { u: 'What will I spend next month?' },
    { a: 'I can only answer from expenses you have recorded, so I cannot predict next month.' },
  ],
};

/* Small building blocks */
const statusBar = `<div class="sb"><span>9:41</span><span class="sbi"><svg width="46" height="12" viewBox="0 0 46 12"><path d="M0 11L11 0v11zM15 4.500a9 9 0 0 1 12 0l-6 6.500zM32 1.500h10v9H32zM43 4.500h1.500v3H43z" fill="currentColor"/></svg></span></div>`;
const gesture = `<div class="gs"><i></i></div>`;
const phone = (dir, body, cls = '') => `<div class="ph ${dir} ${cls}">${statusBar}${body}${gesture}</div>`;
const each = (list, f) => list.map(f).join('');
const topRound = (x, y, w, h, r) => { r = Math.min(r, w / 2, h); return h <= 0 ? '' : `M${x} ${y + h}V${y + r}Q${x} ${y} ${x + r} ${y}H${x + w - r}Q${x + w} ${y} ${x + w} ${y + r}V${y + h}Z`; };

/* One-series bar chart: one gridline, one direct label on the highest bar, a tooltip on every bar */
function bars(vals, { w = 320, h = 150, r = 3, gap = 2, names, ticks, last = true }) {
  const max = Math.max(...vals), top = 22, bot = 20, H = h - top - bot, step = w / vals.length, bw = Math.min(step - gap, 24), mi = vals.indexOf(max);
  const mx = Math.min(Math.max(mi * step + step / 2, 34), w - 34);
  return `<svg class="bars" width="${w}" height="${h}" viewBox="0 0 ${w} ${h}">
  <line class="grid" x1="0" x2="${w}" y1="${top + H / 2}" y2="${top + H / 2}"/>
  ${vals.map((v, i) => { const bh = v / max * H; return `<g><title>${names[i]}: ${rs(v)}</title><rect x="${i * step}" y="0" width="${step}" height="${h}" fill="transparent"/><path class="bar${last && i === vals.length - 1 ? ' now' : ''}" d="${topRound(i * step + (step - bw) / 2, top + H - bh, bw, bh, r)}"/></g>`; }).join('')}
  <line class="base" x1="0" x2="${w}" y1="${top + H + .5}" y2="${top + H + .5}"/>
  <text class="pk" x="${mx}" y="${top - 7}" text-anchor="middle">${rs(max)}</text>
  ${ticks.map(([i, t]) => `<text class="tk" x="${i * step + step / 2}" y="${h - 4}" text-anchor="middle">${t}</text>`).join('')}</svg>`;
}
const dayNames = DAILY.map((_, i) => `${i + 1} Dec`);
const dayTicks = [[0, '1'], [7, '8'], [14, '15'], [22, '23']];
const monTicks = MON.map((m, i) => [i, m[0]]);

const DIR = {};
