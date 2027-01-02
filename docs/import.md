# Import earlier expenses from a CSV file

A one-time import for one user ([decision 0022](decisions/0022-import-from-csv.md)). [`infra/import_expenses/`](../infra/import_expenses/) turns the CSV into one SQL file, which replaces that user's expenses from the first date in the CSV to the last date to replace. It is all or nothing.

**The CSV and the SQL file hold personal data.** Keep both outside the repositories, never paste them or the totals into a chat or an issue, and delete the SQL file when you are done.

**Run it again only with care:** it deletes what was added in the app within the range. For a later run, give an earlier `--last-date`. It also removes every expense in the range from its collections, because it deletes the expenses and inserts them as new ones. The collections stay. Only restoring the backup brings back what was in them.

## The CSV

Save it as **CSV UTF-8**, with this first line:

```
Date,Expense,Category,My expense,Total bill amount,Expected back
```

| Column | What it holds |
|---|---|
| Date | `dd-mm-yyyy` |
| Expense | The description, at most 200 characters |
| Category | The app's code, such as `FUEL_TRANSPORT` or `OTHER_HOUSEHOLD` |
| My expense | What you paid for yourself. It is required. |
| Total bill amount | The bill. Empty means the amount paid. |
| Expected back | What others paid back. It is stored as received. Empty means 0. |

The amount paid is My expense plus Expected back. Every expense is stored with the payment mode Credit card.

## 1. Make the SQL file

In **PowerShell on your PC**, in the `spend-cairn` folder:

```
uv run --no-project --python 3.13 python infra\import_expenses\import_expenses.py --csv D:\Study\Projects\spend-cairn-import\expenses.csv --email you@example.com --output D:\Study\Projects\spend-cairn-import\import-expenses.sql
```

Use your own file name, and the email address you log in with. The last date to replace is today in India, unless you add `--last-date 2026-12-31`.

If a row is refused, it lists the line numbers and reasons and writes no file (an older file stays). Correct the CSV and run it again. Otherwise it prints the lines where bill and amount paid differ, and the totals of each month. Compare the totals with your sheet.

## 2. Rehearse on your PC

1. Start the local backend once from the latest `main` of `spend-cairn-api`, with the `local` profile as its README says, so that all migrations run.
2. Log in to it once in the app, with the same Google account, and accept the privacy notice.
3. In **pgAdmin 4 on your PC**, connected as `postgres`, open the **Query Tool** of the `spendcairn` database.
4. Open the SQL file (the folder icon). Select no text, and press **Execute** (F5). It runs the whole file.
5. It worked if the last message is `COMMIT` or "Query returned successfully". On an error nothing was changed: run `ROLLBACK;` before you try again.
6. Compare several months in the app with the sheet.

## 3. Import on the server

**First:** the server must run a backend newer than `0.1.7`, which has the newest categories and allows an amount paid above the bill, and your phone needs the app of the same time. You must have logged in to the server once.

Make the SQL file again on the same day, so that its last date is that day.

1. In the server's **Session Manager window**, make a fresh backup and read its log. The last line says `PASS, backup reported`.

   ```
   sudo systemctl start spend-cairn-backup.service
   sudo journalctl -u spend-cairn-backup.service -n 20 --no-pager
   ```

2. In **S3 → your bucket `spend-cairn-backups-…`**, create a folder `import` and upload the SQL file into it.
3. Open the uploaded file, choose **Object actions → Share with a presigned URL**, for **5 minutes**, and copy the URL. **Never paste it into a chat:** anyone who has it can download the file.
4. In the server's **Session Manager window**, open a root shell:

   ```
   sudo bash
   ```

   Then paste this whole block, and paste the link when it asks:

   ```
   {
     set -o pipefail
     echo 'Paste the link, then press Enter. It is not shown:'
     IFS= read -r -s -n 8192 link
     printf 'url = "%s"\n' "${link%$'\r'}" |
       curl --config - --fail --silent --show-error --max-time 300 |
       docker exec -i spend-cairn-db-1 psql --username postgres --dbname spendcairn \
         --no-psqlrc --quiet -v ON_ERROR_STOP=1 -v VERBOSITY=terse >/dev/null &&
       echo 'PASS, imported' || echo 'FAIL, see the error above'
     unset link
   }
   ```

   The file goes straight into the database and is not saved on the server. A download that is cut off changes nothing. Leave the root shell with `exit`.
5. Compare the totals in the app with the sheet.
6. In S3, delete the uploaded file. Delete the SQL file on your PC too.

**To undo:** restore the backup of step 1 with [`restore.sh replace`](restore.md#restore-the-live-database). What was entered after that backup is lost.
