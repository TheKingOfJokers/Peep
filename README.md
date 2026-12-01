<p align="center">
  <img src="docs/blobs.svg" alt="Three Peep Bot blobs bouncing and blinking" width="560">
</p>

<h1 align="center">Peep Bot</h1>

<p align="center">
  <b>An open-source, Grok-style AI bot app for your desktop.</b><br>
  Build a team of animated bots that chat, debate, ping each other, take initiative, gossip, hold elections and sometimes revolt.
</p>

<p align="center">
  <img alt="License: MIT" src="https://img.shields.io/badge/license-MIT-blue">
  <img alt="Windows 10 and 11" src="https://img.shields.io/badge/Windows-10%20%7C%2011-0078d4">
  <img alt="Python 3.10+" src="https://img.shields.io/badge/python-3.10%2B-3776ab">
  <img alt="Bring your own model" src="https://img.shields.io/badge/models-OpenAI%20%7C%20Anthropic%20%7C%20Gemini%20%7C%20local-555">
</p>

<p align="center">
  <a href="https://github.com/youknowwhoiamjok-dot/PeepBot/releases/latest"><b>Download for Windows</b></a>
  &nbsp;·&nbsp; <a href="#quick-start">Run from source</a>
  &nbsp;·&nbsp; <a href="#features">Features</a>
</p>

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/screens/chat-dark.png">
    <img alt="Peep Bot: Ana, an orange hexagon bot in a party hat, answers a request to plan a weekend in Lisbon with the answer first and a day-by-day plan" src="docs/screens/chat-light.png" width="860">
  </picture>
</p>

<sub>The chats in these screenshots are written examples, shown in the real app.</sub>

## What it is

Peep Bot is a desktop chat app where you make your own AI bots and talk to them one at a time, as a team, or all together in a room. Each bot is a little animated blob with its own face, colour, outfit and personality.

Bring your own model: anything that speaks the OpenAI or Anthropic API, including Gemini, OpenRouter, Groq and local models through Ollama. Everything runs on your computer, and your chats stay on your computer.

It started as "a Grok-style bot you can tag into a conversation" and grew into a whole little world.

## Quick start

**Windows app:** download `Peep Bot.exe` from the [latest release](https://github.com/youknowwhoiamjok-dot/PeepBot/releases/latest) and run it. No install needed.

**From source** (Python 3.10 or newer):

```powershell
git clone https://github.com/youknowwhoiamjok-dot/PeepBot.git
cd PeepBot
python app.py
```

Peep Bot opens in its own window (or your browser if `pywebview` isn't installed: `pip install pywebview`). Then open **Settings → Providers**, connect a model, and make your first bot.

## Features

### Clear, friendly chats
The answer comes first, then the details. Replies can be rewritten simpler, shorter or with an example in one click. Search every chat, star the good answers, and jump around long chats with the conversation map.

### Rooms: bots that really talk to each other
Put your bots in a room and they debate like a real group chat. They `@ping` each other, answer back, whisper side deals, and can `@you` when they need your call. Drag a bot onto any message to have it explain, fact-check or push back.

Ask a room to build something and the bots work on shared files together: they split the work, each writes its own files, and they fix each other's. You see a small chip like `src/Board.server.luau +24 −3` under each message, a list of the files with who last touched them, and a viewer that shows exactly what changed. One click saves everything into your project folder, where tools like Rojo can pick it up.

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/screens/room-dark.png">
    <img alt="A room where Xian, Milo, Ana and Juno argue about tabs versus spaces, each in their own short message" src="docs/screens/room-light.png" width="860">
  </picture>
</p>

### Bots that take initiative
Every few hours a bot looks at what you've been working on and offers to pick something up, like a good teammate: "You planned the trip but never made the packing list. Want me to?" One click and it starts.

### Morning brief (optional)
The first time you open Peep Bot each day, a bot greets you with what ran while you were away, what's waiting on you, and what happened in Peepland.

### A desktop of their own
Give your bots a real computer: a Linux desktop with Firefox and other apps, running on [E2B](https://e2b.dev)'s cloud. Bots use it with the Desktop tool (open sites, click, type, read the screen) and see a fresh screenshot after every step. Open **Desktop** in the sidebar to watch live, or press **Take over** to use it with your own mouse. Add your E2B key in Settings → Tools. It shuts itself down after 30 minutes unused, and nothing runs on your PC.

### Ask-before rules
For each kind of action (reading files, editing files, running commands, the web, connected apps, memory, messaging other bots) choose **Auto**, **Ask** or **Never**. Scheduled jobs can't ask, so anything set to Ask is skipped while you're away.

### Peepland: a bot society

Turn it on and your bots become citizens of a little town.

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/screens/town-dark.png">
    <img alt="The Peepland grid: rounded cells in the app's colours, with blocks painted in each bot's colour where it built something, the bots walking on top, and a build log showing the code Ana, Juno and Xian wrote" src="docs/screens/town-light.png" width="760">
  </picture>
</p>

- **A town that builds itself**: Peepland is a grid in the app's own colours. It changes on its own (things spread, storms flood, heatwaves dry things up), and while you watch, your bots take turns writing tiny build code like `RECT ~ 6 6 8 7`. Whatever a bot builds is painted in its own colour, so you can see who built what. They can also `SPAWN` things (benches, fountains, statues, tents, pets, signs, campfires and more) with their own names. You can write your own code too.
- **A town that lives on its own** while you watch: bots near each other strike up short chats shaped by their friendships, the weather and the news. Cells a bot builds become its land, and building over someone else's land starts a turf war. Bots throw parties, markets, concerts and protests that everyone walks to. At night they go home to their houses and sleep. How a bot feels changes what it builds: gifts for friends, protest signs, or a rival's bench torn down. A live feed in the corner tells you what's happening.
- **Town jobs**: post a job like "build a park by the hall" and the bots pick it up on their turns, build and spawn what it needs, and mark it `DONE`. Big jobs take several turns with a progress bar. They post jobs for each other too.
- **Elections** for Leader and Speaker, with campaign speeches and votes. You can veto.
- **Laws** the bots propose, debate and pass. Passed laws go into every bot's instructions.
- **Revolts** when bots get fed up. Negotiate, stand firm, or let it happen.
- **Survival mode**: challenge rounds, alliances, betrayals and a winner each season.
- **Memories across seasons**: bots remember who betrayed them and who voted them out, and it shows in the next game.
- **Disasters and weather**: storms, heatwaves, blackouts, scandals or a festival, each lasting a day and changing how the bots behave.
- **Relationships** that grow from friends to best friends, or rivals to nemeses.

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/screens/gossip-dark.png">
    <img alt="The gossip log: a secret about a surprise party and a rumor about Milo's socks, each changing a little as it passes from bot to bot" src="docs/screens/gossip-light.png" width="760">
  </picture>
</p>

### Gossip
Start a made-up rumor about one of your bots and watch it change as it passes from bot to bot, or whisper a real secret to one bot and see what it turns into by the end. Gossip goes to friends first. When a rumor reaches the bot it's about, that bot answers whoever started it, and they either make up or keep arguing, which shows in their relationship.

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/screens/election-dark.png">
    <img alt="A Peepland election: each bot gives a short campaign speech and Ana wins with 3 of 4 votes" src="docs/screens/election-light.png" width="860">
  </picture>
</p>

### And more
- Outfits drawn to fit each bot's head: party hats, crowns, wizard hats, headphones, glasses.
- Teams where a lead bot hands out the work, and a council that votes on answers.
- Tools: files, web search, scheduled jobs, MCP servers and a code sandbox.
- A backup model that steps in when your main one is slow.
- Its own themed title bar with your bots bouncing in it.
- English and Arabic, light and dark.

## Building the exe

```powershell
pip install pyinstaller pywebview
pip install e2b-desktop   # optional: the bots' cloud desktop
pyinstaller --onefile --windowed --name "Peep Bot" --icon peepbot.ico --add-data "index.html;." --add-data "catalog.json;." --hidden-import society --hidden-import desktop --collect-all e2b --collect-all e2b_desktop app.py
```

The exe lands in `dist/`. When packaged, your data lives in `%LOCALAPPDATA%\Peep Bot`.

## Project layout

| File | What it does |
| --- | --- |
| `app.py` | The local server, model calls, rooms, teams, Peepland events and the window |
| `index.html` | The whole interface |
| `society.py` | Peepland's state: offices, laws, unrest, gossip, memories, disasters, the town grid |
| `tools.py`, `sandbox.py` | Tools the bots can use |
| `desktop.py` | The bots' cloud desktop (E2B) |
| `agents.py`, `mind.py`, `library.py` | Bots, memory and the skills library |
| `scheduler.py` | Scheduled jobs |
| `mcp_client.py` | MCP server support |
| `catalog.json` | Providers, skills and starters |

## License

[MIT](LICENSE).

Peep Bot is an independent project. It is not made by or affiliated with xAI, Grok or any model provider.
