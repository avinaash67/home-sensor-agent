# Home Sensor Agent

An AI agent that answers questions about home sensor data, such as
*"What is the temperature in the living room?"* or *"Was there any motion in the last hour?"*

It reads simulated temperature, humidity and motion sensors, stores the readings in SQLite,
and lets an LLM (Google Gemini) answer questions by calling Python functions as **tools**.
The agent loop is written by hand, without an agent framework, to show how tool calling works under the hood.

> Status: work in progress. Sensors, storage, collector and the agent loop work.
> Next: multi-round loop, chat memory, terminal dashboard.

## How it works

```
sensors.py     simulated sensors produce readings
     |
     v
collector.py   reads all sensors every 5 s (fixed-rate loop)
     |
     v
storage.py     saves readings to SQLite (UTC timestamps)
     |
     v
queries.py     read-only queries: latest value, stats, motion events
     |
     v
agent.py       Gemini calls the queries as tools and answers in plain language
```

The collector and the agent are **separate processes**. They share only the database file,
so either one can be changed or restarted without touching the other.

### The agent loop

```
question
   |
   v
Gemini decides: answer directly, or request a tool
   |
   v
our code runs the requested tool (the LLM never runs code itself)
   |
   v
the result is sent back to Gemini with the whole conversation
   |
   v
Gemini writes the final answer
```

## Project structure

| File | Job |
|---|---|
| `config.py` | Loads the API key from `.env` and fails fast if it is missing |
| `sensors.py` | `Reading` dataclass, abstract `Sensor` base class, temperature / humidity / motion sensors |
| `storage.py` | Creates the SQLite table and saves readings |
| `collector.py` | Main loop: reads every sensor every 5 seconds |
| `queries.py` | Read-only query functions used by the agent |
| `agent.py` | Agent using the library's automatic tool calling |
| `agent_manual.py` | Agent with the tool-calling loop written by hand |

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

## Design decisions

- **Hardware abstraction:** every sensor implements the same `read()` interface, so a real
  sensor (e.g. BME280 or a PIR sensor on a Raspberry Pi) can replace a simulated one without changing other code.
- **UTC timestamps:** readings are stored as ISO 8601 text in UTC, which avoids daylight-saving
  ambiguity and keeps text sorting equal to time order.
- **Fixed-rate sampling:** the collector schedules each read from the planned time
  (`next_time += interval`), so sleep jitter does not accumulate.
- **Fallback on server errors:** if a Gemini model is overloaded (HTTP 503), the next model is tried.
  Client errors (4xx) are not retried, because they need a code fix.

## Security

The project applies a few principles from IEC 62443 (security for industrial automation systems):

- **Least privilege:** the agent can only read data. It cannot write to the database or control any device.
- **Allow-listed tools:** the LLM can only request functions listed in the `TOOLS` dict.
- **Untrusted input:** tool arguments from the LLM are treated as untrusted. Unknown sensors or tools
  return a clear error instead of crashing, and all SQL uses parameterized queries to prevent injection.
- **Secrets:** the API key lives only in `.env`, which is excluded from Git.

## Roadmap

- [x] Simulated sensors, SQLite storage, collector
- [x] Agent with tools (automatic and hand-written loop)
- [ ] Multi-round agent loop with a step limit
- [ ] Terminal chat with conversation memory
- [ ] Terminal dashboard with [Textual](https://textual.textualize.io)
- [ ] Tests (pytest) and logging
- [ ] Optional local LLM via LM Studio
- [ ] Deployment on a Raspberry Pi with real sensors