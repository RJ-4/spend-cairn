# Final design

The chosen look of the SpendCairn Android app: the **Taxi** theme, Mumbai's black and yellow on plain white and grey. Use this folder as the reference when building the app's screens.

If a mockup and the [specification](../../docs/spec.md) disagree about what the app does, the specification wins. All names and expenses are made up.

## What is here

| File | Use it for |
|---|---|
| `screens/*.png` | How each screen looks, light on the left and dark on the right. Scrolling screens are shown at full length. |
| `theme.css` | Every colour, with its purpose, for light and dark |
| `app.css` | Sizes, spacing, type and shapes |
| `screens.js` | How each screen is put together, and the stone shapes |
| `data.js` | Icons, wording and sample data |
| `index.html` | All screens in a browser |

The pictures are made from the mockup. After changing the mockup, take them again.

## Rules for the app

- **Size:** each phone is 360 x 800 dp. One CSS pixel is 1 dp, or 1 sp for text. The status bar and the gesture bar are only drawn for realism.
- **Type:** Laila for headings and large amounts, Hind for everything else. The ₹ sign is always Hind, also next to Laila digits. The font files here are WOFF2, which Android cannot use, so the app needs the TTF versions from Google Fonts.
- **Selection and main buttons:** black with yellow in light mode, yellow with black in dark mode. The add button follows the same rule.
- **Deleting and blocking:** yellow with black text, never red. In dark mode this matches normal buttons, so the wording must make the action clear.
- **Red:** only for error text, the outline of the wrong field, and the "Delete account" link on Profile.
- **Shapes:** controls have 8 dp corners. Only stones, avatars, category icons and the add button are pebble-shaped.
- **Amounts:** Indian grouping, paise hidden when zero. In the largest amounts, paise are smaller.
- **Stones:** on Home there is one stone per category, largest at the bottom. Width follows the square root of the amount, so small categories stay visible. `TONE` in `screens.js` gives each category its stone colour. Insurance and Education are not in it: the app gives Insurance the second tone (`s2`), with a shield icon, and Education the third (`s3`), with a graduation cap.
- **Bottom bar:** until Chat exists, it has only Home, Expenses, + and Analysis, and the app opens on Home. The words of the bar grow with the font size only up to 18 dp, or "Expenses" would break. The avatar opens Profile, which has "Log out". The Admin row of `profile` waits for R2.
- **Home:** a tap on the period opens a sheet with the current and previous week, month and year, "All time" and a custom date range. The arrows step further back. "All time" and a custom range have none, and "All time" is titled by its name. A row of the pile is at least 48 dp high, so that it can be tapped. With many categories, the largest stone at the bottom is below the fold until the user scrolls. An empty period says "No expenses in this period"; the picture `empty.png` shows a single day.
- **Search:** a field above the period and categories, with a search icon, the hint "Search expenses" and, with text, a cross that clears it. The focused field has a 2 dp outline in the colour of the main buttons. Nothing found names the period and offers "Search all time" and "Clear search". While the keyboard is open, the list ends above it and the bottom bar is left out.
- **Sort:** a 48 dp square button beside the search field opens a menu of "Newest first" (the default), "Oldest first", "Highest amount first" and "Lowest amount first". The menu is on the `sf` colour with a 1 dp `line` border and 8 dp corners, its rows are at least 48 dp high, and the current order has a tick on the right. The button is filled (`act` and `on`) when the order is not "Newest first", and TalkBack says the current order. The orders by amount have no day headings, and each row's second line starts with its date, such as "1 Dec, Other household, Net banking", with the year when it is not the current one. The menu, the filled button and the orders by amount have no picture.
- **Expense list:** the total on each day's header is the server's. An empty result without a search shows a short message, with "Clear filters" unless the list already shows the current month and all categories.
- **Filters:** the periods are Current month, Previous month, Current year, Previous year, All time and Custom dates. Custom dates use the Material date range picker. The app works out no dates of a period, so the screen shows dates only for a custom range.
- **Loading** is a spinner.
- **Edit expense:** deleting, a failed delete with "Retry", an expense deleted elsewhere, loading and a load that failed have no picture. The amounts under the bill go under each other when they do not fit side by side, and a long category name goes below its label.
- **Add expense:** the category is chosen in a bottom sheet of the 13 categories with their icons. The mockup does not draw Education. Prepaid card, which the mockup does not draw, is a third row of the payment modes.
- **Analysis:** only the tabs that are built are shown, so at first Breakdown alone. The period is chosen in a bottom sheet with the periods of the expense list, and the view in a bottom sheet with "My expenses" and "Total paid"; neither has a picture. "All time" is titled by its name instead of its days. An empty period says "No expenses in this period", and a view whose total is ₹0 says that no category has an amount. Both, loading and a load that failed have no picture. With large text the period and view go under each other and scroll with the rest.
- **Comparison:** the month, which the picture does not draw, has a button of its own across the bar, above "With November" and the view. It opens the panel of months of the trend, and a new month starts with the month before it. "With November" opens a sheet with the month before and the same month of each earlier year that the server offers, such as "With December 2025". The columns of the same month in two years have their years. With no earlier data, the screen shows the month's days, its total and "No earlier data" in place of the change and the table. When the columns leave too little room for the category names, such as with large text or crores, each category's amounts and change go under its name, each with its title. The sheet and the screen without earlier data have no picture.
- **Payment modes:** the app says "Net banking", as the specification does. The mockup and its pictures still say "Bank transfer".

## Screens

| Picture | Screen | Note |
|---|---|---|
| `login` | Login | One line covers age and the privacy notice, instead of a separate screen |
| `home` | Home | |
| `empty` | Home, empty period | |
| `list` | Expense list | "of ₹3,000" appears only when it differs from the user's own expense |
| `filter` | Period and category filter | |
| `add` | Add expense | Amount paid, sharing, category and notes are collapsed |
| `plain` | Edit expense, not shared | Most expenses look like this |
| `edit` | Edit expense, with a shared cost | The strip under the amount appears when an expense is shared, when the amount paid differs from the bill, when it has notes, or when the user opens it |
| `less` | Edit expense, paid less than the bill | Nothing is expected back, so there is no repayment choice |
| `err` | Invalid amount | The message sits under the amount it is about |
| `off` | No connection while saving | What was typed stays, and Save becomes Retry |
| `del` | Delete confirmation | |
| `conflict` | Changed elsewhere | |
| `breakdown` | Analysis, breakdown | |
| `trend` | Analysis, trend | The current month's bar is striped because it is not over |
| `compare` | Analysis, comparison | |
| `chatAdd` | Add by chat | Only the Confirm button saves, never a message |
| `chatEdit` | Change by chat | Shows old and new amounts |
| `chatPick` | Several matches, then delete | |
| `chatAsk` | Ask a question | |
| `profile` | Profile | |
| `delacc` | Delete account | Looks the same in light and dark |
| `admin` | Admin overview | |
| `user` | One user, for admins | |
| `update` | Update required | |
| `noconn` | No connection | |
| `notopen` | Not open yet | |
| `full` | All places taken | Ten stones for ten accounts |
| `maint` | Maintenance | |

**Added while building Profile:** the display name is changed on a screen laid out like the expense form, and the privacy notice is the one of the login, with "Back".

The delete screen also shows the masked email address, and after a failed try a message, usually with "Retry". Neither has a picture.

**Added while building the trend:** the month is chosen in a bottom sheet with a year between two arrows and its twelve months; months to come are grey and cannot be tapped. When an amount does not fit a day of the calendar, such as with large text, the days up to today are a list with their shade and exact amount. A month's bar goes under its name and amount when little room is left beside them. The calendar shortens amounts to `k`, `L` and `Cr`, and TalkBack reads the exact ones. Neither the sheet nor the list has a picture.
