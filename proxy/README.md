# Peep's cloud (the proxy)

A small server on Vercel that lets Peep Bot users run the **cloud desktop** and the **code sandbox** without an E2B key of their own. Your E2B key lives only here, in Vercel's environment variables. The `.exe` never contains it.

```
Peep Bot app  --(GitHub sign-in token)-->  this proxy  --(your E2B key)-->  E2B
```

- **Who is asking:** the app sends the GitHub token the user already connected. The proxy asks GitHub whose it is, and that account is who the limits apply to. There are no new accounts or passwords.
- **Who may use it:** only GitHub usernames in `ALLOWED_GITHUB_LOGINS`, unless you set `OPEN_TO_ALL=1` (which also needs the Redis store so limits can be counted).
- **Limits (defaults):** one desktop per user, 6 desktop starts and 100 code runs a day each, a desktop lives at most 45 minutes and stops itself after 15 idle, 20 running at once, 200 starts a day for everyone. All can be changed with environment variables (see `.env.example`).
- **Off switch:** set `PEEP_PAUSED=1`.
- **Privacy:** a user's screenshots and code pass through this server and E2B. The server doesn't log their contents.

## Set it up (once)

You need a Vercel account, Node.js, and an E2B account. You type the key yourself; nobody else needs to see it.

1. In a terminal: `npm i -g vercel`, then `vercel login`.
2. In this `proxy/` folder: `vercel link` (make a new project, name it e.g. `peep-cloud`).
3. Add the settings. Each command asks you to type the value; pick **Production** (and Preview if you want):
   - `vercel env add E2B_API_KEY`  (your E2B key)
   - `vercel env add ALLOWED_GITHUB_LOGINS`  (your GitHub username, and friends', separated by commas)
4. Add the daily counters: in the Vercel dashboard open **Storage → Upstash Redis**, create a store and connect it to this project. That adds the needed variables.
5. `vercel --prod`
6. Check it: open `https://<your-project>.vercel.app/api/health`. It should show `{"ok": true, ...}`.
7. Tell the app where it is: set `DEFAULT_URL` in `cloud.py` to that address, then rebuild and release the app. (For a quick try without rebuilding, set the `PEEP_CLOUD_URL` environment variable.)

Users then just connect GitHub in Peep Bot (Settings → Connections). **The E2B key stays on your account and you pay for the usage**, so keep the allow-list short, and keep an eye on E2B's usage page.

## Endpoints

All take `Authorization: Bearer <GitHub token>` and JSON.

| Path | What it does |
| --- | --- |
| `GET /api/health` | Shows the service is up (no sign-in) |
| `POST /api/status` | Who you are, your desktop's state and the limits |
| `POST /api/desktop/start` | Start a desktop (or return the running one) |
| `POST /api/desktop/act` | Do one action and get a screenshot back |
| `POST /api/desktop/stop` | Shut it down |
| `POST /api/sandbox/run` | Run code in a fresh sandbox |

## Notes

- Versions are pinned in `requirements.txt` because the live-view fix-up in `ops.py` (`_attach`) uses a private part of `e2b-desktop`.
- If you ever need to replace the E2B key, change `E2B_API_KEY` in Vercel and redeploy. Nothing else changes.
