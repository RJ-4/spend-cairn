/* Builds the comparison page: one layout per screen, shown in each colour theme. */
const THEMES = {
  river: ['River', 'Slate, moss and mist, with lichen yellow on the add button.', 'Cairn'],
  khata: ['Khata', 'Ink blue on account-book paper, with red cloth and red ruling.', 'Khata'],
  lagoon: ['Lagoon', 'Deep teal and sea green, with coral.', 'Material'],
  jamun: ['Jamun', 'Plum and lilac, with marigold.', 'Tiles'],
};
/* id, name, what was combined */
const SCREENS = [
  ['Start', [
    ['login', 'Login', 'Cairn. One line about age and privacy replaces the separate privacy notice screen.'],
  ]],
  ['Everyday', [
    ['home', 'Home', 'Cairn. Scroll inside a phone to see the rest.'],
    ['empty', 'Home, empty period', 'Cairn.'],
    ['list', 'Expense list', 'Day totals from Cairn, type and ruled rows from Khata, icons from Material. One amount column; "of ₹3,000" appears only when it differs.'],
    ['filter', 'Period and category filter', 'Khata.'],
  ]],
  ['Expense form', [
    ['add', 'Add expense', 'Large amount first from Cairn and Tiles, date shortcuts from Cairn, wording of "more details" from Tiles, the rest from Khata.'],
    ['plain', 'Edit expense, not shared', 'Most expenses look like this: only the bill amount at the top.'],
    ['edit', 'Edit expense, with a shared cost', 'The strip from Tiles appears only when an expense is shared or discounted.'],
    ['less', 'Edit expense, paid less than the bill', 'Same strip for a discount or cashback. Nothing is expected back, so there is no repayment choice.'],
    ['err', 'Invalid amount', 'Tiles. The message sits under the amount it is about.'],
    ['off', 'No connection while saving', 'Same form, with a full-width message above Retry.'],
    ['del', 'Delete confirmation', 'Khata.'],
    ['conflict', 'Changed elsewhere', 'Khata.'],
  ]],
  ['Analysis', [
    ['breakdown', 'Breakdown', 'Header and data from Material, filters from Tiles, bottom bar from Cairn.'],
    ['trend', 'Trend', 'Khata, with the month and year totals beside their headings.'],
    ['compare', 'Comparison', 'Table from Khata, filters and large difference from Tiles.'],
  ]],
  ['Chat', [
    ['chatAdd', 'Add by chat', 'Material.'],
    ['chatEdit', 'Change by chat', 'Material, with old and new amounts from Tiles.'],
    ['chatPick', 'Several matches, then delete', 'Material. Scroll inside a phone to see the whole card.'],
    ['chatAsk', 'Ask a question', 'Material.'],
  ]],
  ['Profile', [
    ['profile', 'Profile', 'Stones, icons and separate Log out and Delete account from Cairn, full-width rows from Khata and Tiles.'],
    ['delacc', 'Delete account', 'Tiles, with the stones from Cairn.'],
  ]],
  ['Admin', [
    ['admin', 'Admin overview', 'Top part from Cairn and Material, users table from Khata with initials added.'],
    ['user', 'One user', 'Cairn, with the same full-width rows as Profile.'],
  ]],
  ['Messages', [
    ['update', 'Update required', 'Cairn.'],
    ['noconn', 'No connection', 'Cairn.'],
    ['notopen', 'Not open yet', 'Cairn.'],
    ['full', 'All places taken', 'Cairn. Ten stones for ten accounts.'],
    ['maint', 'Maintenance', 'Cairn.'],
  ]],
];
const $ = q => document.querySelector(q);
const ALL = Object.keys(THEMES);
let show = ALL, place = location.hash.slice(1);

function render() {
  const one = show.length === 1;
  const fig = (id, name, t) => `<figure><div role="img" aria-label="${name}, ${THEMES[t][0]} theme">${phone(t, id)}</div><figcaption><b>${one ? name : THEMES[t][0]}</b></figcaption></figure>`;
  const swatch = t => `<div class="sw t-${t}">${['--bg', '--act', '--acc', '--s1', '--s2', '--s3', '--s4', '--s5'].map(v => `<i style="background:var(${v})"></i>`).join('')}</div>`;
  $('#main').innerHTML = `
    <p class="lead">One design, four colour themes. Layout, type and components are identical, so any difference you see is colour. All screens use the same made-up expenses.</p>
    <div class="intro">${show.map(t => `<div><h2>${THEMES[t][0]}</h2>${swatch(t)}<p>${THEMES[t][1]} Grown from the ${THEMES[t][2]} colours.</p></div>`).join('')}</div>
    ${SCREENS.map(([g, list]) => one
      ? `<section><h2>${g}</h2><p></p><div class="row wide">${list.map(s => `<div id="${s[0]}">${fig(s[0], s[1], show[0])}</div>`).join('')}</div></section>`
      : list.map(([id, name, txt]) => `<section id="${id}"><h2>${name}</h2><p>${txt}</p><div class="row">${show.map(t => fig(id, name, t)).join('')}</div></section>`).join('')).join('')}`;
  fit();
}
function fit() {   // shrink the phones so the chosen themes fit side by side
  const w = $('#main').clientWidth, n = show.length === 1 ? Math.max(1, Math.min(4, Math.floor(w / 330))) : show.length;
  const col = Math.max(270, (w - 40 - 18 * (n - 1)) / n);
  document.documentElement.style.setProperty('--n', show.length);
  document.documentElement.style.setProperty('--z', Math.min(1, col / 378).toFixed(3));
}
const press = (sel, on) => document.querySelectorAll(sel).forEach(x => x.setAttribute('aria-pressed', x === on));
$('#toc').innerHTML = SCREENS.map(([g, l]) => `<b>${g}</b>${l.map(s => `<a href="#${s[0]}">${s[1]}</a>`).join('')}`).join('');
$('#themes').innerHTML = `<button data-t="" aria-pressed="true">All four</button>` + ALL.map(t => `<button data-t="${t}" aria-pressed="false">${THEMES[t][0]}</button>`).join('');
$('#themes').onclick = e => {
  const b = e.target.closest('button'); if (!b) return;
  const ids = SCREENS.flatMap(g => g[1].map(x => x[0])), box = id => document.getElementById(id).getBoundingClientRect();   // stay on the screen being looked at
  if (!place || box(place).top < 0 || box(place).top > innerHeight / 2) place = ids.find(id => box(id).bottom > 200);
  const here = scrollY > 300 && place;
  show = b.dataset.t ? [b.dataset.t] : ALL; press('#themes button', b); render();
  if (here) document.getElementById(here).scrollIntoView();
};
document.querySelectorAll('[data-set]').forEach(b => b.onclick = () => { document.documentElement.dataset.mode = b.dataset.set; press('[data-set]', b); });
addEventListener('resize', fit);
addEventListener('hashchange', () => place = location.hash.slice(1));
render();
if (place) document.getElementById(place)?.scrollIntoView();
