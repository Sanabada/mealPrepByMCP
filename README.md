# 🍽️ Meals MCP Server (TheMealDB) — Claude Desktop Tools

A local **Model Context Protocol (MCP)** server written in **Python** that exposes recipe tools backed by the public **TheMealDB API**. Once configured, **Claude Desktop** can call these tools from natural-language prompts to search meals, filter by ingredient, fetch full details, or get a random recipe.

---

## ✨ What this project does

This MCP server (named **`meals`**) provides tools that Claude can call:

- **`search_meals_by_name(query, limit=5)`**  
  Search meals by name and return objects with: `{ id, name, area, category, thumb }`.

- **`meals_by_ingredient(ingredient, limit=12)`**  
  Filter meals by main ingredient and return objects with: `{ id, name, thumb }`.

- **`meal_details(id)`**  
  Fetch full meal details and return:  
  `{ id, name, category, area, instructions, image, source, youtube, ingredients: [{ name, measure }] }`

- **`random_meal()`**  
  Get one random meal (same output shape as `meal_details`).

**API base:** `https://www.themealdb.com/api/json/v1/1/`  
**TheMealDB test key:** `1` (sufficient for education/dev use)

---

## 🧱 Requirements

- Python 3.10+ (recommended)
- `mcp[cli]`
- `httpx`
- Optional: `uv` (recommended for easier Claude Desktop install)

---

## ⚙️ Setup

### 1) Create & activate a virtual environment

**macOS / Linux**
~~~bash
python3 -m venv .venv
source .venv/bin/activate
~~~

**Windows (PowerShell)**
~~~powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
~~~

### 2) Install dependencies
~~~bash
pip install "mcp[cli]" httpx
~~~

### 3) (Optional) Install `uv`

**macOS (Homebrew)**
~~~bash
brew install uv
~~~

**Windows (PowerShell)**
~~~powershell
pip install uv
~~~

Verify:
~~~bash
uv --version
~~~

---

## 🧪 Run & debug with MCP Inspector (dev mode)

This launches the MCP Inspector UI in your browser:
~~~bash
mcp dev meals_server.py
~~~

In the Inspector:
1. Transport: **STDIO**
2. Command: your python (or venv python path)
3. Args: absolute path to `meals_server.py`
4. Click **Connect**
5. Run tool tests with these inputs:

**search_meals_by_name**
~~~json
{"query":"Arrabiata","limit":3}
~~~

**meals_by_ingredient**
~~~json
{"ingredient":"chicken","limit":5}
~~~

**meal_details**
~~~json
{"id":52772}
~~~

**random_meal**
~~~json
{}
~~~

**Important STDIO rule:** do **not** print to stdout (it breaks JSON-RPC). Use logging to stderr only.

---

## 🔌 Connect to Claude Desktop (MCP tools inside Claude)

You have two options:

### Option A (recommended): Install using `uv`
From your project folder:
~~~bash
uv run mcp install meals_server.py --name meals
~~~

Then:
1. Quit Claude Desktop completely (Cmd+Q / fully exit)
2. Reopen Claude Desktop
3. Start a **New chat**
4. Click the **+** button in the input → **Connectors**
5. Enable **meals** (toggle ON)
6. (Recommended) Set Tool access to **Always available**

### Option B: Manual config (claude_desktop_config.json)

**macOS path**
~~~text
~/Library/Application Support/Claude/claude_desktop_config.json
~~~

**Windows path**
~~~text
%APPDATA%\Claude\claude_desktop_config.json
~~~

Example config (replace the path with your absolute path):
~~~json
{
  "mcpServers": {
    "meals": {
      "command": "python",
      "args": ["ABSOLUTE_PATH_TO/meals_server.py"]
    }
  }
}
~~~

Restart Claude Desktop after saving.

---

## ✅ Prompts to try in Claude Desktop

Use these prompts to trigger each tool:

1) Search by name:
> Find 3 pasta recipes by name and show short summaries with images.

2) Filter by ingredient:
> List meals that use chicken as a main ingredient; include meal IDs so I can ask for details.

3) Details drill-down:
> Show full details for meal id 52772.

4) Random:
> Give me one random meal with ingredients and measures.

If Claude doesn’t call tools automatically, force it:
> Use the **meals connector** to show full details for meal id 52772.

---



## 🧩 Project structure

~~~text
.
├── meals_server.py
└── README.md
~~~

---

## 🛠️ Troubleshooting

### Claude Desktop doesn’t show `meals`
- Fully quit Claude Desktop and reopen (closing the window is not enough)
- Confirm your config exists in the correct path (see above)
- Check logs (macOS):
~~~bash
tail -n 200 ~/Library/Logs/Claude/mcp*.log
~~~

### Inspector validation error for `meal_details`
Make sure you pass the schema once:
~~~json
{"id":52772}
~~~
Do **not** double-wrap:
~~~json
{"id":{"id":52772}}
~~~

### `mcp dev` keeps opening a browser
That’s expected. `mcp dev` runs the Inspector (debug mode).
To run without the Inspector:
~~~bash
mcp run meals_server.py
~~~
or:
~~~bash
python meals_server.py
~~~

---

## 🙏 Acknowledgements

- TheMealDB API: https://www.themealdb.com/api.php
- Model Context Protocol (MCP)

---

## 📄 License

For coursework/demo use. Add a license if publishing publicly.
