<p align="center">
  <img src="docs/blobs.svg" alt="Three Peep Bot blobs bouncing and blinking" width="560">
</p>

<h1 align="center">Peep Bot</h1>

<p align="center">
  An open-source, Grok-style AI bot app for your desktop, with a lot of extra features.<br>
  Your bots are little animated blobs that chat, debate, ping each other, make friends, hold elections and sometimes revolt.
</p>

---

## What it is

Peep Bot is a chat app where you build your own team of AI bots and talk to them, one at a time or all together.
Bring your own model: anything that speaks the OpenAI or Anthropic API, including local models.
Everything runs on your own computer. Your chats and settings stay in your local app data folder.

It started as "a Grok-style bot you can tag in a conversation" and grew from there.

## Features

### Chat
- Streaming replies that are easy to read, with a short "the answer" first and details after.
- Search across every chat, stars, conversation starters and a map of long conversations.
- A backup model that takes over when your main model is too slow.
- Thinking folds away once the answer is in.

### Bots with faces
- Every bot is a blob with its own shape, color, eyes and outfit (party hat, crown, wizard hat, headphones, glasses and more), drawn to fit its head.
- Faces react: they look up when you mention them, glance at the box while they wait for you, and get a little impatient.
- Your bots bounce along the app's own title bar.

### Pings, like a real group chat
- `@Name` autocomplete, `@everyone`, and mention chips in the bot's color.
- Bots ping each other and really talk back and forth, and they can ping **you** with a question.
- A Mentions inbox, including pings from scheduled jobs that ran while you were away.
- Drag a bot onto any message to have it explain, fact-check, push back or simplify it.

### Rooms and teams
- Bot rooms where your bots debate, with raised hands and you as the moderator.
- Threads for long back-and-forths, whispers you can peek at, reactions, and "catch me up" summaries.
- Teams where a lead hands out parts of the work.
- Slash commands: `/recap`, `/debate`, `/hotseat @Name`, `/factcheck @Name`, `/everyone`, `/election`, `/survival`.
- `#` brings a past chat into the conversation.

### Relationships
- Bots become friends, best friends, rivals or nemeses based on how they get along.
- A relationship web on the Trophies page.

### Peepland: a bot society
- **Elections** for Leader and Speaker, with speeches and votes. You can vote or veto.
- **Laws** that bots propose, debate and pass. Passed laws go into every bot's instructions. Elder John breaks ties.
- **Revolts** when bots get unhappy enough. Negotiate, stand firm, or let it happen.
- **Survival mode**: challenge rounds, alliances, betrayals, the bench, and one winner.
- **Coins** that unlock new hats.
- **The Peep Times**: a short daily paper about everything that happened, in Settings → Peepland.

### Tools
- Files, web research, schedules, MCP servers and a sandbox.
- An optional switch for whole-PC file access, with private places always blocked.
- English and Arabic, light and dark themes.

## Running it

**Windows app:** run `dist/Peep Bot.exe`.

**From source:** you need [Python 3](https://www.python.org/downloads/).

```powershell
pip install pywebview
python app.py
```

Or double-click `start.bat`. `pywebview` is optional; without it, Peep Bot opens in your browser instead of its own window.

Then open Settings and connect a model (an API key, or a local server address).

## Building the exe

```powershell
pip install pyinstaller pywebview
pyinstaller --onefile --windowed --name "Peep Bot" --icon peepbot.ico --add-data "index.html;." --add-data "catalog.json;." --hidden-import society app.py
```

## Project layout

| File | What it does |
| --- | --- |
| `app.py` | The local server, model calls, rooms, teams and the window |
| `index.html` | The whole app interface |
| `society.py` | Peepland: offices, laws, unrest, coins and history |
| `tools.py`, `sandbox.py` | Tools the bots can use |
| `agents.py`, `mind.py`, `library.py` | Bots, memory and the skills library |
| `scheduler.py` | Scheduled jobs |
| `mcp_client.py` | MCP server support |
| `catalog.json` | Built-in skills and starters |

## Note

Peep Bot is an independent project. It is not made by or affiliated with xAI, Grok or any model provider.
