# Letter Gift daily poster

Posts one card a day to lettergifts.in at 10:00 AM IST using GitHub Actions. Free.

- `content_bank.json`: 30 ready posts, used in order. Add more when they run out.
- Needs two repository secrets: `IG_USER_ID` and `IG_ACCESS_TOKEN` (token of the lettergifts.in page only).
- Run it by hand: Actions tab > "Daily Instagram post" > Run workflow.
- Local preview: `pip install -r requirements.txt && python main.py --dry-run`
