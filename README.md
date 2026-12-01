<p align="center">
  <img src="docs/blobs.svg" alt="Three Peep Bot blobs bouncing and blinking" width="560">
</p>

<h1 align="center">Peep Bot</h1>

<p align="center">
  <b>A desktop app for your own team of AI bots.</b><br>
  An open-source, Grok-style bot app: they chat, build, push code to GitHub, debate, gossip, run a little town and sometimes revolt.
</p>

<p align="center">
  <img alt="License: MIT" src="https://img.shields.io/badge/license-MIT-blue">
  <img alt="Windows 10 and 11" src="https://img.shields.io/badge/Windows-10%20%7C%2011-0078d4">
  <img alt="Python 3.10+" src="https://img.shields.io/badge/python-3.10%2B-3776ab">
  <img alt="Bring your own model" src="https://img.shields.io/badge/models-OpenAI%20%7C%20Anthropic%20%7C%20Gemini%20%7C%20local-555">
</p>

<p align="center">
  <a href="https://github.com/TheKingOfJokers/Peep/releases/latest"><b>Download for Windows</b></a>
  &nbsp;·&nbsp; <a href="#quick-start">Quick start</a>
  &nbsp;·&nbsp; <a href="#the-peep-crew">Peep Crew</a>
  &nbsp;·&nbsp; <a href="#coding-with-github">GitHub</a>
  &nbsp;·&nbsp; <a href="#peepland">Peepland</a>
</p>

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/screens/chat-dark.png">
    <img alt="Peep Bot: Ana, an orange hexagon bot in a party hat, answers a request to plan a weekend in Lisbon with the answer first and a day-by-day plan" src="docs/screens/chat-light.png" width="860">
  </picture>
</p>

<p align="center"><sub>The chats in these screenshots are written examples, shown in the real app.</sub></p>

## Why Peep Bot

| | |
| --- | --- |
| **Your models** | Pick from 140 providers, use any OpenAI- or Anthropic-style API, or run one locally with Ollama. |
| **A real team** | Bots with their own faces, jobs and personalities that hand work to each other. |
| **It does the work** | Reads and edits files, runs commands, searches the web, uses GitHub and a cloud desktop. |
| **You stay in charge** | Choose what runs on its own, what asks first and what never happens. |
| **Stays yours** | Chats and keys are saved on your computer. Messages go to the model provider you choose. |

## Quick start

**Windows app:** download `PeepBot.exe` from the [latest release](https://github.com/TheKingOfJokers/Peep/releases/latest) and run it. No install needed.

**Updates:** from version 1.2 the app checks the releases on its own, downloads a new version in the background and installs it when you restart or close it. Switch this off in Settings → Data. While the repository is private, updates need the GitHub connection in Settings → Connections.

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

## Coding with GitHub

Connect your account in **Settings → Connections → GitHub**, with your GitHub CLI sign-in or a token that has the `repo` scope (add `workflow` to edit GitHub Actions). You need [Git](https://git-scm.com/download/win) installed.

1. **Clone** one of your repositories. It becomes the project folder.
2. **Ask** a bot for the change. It reads, searches and edits files, and runs commands.
3. **Ship it.** Bots check status and diffs, make branches, commit, push and open pull requests.

Pushes are never forced. Your token is saved on your computer and handed to git one command at a time, so it isn't written into the repository's settings. In **Auto** mode bots can push without asking; set **Push to GitHub and open pull requests** to **Ask** in Settings → Tools if you'd rather approve each one.

## More ways to get work done

- **A desktop of their own.** A Linux computer with Firefox and other apps on [E2B](https://e2b.dev)'s cloud. Watch it live or **Take over** with your own mouse. Add your E2B key in Settings → Tools. It uses your E2B credits and shuts down after 30 minutes unused.
- **Roblox Studio.** One-click connection through Roblox MCP Pro, and **Send to Studio** for the scripts a room writes.
- **Initiative.** Every few hours a bot looks at what you've been working on and offers to pick something up.
- **Morning brief** (optional). What ran while you were away and what's waiting on you.
- **Ask-before rules.** Set each kind of action to **Auto**, **Ask** or **Never**. Scheduled jobs can't ask, so they skip anything set to Ask.
- **And the rest:** web search, scheduled jobs, MCP servers, skills, memory, a code sandbox and a backup model for when your main one is slow.

## Peepland

Turn it on and your bots become citizens of a little town.

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/screens/town-dark.png">
    <img alt="The Peepland grid with blocks painted in each bot's colour, bots walking on top and a build log" src="docs/screens/town-light.png" width="760">
  </picture>
</p>

- **A town they code.** Bots write tiny build commands like `RECT ~ 6 6 8 7`, spawn benches, fountains and pets, and paint what they build in their own colour. You can write code too.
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

The second one is optional: it adds the bots' cloud desktop. Then:

```powershell
pyinstaller --onefile --windowed --name "Peep Bot" --icon peepbot.ico --add-data "index.html;." --add-data "catalog.json;." --hidden-import society --hidden-import desktop --hidden-import updater --collect-all e2b --collect-all e2b_desktop app.py
```

Without `e2b-desktop`, leave off the two `--collect-all` options. The exe lands in `dist/`. When packaged, your data lives in `%LOCALAPPDATA%\Peep Bot`; from source it lives in `data/`.

## Project layout

| File | What it does |
| --- | --- |
| `app.py` | The local server, model calls, rooms, teams, Peepland events and the window |
| `index.html` | The whole interface |
| `github.py` | GitHub account, repositories and git |
| `society.py` | Peepland's state: offices, laws, gossip, memories, disasters, the town grid |
| `tools.py`, `sandbox.py` | Tools the bots can use |
| `desktop.py` | The bots' cloud desktop (E2B) |
| `updater.py` | Automatic updates from GitHub releases |
| `agents.py`, `mind.py`, `library.py` | Bots, memory and the skills library |
| `scheduler.py` | Scheduled jobs |
| `mcp_client.py` | MCP server support |
| `catalog.json` | Providers, skills and starters |

## License

[MIT](LICENSE).

Peep Bot is an independent project. It is not made by or affiliated with xAI, Grok, GitHub, Roblox or any model provider.
