/* Builds the comparison page. Screens follow docs/technical-design.md section 9 and docs/spec.md section 4. */
const ABOUT = {
  A: ['Cairn', 'Your spending is a pile of stones, with the biggest category at the bottom. It takes the app\'s name literally.', 'Calm and memorable, and the only one that looks like SpendCairn and nothing else.', 'Custom drawing for the stones. Stone widths are softened, so they show order and rough size, not exact proportion.'],
  B: ['Khata', 'A red cloth-bound account book: ruled pages, columns, and a double line under every total.', 'Shows the most on one screen, and makes "paid" and "mine" easiest to understand.', 'Dense. Four columns get tight at large text sizes, so rows would need a second layout.'],
  C: ['Tiles', 'Painted colour blocks sized by spending, and a big keypad for entering amounts.', 'Fastest to add an expense and the easiest to read at a glance.', 'Loud. The tile layout and keypad are custom work, and 11 colours need care in dark mode.'],
  D: ['Material', 'Google\'s own Android style, using parts that Jetpack Compose already includes.', 'Least work. TalkBack, large text and dark mode mostly come for free.', 'Looks like many other Android apps.'],
};
const SCREENS = [
  ['Start', [
    ['login', 'Login', 'R1', 'AUTH-1. Google is the only way in.'],
    ['notice', 'Privacy notice', 'R1', 'AUTH-5, PRIV-1. Shown before first use. The AI lines appear from R3.'],
  ]],
  ['Everyday', [
    ['home', 'Home', 'R1', 'HOME-1 to HOME-5. Scroll inside a phone to see the rest.', {
      A: 'Tap a stone to open its expenses. Reads largest-first from the ground up, so HOME-4 would need a small wording change.', B: 'Each ruling line is inked in proportion to the amount. Sections are tabs at the top.', C: 'Tile area is exactly proportional. The smallest categories sit below, because a true-size tile would be too small to tap.', D: 'Period choice is always visible. Icons and bars for each category.' }],
    ['empty', 'Home, empty period', 'R1', 'HOME-6.'],
    ['list', 'Expense list', 'R1', 'LIST-1 to LIST-4. The first row shows "Categorizing…" (CAT-2, from R3).', {
      A: 'Days are markers along a trail, each with its own total.', B: 'Paid and Mine side by side. Totals stay fixed at the bottom.', C: 'Amount first, on its category colour.', D: 'Standard list. The second line explains shared amounts.' }],
    ['filter', 'Period and category filter', 'R1', 'LIST-1, LIST-2. Example: Tax payments in the current financial year.', {
      A: 'Bottom sheet with chips.', B: 'Full page, two columns, everything visible at once.', C: 'Full page with category colours.', D: 'Bottom sheet with a list, then chips.' }],
  ]],
  ['Expense form', [
    ['add', 'Add expense', 'R1', 'EXP-1 to EXP-4, EXP-11. Only the required fields and payment mode show. A, B and D use the phone\'s own keyboard, not drawn here.', {
      A: 'Amount first, then one tap each for date and payment mode.', B: 'Fill it in like a payment slip.', C: 'The keypad is part of the screen, and Save is under your thumb.', D: 'Standard text fields and menus.' }],
    ['edit', 'Edit expense, with a shared cost', 'R1', 'EXP-3, EXP-6, MON-2 to MON-5. The ₹3,000 dinner from the acceptance tests.', {
      A: 'One stone splits into yours and what is coming back.', B: 'Shows the subtraction as a sum.', C: 'Three amounts side by side. Tap one to change it.', D: 'Your share appears in a highlighted line.' }],
    ['err', 'Invalid amount', 'R1', 'EXP-5. The message sits next to the field and nothing is saved.'],
    ['off', 'No connection while saving', 'R1', 'APP-3. What was typed is kept.'],
    ['del', 'Delete confirmation', 'R1', 'EXP-8.'],
    ['conflict', 'Changed elsewhere', 'R1', 'EXP-7. The save is refused and the latest version is offered.'],
  ]],
  ['Analysis', [
    ['breakdown', 'Breakdown', 'R2', 'ANA-1.', { A: 'Bars drawn to exact scale, unlike the stones on Home.', B: 'A table with amount and share.', C: 'Edge-to-edge bars in category colours.', D: 'Bars show each share of the whole.' }],
    ['trend', 'Trend', 'R2', 'ANA-2. Daily within a month, monthly within a year. Hover over a bar for its amount.', { A: 'Two bar charts. The running period is highlighted.', B: 'A calendar shaded by amount, so weekends and bill days stand out.', C: 'Large bar charts.', D: 'Two bar charts with totals.' }],
    ['compare', 'Comparison', 'R2', 'ANA-3 to ANA-5. Tax payments have no percentage because November had none.', { A: 'Paired bars per category.', B: 'November, December and the change in columns.', C: 'Bars go left for less and right for more.', D: 'Paired bars per category.' }],
  ]],
  ['Chat', [
    ['chatAdd', 'Add by chat', 'R4', 'CHAT-4, CHAT-5. Typing "yes" does not save.'],
    ['chatEdit', 'Change by chat', 'R4', 'CHAT-4. The card shows old and new values.'],
    ['chatPick', 'Several matches, then delete', 'R4', 'CHAT-9. Scroll inside a phone to see the whole card.'],
    ['chatAsk', 'Ask a question', 'R4', 'CHAT-11, CHAT-13. The total comes from the app, not the AI.'],
  ]],
  ['Profile', [
    ['profile', 'Profile', 'R1', 'PROF-1, PROF-2. The Admin row appears only for admins.'],
    ['delacc', 'Delete account', 'R1', 'PROF-3.'],
  ]],
  ['Admin', [
    ['admin', 'Admin overview', 'R2', 'ADM-1, ADM-2, ADM-6, ADM-7.'],
    ['user', 'One user', 'R2', 'ADM-2 to ADM-5. The chat switch arrives in R4.'],
  ]],
  ['Messages', [
    ['update', 'Update required', 'R1', 'APP-2. Nothing else works until the new version is installed.'],
    ['noconn', 'No connection', 'R1', 'APP-3.'],
    ['notopen', 'Not open yet', 'R1', 'AUTH-3.'],
    ['full', 'All places taken', 'R2', 'AUTH-4.'],
    ['maint', 'Maintenance', 'R2', 'ADM-6.'],
  ]],
];
const $ = q => document.querySelector(q);
const ALL = ['A', 'B', 'C', 'D'];
let show = ALL, place = location.hash.slice(1);

function render() {
  const one = show.length === 1;
  const fig = (id, name, d, notes) => `<figure><div role="img" aria-label="${name}, direction ${d}, ${ABOUT[d][0]}">${DIR[d][id]()}</div><figcaption><b>${d}. ${one ? name : ABOUT[d][0]}</b>${notes && notes[d] ? '<br>' + notes[d] : ''}</figcaption></figure>`;
  $('#main').innerHTML = `
    <p class="lead">Four directions, each covering every screen in the spec. They show the same made-up expenses, so the numbers match everywhere. You can mix them: for example, Home from A with the form from C.</p>
    <div class="intro">${show.map(d => { const a = ABOUT[d]; return `<div><h2>${d}. ${a[0]}</h2><p>${a[1]}</p><p><b>Strength:</b> ${a[2]}</p><p><b>Cost:</b> ${a[3]}</p></div>`; }).join('')}</div>
    ${SCREENS.map(([g, list]) => one
      ? `<section id="g-${g.replace(/ /g, '-')}"><h2>${g}</h2><p></p><div class="row wide">${list.map(s => `<div id="${s[0]}">${fig(s[0], s[1], show[0], s[4])}</div>`).join('')}</div></section>`
      : list.map(([id, name, rel, txt, notes]) => `<section id="${id}"><h2>${name}</h2><p>${rel}. ${txt}</p><div class="row">${show.map(d => fig(id, name, d, notes)).join('')}</div></section>`).join('')).join('')}`;
  fit();
}
function fit() {   // shrink the phones so the chosen directions fit side by side
  const n = show.length === 1 ? Math.max(1, Math.min(4, Math.floor(($('#main').clientWidth) / 330))) : show.length;
  const col = Math.max(270, ($('#main').clientWidth - 40 - 18 * (n - 1)) / n);
  document.documentElement.style.setProperty('--n', show.length);
  document.documentElement.style.setProperty('--z', Math.min(1, col / 378).toFixed(3));
}
$('#toc').innerHTML = SCREENS.map(([g, l]) => `<b>${g}</b>${l.map(s => `<a href="#${s[0]}">${s[1]}</a>`).join('')}`).join('');
$('#dirs').innerHTML = `<button data-d="ABCD" aria-pressed="true">All four</button>` + ALL.map(d => `<button data-d="${d}" aria-pressed="false">${d}. ${ABOUT[d][0]}</button>`).join('');
$('#dirs').onclick = e => {
  const b = e.target.closest('button'); if (!b) return;
  const ids = SCREENS.flatMap(g => g[1].map(x => x[0]));   // stay on the screen being looked at
  const top = id => document.getElementById(id).getBoundingClientRect().top;
  if (!place || top(place) < 0 || top(place) > innerHeight / 2) place = ids.find(id => document.getElementById(id).getBoundingClientRect().bottom > 200);
  const here = scrollY > 300 && place;
  show = [...b.dataset.d]; document.querySelectorAll('#dirs button').forEach(x => x.setAttribute('aria-pressed', x === b)); render();
  if (here) document.getElementById(here).scrollIntoView();
};
document.querySelectorAll('[data-set]').forEach(b => b.onclick = () => {
  document.documentElement.dataset.mode = b.dataset.set;
  document.querySelectorAll('[data-set]').forEach(x => x.setAttribute('aria-pressed', x === b));
});
addEventListener('resize', fit);
render();
addEventListener('hashchange', () => place = location.hash.slice(1));
if (location.hash) document.getElementById(location.hash.slice(1))?.scrollIntoView();
