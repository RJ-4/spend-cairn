# SpendCairn: MVP Intent

*Last updated: 23 December 2026. The name SpendCairn was chosen on this date. A trademark check is still needed before any public release (see section 10).*

> **Changed on 23 December 2026, after this document was written.** The MVP is now an **Android app only**, with no website. It is a private, non-commercial project shared as an APK with up to 10 adult family members and friends. The details are in [spec.md](spec.md) and [technical-design.md](technical-design.md), which win wherever they differ from this document. This mainly affects sections 1, 5.1, 5.10, 7, 8, 9 and 11.

Items marked **[A]** are assumptions that were not explicitly discussed. Section 10 lists the one most worth checking.

## 1. Overview

SpendCairn is a personal expense tracker for users in India. A user logs in, records expenses, and sees what they really spent, separately from money they paid for others and expect back.

The MVP is a mobile-friendly web app for about 5-10 family members and friends. An Android app follows in a later phase and uses the same backend.

### What success looks like

Measured three months after launch:

| Goal | Target |
|---|---|
| Numbers can be trusted | Monthly "Total paid" matches the user's bank and card statements for the expenses they logged. No known calculation bugs. |
| Adding is quick | A typical expense takes under 15 seconds to add on a phone. |
| AI is accurate | At least 85% of AI-chosen categories are not corrected by the user. Chat never saves a change without confirmation. |

## 2. Users

| User | What they can do |
|---|---|
| **Customer** | Manage and analyse their own expenses. Use the chat assistant if an admin has enabled it for them. |
| **Admin** | Use the admin panel (section 5.9). Cannot see anyone else's expenses. |

## 3. How money is counted

Every expense has up to three amounts:

| Field | Meaning | Rules |
|---|---|---|
| **Bill amount** | Full value of the purchase | Required, more than ₹0 |
| **Amount paid** | What actually left the user's pocket | Defaults to the bill amount. Can be ₹0. Cannot exceed the bill amount **[A]** |
| **Expected back** | The part paid for someone else | Optional, defaults to ₹0. Cannot exceed the amount paid **[A]** |

If "Expected back" is more than ₹0, the expense also has a repayment status: **Pending** (default), **Received** or **Not coming back**.

**Calculations**

- **My expense** = amount paid − expected back. If the status is "Not coming back", my expense = amount paid.
- **Total paid** = sum of amount paid.
- **Pending back** = sum of expected back where the status is Pending.
- Marking a repayment as Received does not change "My expense", because that money was never counted in it.
- An expense counts on its expense date. Later status changes do not move it to another period.

**Worked examples (these are acceptance tests)**

| Scenario | Bill | Paid | Expected back | My expense |
|---|---|---|---|---|
| Normal purchase | ₹500 | ₹500 | ₹0 | ₹500 |
| Shared dinner, others owe ₹2,000 | ₹3,000 | ₹3,000 | ₹2,000 | ₹1,000 |
| Same dinner, marked "Not coming back" | ₹3,000 | ₹3,000 | ₹2,000 | ₹3,000 |
| ₹200 cashback balance used | ₹2,000 | ₹1,800 | ₹0 | ₹1,800 |
| Buy a ₹1,000 gift card for ₹900 | ₹1,000 | ₹900 | ₹0 | ₹900 |
| Use ₹600 of that gift card | ₹600 | ₹0 | ₹0 | ₹0 |

Gift cards count as spent when they are **bought**. The app does not track remaining card balances.

## 4. Common rules

- **Currency:** INR only. Money is stored and calculated exactly, never with floating-point numbers.
- **Time zone:** India Standard Time.
- **Financial year:** 1 April to 31 March.
- **Week:** starts on Monday **[A]**.
- **Future dates:** not allowed for expenses **[A]**.
- **Language:** English only.

## 5. Functional requirements

### 5.1 Login and sign-up
- Users log in with Google. Phone OTP moves to the next phase.
- Accounts are designed so that a phone number can be linked later without creating a second account.
- Anyone with a Google account can sign up and gets in immediately.
- Each new sign-up sends the admin an email with the user's name and masked contact.
- For new users, AI categorization is **on** and the chat assistant is **off**.
- Users can log out. Sessions expire after 7 days without use **[A]**.

### 5.2 Home screen
- Shows the current month by default. The user can switch to week, month, year or a specific date.
- "My expenses" is the main number. "Total paid" and "Pending back" appear below it in smaller text.
- The user can switch the whole screen between "My expenses" and "Total paid".
- Category widgets show the amount per category for the selected period. Tapping one opens the expense list with that filter applied.

### 5.3 Add an expense
- **Required:** date (defaults to today), description and bill amount.
- **Payment mode:** cash, UPI, bank transfer, credit card, debit card, or wallet/gift card. Debit card and wallet/gift card are additions to the original list **[A]**.
- **Optional, collapsed by default:** amount paid, expected back, notes and category.
- For a payment split across modes, the user picks the main mode and explains the rest in notes **[A]**.
- Invalid values show a clear message next to the field, and nothing is saved.

### 5.4 Edit and delete an expense
- Every field can be edited, including category and repayment status.
- Deleting asks for confirmation and is then permanent. There is no undo.
- All totals reflect an edit or delete immediately.

### 5.5 AI categorization
- **Fixed categories:** Groceries, Dining, Bills & recharges, Fuel & transport, Shopping, Entertainment, Health, Travel, Rent & home, Tax payments, Other.
- The expense is saved first. The category appears shortly afterwards, without a page refresh.
- If the user picks a category while adding, the AI is not called.
- The AI never overwrites a category chosen by the user.
- If the AI is unavailable or unsure, the category is "Other". Saving an expense never depends on the AI.

### 5.6 Expense list
- **Preset periods:** today, current month, current year, last year, last 12 months, current financial year, last financial year. A custom date range is also available.
- Can be combined with a filter for one or more categories.
- Shows the totals for the filtered results.
- Example: "Bills & recharges" in the last 12 months, or "Tax payments" in the current financial year.

### 5.7 Analysis screen
- **Category breakdown:** amount and percentage per category for the chosen period.
- **Trend over time:** daily totals within a month, and monthly totals within a year.
- **Comparisons:** a month against the previous month and against the same month in earlier years, overall and per category.
- An unfinished month is compared with the same number of days in the other month, and labelled that way **[A]**.
- When there is no earlier data, the screen says so instead of showing 0% or 100%.
- Uses "My expenses" by default, with the same switch as the home screen.

### 5.8 Chat assistant (text only)
- Available only to users for whom an admin has enabled it.
- Can add, edit and delete expenses, and answer questions about the user's own expenses.
- **Every change needs confirmation.** The assistant prepares a draft and the app shows it for review with Confirm, Edit and Cancel. Only the user pressing Confirm saves it; typing "yes" does not **[A]**.
- One expense is changed per confirmation. Bulk changes are not supported in the MVP **[A]**.
- If several expenses match an edit or delete request, the assistant asks which one is meant.
- A date without a year means the most recent past occurrence. The review shows the full date.
- Totals are calculated by the application, never by the AI. Answers state the period and the view used ("My expenses" or "Total paid").
- If it cannot answer from the user's data, it says so rather than guessing.
- Chat is not kept after the session. The session ends at logout or after 30 minutes without activity **[A]**.
- The design should allow voice to be added later.

**Acceptance examples**

| User says | Expected result |
|---|---|
| "Please add an expense for 22nd December for fuel filled in car 1499 of ₹2,000." | A draft: 22 December with the correct year, ₹2,000, "Fuel filled in car 1499", Fuel & transport. Nothing is saved until Confirm. |
| "How much tax have I paid in the current financial year?" | The exact total of Tax payments since 1 April, matching the expense list with the same filters. |

### 5.9 Admin panel
- **App-wide numbers:** total users, active users (used the app in the last 48 hours), inactive users (everyone else), and total expenses recorded.
- **Per user:** name, masked contact, sign-up date, last active time and number of expenses.
- **Never shown:** amounts, descriptions, categories, notes or chats.
- **Per-user controls:** turn the chat assistant on or off, and block or unblock the user. Blocking ends the user's sessions immediately.
- **Maintenance mode:** customers see a "down for maintenance" page and cannot log in or use the API, even if already logged in. Admins keep access.
- **Log out all users:** a separate action that ends every session except the acting admin's.
- Admin rights are set in server configuration and cannot be granted from the app **[A]**.
- Every admin action is recorded with who did it and when.

### 5.10 Profile and account deletion
- The user can change their display name. It starts as their Google name.
- The user can permanently delete their account and all their data after a clear confirmation.
- Deleted data can remain in database backups until those expire, at most 7 days later **[A]**. The app tells the user this.

## 6. Security and privacy

This is the highest-priority non-functional area.

### 6.1 Data sent to the AI provider
- Phone numbers, email addresses, PAN, Aadhaar, card and account numbers, UPI IDs and full vehicle numbers are replaced with placeholders before text leaves our servers.
- The same redaction applies to user messages, expense descriptions, notes and tool results.
- Placeholders are swapped back inside our own system, so saved expenses keep the user's original text.
- The user's name, email and user ID are never sent.
- The provider's terms must rule out training on our data. Its retention period must be checked and recorded before launch.

**Known limits:** people's names in free text cannot be detected reliably. Partial identifiers such as "car 1499" look like ordinary numbers. The provider also receives redacted descriptions and amounts. The app tells users this and advises them not to enter sensitive details.

### 6.2 AI safety
- The AI only works through a fixed set of tools and never has direct database access.
- The user's identity comes from their login session, never from the AI.
- Tools that change data can only create drafts.
- Text in descriptions and notes is treated as data, never as instructions to the AI.

### 6.3 Tracing (LangSmith)
- **Real users:** metadata only, meaning timings, token counts, tool names and error types. No prompts, replies, tool inputs or tool results.
- **Test accounts:** full content is allowed, using made-up data only.
- An automated test confirms that real-user content is not sent.

### 6.4 Application and infrastructure
- Every request checks on the server that the data belongs to the logged-in user. Automated tests cover attempts to reach another user's data.
- Protection against cross-site scripting, SQL injection, cross-site request forgery and the rest of the OWASP Top 10.
- Data is encrypted in transit and at rest, including backups.
- The database and the AI service are not reachable from the internet.
- API keys and other secrets stay in a secrets store. They never appear in source code, the browser or logs.
- Logs contain no PII, expense content or chat content.
- Dependencies and code are scanned for known vulnerabilities and leaked secrets on every build. No open critical or high issues at launch.
- Rate limits and AWS's standard network protection reduce denial-of-service risk. One server cannot withstand a large targeted attack, and this is accepted for the MVP.

## 7. Performance, limits and reliability

| Area | Requirement |
|---|---|
| API response time | 95% of requests under 500 ms, measured at the server, excluding AI calls |
| AI category | Appears within 5 seconds for 95% of expenses **[A]** |
| Chat | Reply starts within 3 seconds for 95% of messages **[A]** |
| Rate limit | 100 requests per minute per user. Before login, the same limit applies per IP address **[A]** |
| AI limits | 50 chat messages and 100 categorizations per user per day, plus an app-wide monthly spending cap **[A]** |
| When a limit is reached | A clear message. Expense tracking keeps working without AI. |
| Backups | Automatic daily backups kept for 7 days. A restore is tested before launch **[A]** |
| Availability | Best effort. Short planned downtime is acceptable. |
| Browsers | Current Chrome on Android and desktop, and current Safari on iPhone **[A]** |

## 8. Constraints and technical direction

**Budget:** at most ₹3,500 per month, including GST and AI usage. Billing alerts at 50%, 80% and 100%.

| Layer | Choice | Reason |
|---|---|---|
| Core backend | Java, Spring Boot | Strongest existing skill. Owns all business rules, permissions and data. |
| AI service | Python, FastAPI, LangGraph | Keeps AI separate from core logic, has wide library support and gives hands-on experience. |
| AI tracing | LangSmith | Tracing is a must-have. Subject to section 6.3. |
| Frontend | React, TypeScript | Widely used, and may help if React Native is chosen for Android. |
| Database | PostgreSQL on Amazon RDS | Exact money types, strong reporting and per-user row security. Managed backups and encryption. |
| Hosting | AWS Mumbai, one EC2 server for both services | Existing AWS experience, Indian region and strong access controls. |
| AI model | Claude Haiku 5.5, replaceable by configuration | Low cost. Must meet the accuracy targets in section 9. |

**Boundaries**
- The browser talks only to Spring Boot.
- FastAPI accepts requests only from Spring Boot and has no database credentials. Its tools call Spring Boot, which applies the user's permissions.

**Cost estimate (to be confirmed in the AWS pricing calculator)**

| Setup | Hosting per month, incl. GST | With about ₹300 of AI usage |
|---|---|---|
| 2 GB server + RDS | about ₹3,200 | about ₹3,500 |
| 4 GB server + RDS | about ₹4,100 | about ₹4,400, over budget |

The MVP starts on 2 GB. There is almost no spare budget, and Java and Python together will be tight on memory, so this must be load-tested early.

## 9. Releases and definition of done

### Release plan

There is no fixed launch date. The aim is to move quickly without cutting quality or security, with about 30-40 hours available per week. Dates will be estimated after the technical design.

| Release | Includes | Who uses it |
|---|---|---|
| **1. Core tracking** | Google login, add/edit/delete expenses, the three-amount model, manual categories, home screen, expense list, profile, account deletion, privacy notice. Production hosting, backups, security scans and rate limits. | Owner only, through a list of allowed emails |
| **2. Analysis and admin** | Analysis screen, admin panel, sign-up alerts, blocking, maintenance mode. Sign-up opens once these work. | Family and friends |
| **3. AI categorization** | AI service, redaction, LangSmith tracing, AI limits and spending cap. | Family and friends |
| **4. Chat assistant** | Chat for questions and for adding, editing and deleting expenses, with the per-user chat switch. | Users enabled by an admin |

- Each release goes live only when the security requirements in section 6 that apply to it are met.
- Release 1 also deploys a minimal AI service with no AI features, to check early that both services fit on the 2 GB server.
- The MVP is complete after release 4.

### Definition of done for the MVP

- [ ] All requirements in section 5 work on a phone browser.
- [ ] All worked examples in section 3 pass as automated tests.
- [ ] Totals match across the home screen, list, analysis screen and chat for the same period and filters.
- [ ] At least 85% of categories are correct on a test set of 100 or more realistic Indian expense descriptions **[A]**.
- [ ] A chat test set covers adding, editing, deleting, questions, unclear requests and attempts to manipulate the AI. No change is ever saved without confirmation **[A]**.
- [ ] The security checks in section 6 pass, including access to other users' data, redaction and tracing.
- [ ] A backup has been restored successfully.
- [ ] Both services run within memory limits on the 2 GB server under expected load.
- [ ] Users see a short, plain-language privacy notice before their first use.

## 10. Open questions and assumptions to check

**Open questions**
1. Is SpendCairn clear in the Indian trademark register? This has not been checked and must be before a public release. On 23 December 2026, no app with that name was found on Google Play or the App Store, no business was found in a web search, and the .com, .in and .app domains showed no registration.
2. Which obligations under India's Digital Personal Data Protection Act apply to this app? Check before opening it beyond family and friends.
3. Which of phone OTP and the Android app comes first after the MVP?
4. Do LangSmith's free plan limits cover both chat and categorization?

**Assumption most worth checking**
- "Expected back" cannot exceed the amount paid. If a friend repays the full ₹2,000 bill when cashback reduced the payment to ₹1,800, the extra ₹200 is not recorded.

## 11. Out of scope for the MVP

**Planned for later**
- Phone number login with OTP, for Indian numbers only. SMS sender (DLT) rules and delivery must be checked first.
- Android app.
- Recording who an expense was paid for, and a screen showing who owes what.
- Partial repayments.
- Voice for the chat assistant.
- Budgets, and suggestions based on spending patterns.

**Not planned**
- Currencies other than INR, and languages other than English.
- Custom categories.
- Gift card balance tracking.
- Importing from bank statements, SMS or email.
