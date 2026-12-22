# Weekly Jira and Confluence Status Report

This local macOS job reads Jira issues and recently updated Confluence pages,
builds a stakeholder summary for the previous seven days, and creates an
**unsent Outlook draft**. It does not send email or modify Jira/Confluence.

The report includes delivered issues, active issues updated during the period,
blockers, overdue or upcoming due dates, Confluence page updates, and counts.
It is configured for Friday at 15:00 Europe/Warsaw.

## Setup

1. Use Python 3.9 or later and install the dependencies:

   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   python -m pip install -r requirements.txt
   ```

2. Copy `.env.example` to `.env`. Fill in:

   - Your Atlassian Cloud site origin, account email, and API token.
   - Jira project keys and Confluence space keys as comma-separated values.
     The automation requires explicit scope and will not search every project
     or space automatically.
   - Email addresses for the CEO, delivery lead, developer lead, and QA lead.
   - A Microsoft Entra public-client app's client ID and your organization
     tenant ID (or `organizations` if allowed by your administrator).

   Do not commit `.env` or share tokens in chat. The `.env` file is ignored by
   Git. Restrict its permissions with `chmod 600 .env`. Jira/Confluence access
   uses the Atlassian account email and API token.
   Microsoft sign-in uses delegated `Mail.ReadWrite` permission so the script
   can create a draft in the signed-in Outlook mailbox. Your administrator may
   need to approve the Entra app or permission. Configure it as a public
   client and enable device-code flow in Microsoft Entra.

3. Sign in interactively once and preview the report:

   ```bash
   python weekly_status_report.py --authenticate-only
   python weekly_status_report.py --preview
   ```

   The Microsoft device-code sign-in is cached under
   `~/Library/Application Support/Weekly Status Report/`. The cache is written
   with owner-only permissions. If your organization later requires
   re-authentication, run the sign-in command again.

4. Create a test draft and confirm it appears in Outlook **Drafts**:

   ```bash
   python weekly_status_report.py
   ```

5. After confirming the draft, install the weekly LaunchAgent:

   ```bash
   python install_launch_agent.py --install
   ```

   The script prints the `launchctl bootstrap` command to load the schedule.
   The Mac must be on and the user logged in at the scheduled time. Ensure the
   Mac's system timezone is set to Europe/Warsaw. Logs are written to `logs/`.

To unload the schedule, use `launchctl bootout gui/$(id -u)
~/Library/LaunchAgents/com.local.weekly-status-report.plist`. To remove it,
unload it first, then delete that specific plist.

## Validation

Run the local tests without contacting Atlassian or Microsoft:

```bash
python -m unittest discover -s tests
```
