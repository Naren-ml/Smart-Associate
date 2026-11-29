# Smart Associate backend

## Initial administrator

The first active administrator must be provisioned before starting a new database. Set these environment variables in the backend deployment environment:

- `SMART_ASSOCIATE_BOOTSTRAP_ADMIN_ID` — initial administrator User ID.
- `SMART_ASSOCIATE_BOOTSTRAP_ADMIN_PASSWORD` — initial password (at least 10 characters).
- `SMART_ASSOCIATE_BOOTSTRAP_ADMIN_NAME` — optional display name.

The bootstrap account is created only when the database has no active administrator. Passwords are stored as Argon2 hashes. Do not commit credentials or place production secrets in source control.

On startup, existing employee rows without a User ID receive a stable `SA-` ID based on their database record. Admins can then edit those IDs and manage active status or reset passwords from the Staff Management dashboard.

## Staff activity and audit exports

Staff authenticate with User ID and password, record their own attendance and dated work notes, and update assigned task status. Admins can download a CSV report for a date range from **Dashboard → Staff Management**. The report combines attendance duration, work notes, and task-completion history.

## Clean-slate activity and chat

The application does not seed demo accounts or sample attendance. To remove existing attendance, work logs, tasks/filing dates, task history, chats, and chat attachments while preserving all employee accounts, first take a backup of the database. Then run the cleanup utility against the intended database from the backend directory:

```powershell
python scripts/clear_activity.py
python scripts/clear_activity.py --confirm-clean-slate
```

The first command only prints row counts. Verify that it reports the intended production database before running the second command. Run production cleanup from the hosting provider's shell after confirming the deployed `DATABASE_URL`; do not run the confirmed command against a local database by mistake.

Staff can message other active accounts and upload supported files up to 10 MB. Admins can review and delete an associate's conversations from **Team Chat → Manage user chats**.

## Production frontend and API

The Vercel site serves the frontend only; the FastAPI service must also be deployed to a public Python-capable host. Production builds default to `https://smart-associate.onrender.com`; set `VITE_API_BASE_URL` in Vercel only if the backend URL changes, then redeploy the frontend. Do not set it to `localhost` or `127.0.0.1` for production: those addresses refer to each visitor's own device.

The backend CORS allowlist includes `https://aravindassociatesca.in` and `https://www.aravindassociatesca.in`. After changing backend CORS settings, redeploy or restart the backend.

### Render setup and recovery

In the Render service's **Environment** settings, configure:

- `SMART_ASSOCIATE_SECRET_KEY` — a long, randomly generated secret that stays unchanged between deploys. Do not use the temporary key printed by the app.
- `SMART_ASSOCIATE_BOOTSTRAP_ADMIN_ID` and `SMART_ASSOCIATE_BOOTSTRAP_ADMIN_PASSWORD` — a unique initial admin User ID and a strong password of at least 10 characters. The password is only used to create the first active admin when the database has none; keep it private and change it after signing in.
- `DATABASE_URL` — a persistent production database connection. The default SQLite file is not durable on an ephemeral Render filesystem. Do not switch databases without preserving or migrating any existing staff and audit data.

Save the environment settings, then manually deploy the latest commit on `main`. The service must finish startup successfully before the updated CORS policy can serve the site. Check the Render logs for `Application startup complete`; a deployment that exits with “No active admin exists” did not become the active API deployment. Once it is live, both the apex and `www` domain should be accepted by the login preflight.

Run the backend tests from this directory with:

```powershell
python -m pytest
```
