# Codespace bridge

A small HTTP server that lets your own website run commands and edit files inside a GitHub Codespace.

> **Warning:** anyone who has your secret key can run any command in this Codespace,
> including reading its tokens. Treat the key like a password.

## Set up

Copy the `codespace-bridge` folder into your repository, open it in a Codespace, then:

```bash
cd codespace-bridge
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
python -c "import secrets; print(secrets.token_urlsafe(32))"
```

Paste the printed key after `AGENT_SECRET_KEY=` in `.env`, then start the server:

```bash
python server.py
```

## Check it

In a second terminal, inside `codespace-bridge`:

```bash
KEY=$(grep '^AGENT_SECRET_KEY=' .env | cut -d= -f2-)
curl -H "Authorization: Bearer $KEY" http://127.0.0.1:8000/health
```

You should see `{"status":"ok"}`. Without the header you get `401`.

## Connect your website

1. Set `ALLOWED_ORIGIN` in `.env` to your website's address and restart the server.
2. Make port 8000 public (a private port blocks calls from another website):

   ```bash
   gh codespace ports visibility 8000:public -c "$CODESPACE_NAME"
   ```

3. The address is:

   ```bash
   echo "https://$CODESPACE_NAME-8000.$GITHUB_CODESPACES_PORT_FORWARDING_DOMAIN"
   ```

**Keep the key out of your website's public code.** Anything in browser JavaScript can be read by
every visitor. Either call the bridge from your website's own backend, or have the page ask you for
the key and keep it only in your browser.

Set the port back to private when you are not using it:

```bash
gh codespace ports visibility 8000:private -c "$CODESPACE_NAME"
```

## API

All requests need `Authorization: Bearer <AGENT_SECRET_KEY>`.

| Request | Body | Reply |
|---|---|---|
| `GET /health` | none | `{"status": "ok"}` |
| `POST /run-command` | `{"command": "ls", "timeout": 30}` | `{"stdout", "stderr", "exit_code", "timed_out"}` |
| `POST /file` | `{"action": "list", "path": "."}` | `{"path", "entries"}` |
| `POST /file` | `{"action": "read", "path": "a.txt"}` | `{"path", "content"}` |
| `POST /file` | `{"action": "write", "path": "a.txt", "content": "hi"}` | `{"path", "bytes_written"}` |

```js
const res = await fetch(`${bridgeUrl}/run-command`, {
  method: "POST",
  headers: { Authorization: `Bearer ${key}`, "Content-Type": "application/json" },
  body: JSON.stringify({ command: "git status", timeout: 30 }),
});
console.log(await res.json());
```

## Limits

- Timeout: 1 to 600 seconds. A command still running then is killed with its child processes, and
  `exit_code` is `124`. A program that deliberately detaches itself into a new session can survive.
- Up to 4 commands at once (`429` beyond that).
- Output is cut at 1 MB per stream; files are limited to 2 MB of UTF-8 text.
- `/file` cannot leave the workspace or open the bridge's own folder. `/run-command` is a real shell
  and is **not** confined to the workspace.
