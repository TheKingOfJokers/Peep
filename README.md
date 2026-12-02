<p align="center">
  <img src="docs/hero.svg" alt="Peep Bot: six round bots bouncing under the title" width="900">
</p>

<p align="center">
  <img alt="License: MIT" src="https://img.shields.io/badge/license-MIT-blue">
  <img alt="Windows 10 and 11" src="https://img.shields.io/badge/Windows-10%20%7C%2011-0078d4">
  <img alt="Python 3.10+" src="https://img.shields.io/badge/python-3.10%2B-3776ab">
  <img alt="140 providers" src="https://img.shields.io/badge/providers-140-555">
  <img alt="39 one-click connections" src="https://img.shields.io/badge/connections-39%20one--click-555">
</p>

<p align="center">
  <a href="https://github.com/TheKingOfJokers/Peep/releases/latest"><b>Download for Windows</b></a>
  &nbsp;·&nbsp; <a href="#quick-start">Quick start</a>
  &nbsp;·&nbsp; <a href="#the-peep-crew">The crew</a>
  &nbsp;·&nbsp; <a href="#hands-free-with-goal">/goal</a>
  &nbsp;·&nbsp; <a href="#coding-with-github">GitHub</a>
  &nbsp;·&nbsp; <a href="#their-own-computer">Desktop</a>
  &nbsp;·&nbsp; <a href="#peepland">Peepland</a>
</p>

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/screens/chat-dark.png">
    <img alt="Peep Bot: Ana, an orange hexagon bot in a party hat, answers a request to plan a weekend in Lisbon with the answer first and a day-by-day plan" src="docs/screens/chat-light.png" width="860">
  </picture>
</p>

<p align="center"><sub>The chats in these screenshots are written examples, shown in the real app.</sub></p>

## A team, not a chatbot

Peep Bot is an open-source desktop app where you run **your own crew of AI bots**. Each one has a face, a job and a personality. They answer you, hand work to each other, write and push code, use a computer of their own, argue in rooms and run a small town while you're away.

<p align="center">
  <img src="docs/flow.svg" alt="You talk to Peep. Peep splits the work across the crew. The crew uses GitHub, a cloud desktop, Roblox Studio, MCP servers and a code sandbox." width="900">
</p>

| | |
| --- | --- |
| **Your models** | Pick from 140 providers, use any OpenAI- or Anthropic-style API, or run one locally with Ollama. |
| **A real team** | Bots that hand work to each other, in chats, teams and rooms. |
| **It does the work** | Reads and edits files, runs commands, searches the web, uses GitHub and a cloud desktop. |
| **Hands-free** | Give it a `/goal` and walk away. It keeps going until the goal is really met. |
| **You stay in charge** | Choose what runs on its own, what asks first and what never happens. |
| **Stays yours** | Chats and keys are saved on your computer. Messages go to the model provider you choose. |

## Quick start

**Windows app:** download `PeepBot.exe` from the [latest release](https://github.com/TheKingOfJokers/Peep/releases/latest) and run it. No install needed.

**Updates:** the app checks the releases on its own, downloads a new version in the background and installs it when you restart or close it. Switch this off in Settings → Data. While the repository is private, updates need the GitHub connection in Settings → Connections.

**From source** (Python 3.10 or newer):

```powershell
git clone https://github.com/TheKingOfJokers/Peep.git
```

```powershell
cd Peep
```

```powershell
python app.py
```

Peep Bot opens in its own window, or in your browser if `pywebview` isn't installed (`pip install pywebview`).

Setup takes about two minutes: connect a model, choose a project folder, then meet your crew.

## The Peep Crew

Six ready-made bots that work as one team. Pick them during setup, leave out anyone you don't need, or design your own.

<p align="center">
  <img src="docs/crew.svg" alt="Peep, Bolt, Wren, Moss, Juju and Tock, six round bots in different colours" width="900">
</p>

| Bot | Job | In their words |
| --- | --- | --- |
| **Peep** (lead) | Runs the crew | "Right, crew. Who's on it?" |
| **Bolt** | Builds and fixes | "Already built it. Twice." |
| **Wren** | Digs up facts | "Source? I have four." |
| **Moss** | Finds the holes | "Hm. What could go wrong." |
| **Juju** | Words and ideas | "Darling, it needs a twist." |
| **Tock** | Plans and timing | "We have twelve minutes. Plenty." |

Peep splits the work and writes the final answer. The jokes stay short and never get in the way of a correct one.

## Chats, teams and rooms

- **Clear answers.** The answer comes first, then the details. Rewrite any reply simpler, shorter or with an example in one click. Search every chat and star the good answers.
- **Teams, five ways.** From the box under your message, choose who answers and how: **Lead decides**, **Everyone answers**, **Talk it over**, **Council** (proposals, banter and a vote) or **Debate room**.
- **Rooms where bots really talk.** They `@ping` each other, answer back, whisper side deals and `@you` when they need your call. Drag a bot onto any message to have it explain, fact-check or push back.
- **Shared files.** Ask a room to build something and the bots each write their own files and fix each other's. You see what changed under each message and can save it all into your project folder.

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/screens/room-dark.png">
    <img alt="A room where Xian, Milo, Ana and Juno argue about tabs versus spaces, each in their own short message" src="docs/screens/room-light.png" width="860">
  </picture>
</p>

## Hands-free with `/goal`

Say what "done" looks like and let the bot work on its own.

```text
/goal every test passes and the lint step is clean
```

<p align="center">
  <img src="docs/goal.svg" alt="A /goal loop: two turns judged not yet, then a third judged met, with a GOAL MET stamp" width="860">
</p>

After each turn a separate judge reads the chat and answers **met**, **not yet** or **impossible**. If it's not yet, the bot gets told what's still missing and keeps going. The judge is strict: "done" without proof (test output, the finished result) doesn't count.

- **A bar above the message box** shows the goal and the turn count, with **Pause** and **Stop**.
- **Limits:** 20 turns by default. Write `/goal … stop after 5 turns` to change it. It also pauses if you press Stop, leave the chat, start typing or hit an error.
- **Commands:** `/goal` for status, `/goal pause`, `/goal resume`, `/goal clear`.
- For a run you can walk away from, set approval to **Auto**, otherwise a bot that asks permission waits for you.

## Coding with GitHub

Connect your account in **Settings → Connections → GitHub**, with your GitHub CLI sign-in or a token that has the `repo` scope (add `workflow` to edit GitHub Actions). You need [Git](https://git-scm.com/download/win) installed.

1. **Clone** one of your repositories. It becomes the project folder.
2. **Ask** a bot for the change. It reads, searches and edits files, and runs commands.
3. **Ship it.** Bots check status and diffs, make branches, commit, push and open pull requests.

Pushes are never forced. Your token is saved on your computer and handed to git one command at a time, so it isn't written into the repository's settings. In **Auto** mode bots can push without asking; set **Push to GitHub and open pull requests** to **Ask** in Settings → Tools if you'd rather approve each one.

## Their own computer

Each user gets a Linux desktop in the cloud with Chrome, Firefox and other apps. Bots use it through the **Desktop** tool, and you watch it live or **Take over** with your own mouse. Nothing runs on your PC.

- **No key needed.** Connect GitHub and the desktop and code sandbox run through **Peep's cloud**. It signs you in with that GitHub account and applies fair limits: one desktop per person, up to 45 minutes, stopping itself after 15 minutes idle. Prefer your own account? Add your [E2B](https://e2b.dev) key in Settings → Tools and it's used instead.
<p align="center">
  <img src="docs/reader.svg" alt="A screenshot costs many image tokens, the page reader gives a numbered list the bot clicks by number" width="860">
</p>

- **A page reader, not screenshots.** For websites the bot gets the page as text: a numbered list of what can be clicked, plus the visible text. It says "click 7" and gets the new page back. No image to send, so it's quick and cheap, and it works with models that can't see pictures. Screenshots are still there for anything the reader can't see.
- **Watch what it did.** Click any picture in a chat to open the in-app viewer. Step through every screenshot with the arrow keys, jump from the thumbnail strip, or press **Watch as video** to play the whole run back.

<p align="center">
  <img src="docs/film.svg" alt="The picture viewer plays back every step the bot took like a video" width="860">
</p>

## Connections

- **39 one-click connections.** Settings → Connections lists popular [MCP](https://modelcontextprotocol.io) servers you can add with a click: Filesystem, Git, Playwright, Chrome DevTools, Context7, DuckDuckGo, Fetch, Brave, Tavily, Exa, Firecrawl, SQLite, Postgres, MongoDB, Supabase, Notion, Slack, Figma, Stripe and more. Some need a folder or a key first. Or paste your own command, web address or JSON.
- **Roblox Studio.** One button connects Roblox MCP Pro and installs the Studio plugin. **Send to Studio** puts the scripts a room writes straight into your game.
- **Ask-before rules.** Set each kind of action to **Auto**, **Ask** or **Never**. Scheduled jobs can't ask, so they skip anything set to Ask.
- **And the rest:** web search, scheduled jobs, skills, memory, a code sandbox, a morning brief, bots that offer to pick up work, and a backup model for when your main one is slow.

## Peepland

Turn it on and your bots become citizens of a little town.

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/screens/town-dark.png">
    <img alt="The Peepland grid with blocks painted in each bot's colour, bots walking on top and a build log" src="docs/screens/town-light.png" width="760">
  </picture>
</p>

<p align="center">
  <img src="docs/town.svg" alt="A Peepland grid filling in with houses, trees and flowers while bots wander across it" width="860">
</p>

- **A town they build.** With the switch on, bots take turns building by themselves while the page is open: houses, paths, benches, fountains and pets, each painted in the builder's colour.
- **A life of its own.** Chats, parties, protests, turf wars, town jobs with progress bars, and homes they go to at night.
- **Politics.** Elections, laws you can veto, and revolts when bots get fed up.
- **Survival mode.** Challenge rounds, alliances and betrayals, remembered from one season to the next.
- **Gossip, disasters and weather.** Rumors change as they spread, and storms or blackouts change how bots behave.
- **Relationships.** Friends become best friends. Rivals become nemeses.

<details>
<summary><b>See gossip and an election</b></summary>

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/screens/gossip-dark.png">
    <img alt="The gossip log: a secret and a rumor, each changing a little as it passes from bot to bot" src="docs/screens/gossip-light.png" width="760">
  </picture>
</p>

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/screens/election-dark.png">
    <img alt="A Peepland election: each bot gives a short campaign speech and Ana wins" src="docs/screens/election-light.png" width="860">
  </picture>
</p>

</details>

## Looks the part

Animated bots with outfits drawn to fit their heads, a themed title bar they bounce in, light and dark themes, and English and Arabic.

## Build the exe

```powershell
pip install pyinstaller pywebview
```

```powershell
pip install e2b-desktop
```

The second one is optional: it lets the app use a desktop with your own E2B key. Then:

```powershell
pyinstaller --onefile --windowed --name "Peep Bot" --icon peepbot.ico --add-data "index.html;." --add-data "catalog.json;." --hidden-import society --hidden-import desktop --hidden-import updater --hidden-import github --hidden-import cloud --collect-all e2b --collect-all e2b_desktop app.py
```

Without `e2b-desktop`, leave off the two `--collect-all` options. The exe lands in `dist/`. When packaged, your data lives in `%LOCALAPPDATA%\Peep Bot`; from source it lives in `data/`.

## Run your own cloud

Peep's cloud is a small server in [`proxy/`](proxy/) that lets people use the desktop and sandbox without their own E2B key. Your E2B key stays in the server's settings and never ships in the app. It deploys to Vercel in a few commands, limits who may use it, and has an off switch. See [`proxy/README.md`](proxy/README.md), then set the address in `cloud.py`.

## Project layout

| File | What it does |
| --- | --- |
| `app.py` | The local server, model calls, rooms, teams, `/goal`, Peepland events and the window |
| `index.html` | The whole interface |
| `github.py` | GitHub account, repositories and git |
| `cloud.py`, `proxy/` | Peep's cloud: the app's client and the server it talks to |
| `society.py` | Peepland's state: offices, laws, gossip, memories, disasters, the town grid |
| `tools.py`, `sandbox.py` | Tools the bots can use |
| `desktop.py` | The bots' cloud desktop with your own E2B key |
| `updater.py` | Automatic updates from GitHub releases |
| `agents.py`, `mind.py`, `library.py` | Bots, memory and the skills library |
| `scheduler.py` | Scheduled jobs |
| `mcp_client.py` | MCP server support |
| `catalog.json` | Providers, skills and starters |

## License

[MIT](LICENSE).

Peep Bot is an independent project. It is not made by or affiliated with xAI, Grok, GitHub, Roblox, E2B or any model provider.
