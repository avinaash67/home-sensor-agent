# Home Sensor Agent

An AI agent that answers questions about home sensor data, such as
*"What is the temperature in the living room?"* or *"Was there any motion in the last hour?"*

It reads simulated temperature, humidity and motion sensors, stores the readings in SQLite,
and lets an LLM (Google Gemini) answer questions by calling Python functions as **tools**.
The agent loop is written by hand, without an agent framework, to show how tool calling works under the hood.

> Status: work in progress. Sensors, storage, collector and the agent work.
> Next: chat with memory, cleanup, tests.

## How it works

![How a sensor reading travels through the project](docs/how-it-works.gif)

The collector and the agent are **separate processes**. They share only the database file,
so either one can be changed or restarted without touching the other.

### The agent loop

Gemini never runs code itself. It only *requests* a tool, and the Python code runs it
and sends the result back.

```mermaid
%%{init: {'theme': 'base', 'themeVariables': {'actorBkg': '#154C8C', 'actorBorder': '#0C3260', 'actorTextColor': '#FFFFFF', 'actorLineColor': '#8A94A3', 'sequenceNumberColor': '#FFFFFF'}}}%%
sequenceDiagram
  autonumber
  participant U as You
  participant P as Python code
  participant G as Gemini (LLM)
  participant D as Database
  U->>P: "What's the temperature?"
  P->>G: question + list of tools
  G-->>P: "please run get_current_value"
  P->>D: run the query
  D-->>P: 22.46 °C
  P->>G: conversation + result
  G-->>P: "It is 22.46 °C"
  P-->>U: answer
```

## Project structure

| File | Job |
|---|---|
| `config.py` | Loads the API key from `.env` and fails fast if it is missing |
| `sensors.py` | `Reading` dataclass, abstract `Sensor` base class, temperature / humidity / motion sensors |
| `storage.py` | Creates the SQLite table and saves readings |
| `collector.py` | Main loop: reads every sensor every 5 seconds |
| `queries.py` | Read-only query functions used by the agent |
| `agent.py` | Agent using the SDK's automatic tool calling (handles multiple rounds of tools) |
| `agent_manual.py` | Learning version: one round of tool calling written by hand |

## Setup

Requires Python 3.12+.

```bash
git clone https://github.com/avinaash67/home-sensor-agent.git
cd home-sensor-agent
python -m venv .venv
source .venv/Scripts/activate      # Windows (Git Bash)
# source .venv/bin/activate        # Linux / Raspberry Pi
python -m pip install -r requirements.txt
```

Create a `.env` file (see `.env.example`) with your own key from
[Google AI Studio](https://aistudio.google.com):

```
GEMINI_API_KEY=your_key_here
```

## Run

Terminal 1, start collecting data:

```bash
python collector.py
```

Terminal 2, ask the agent:

```bash
python agent_manual.py
```

Example output:

```
user: What is the current temperature in the living room?
model: [requests get_current_value({'sensor': 'living_room_temp'})]
tool: [result of get_current_value: {'value': 22.46, 'unit': '°C', ...}]

The current temperature in the living room is 22.46°C.
```

## Roadmap

- [x] Simulated sensors, SQLite storage, collector
- [x] Agent with tools (automatic, plus one round written by hand)
- [x] Multi-round tool calling (handled by the SDK in `agent.py`)
- [ ] Terminal chat with conversation memory
- [ ] Cleanup: one clean `agent.py`
- [ ] Tests with pytest, including a mocked LLM
- [ ] Optional: terminal dashboard with [Textual](https://textual.textualize.io)