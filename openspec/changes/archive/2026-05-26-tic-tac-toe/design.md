## Context

The current repository contains a FastAPI-based backend application serving a Reports API. The user wishes to add the scaffolding and core implementation for a Tic Tac Toe application.

To accomplish this:
1. We will implement the game logic and REST API endpoints in a new python module `app/tic_tac_toe.py`.
2. We will implement a visually stunning and responsive frontend using pure HTML, Vanilla CSS, and modern Vanilla JS.
3. The frontend will be served statically by FastAPI by mounting a static assets directory.

## Goals / Non-Goals

**Goals:**
- Provide a robust Tic Tac Toe engine that checks for game conditions (wins, draws) correctly and handles player moves.
- Provide a backend AI opponent using the Minimax algorithm so that the AI makes intelligent, competitive decisions in single-player mode.
- Expose clear API endpoints:
  - `POST /api/tic-tac-toe/games` - Create a game session.
  - `POST /api/tic-tac-toe/games/{game_id}/move` - Submit a move and get the updated state (and AI move if playing AI).
  - `GET /api/tic-tac-toe/stats` - Retrieve overall statistics and last 10 games.
- Build a premium single-page web app (SPA) frontend served at the root `/` or `/tic-tac-toe/` using high-fidelity dark-mode HSL styling, responsive flex/grid layouts, smooth animations, and win/draw interactive overlays.
- Persist game history and statistics to a local JSON file (`tic_tac_toe_stats.json`) so they survive server restarts.

**Non-Goals:**
- Real-time multiplayer over WebSockets (local turn-based "Pass & Play" and Single Player vs AI are sufficient).
- User accounts, authentication, or individual profile tracking.
- Heavy modern frontend frameworks (e.g. React/Next.js), since standard HTML/JS/CSS can achieve high visual fidelity without build steps.

## Decisions

### Decision 1: AI Player Strategy
- **Choice:** Minimax Algorithm.
- **Rationale:** Tic Tac Toe has an extremely small state space (maximum 9! = 362,880 states, but heavily pruned by win conditions and symmetry). The Minimax algorithm can compute the mathematically optimal move in under 2 milliseconds, creating an unbeatable or highly competent AI opponent.
- **Alternative Considered:** Random / Heuristic AI. While simpler to write, it offers a poor user experience, making it trivial for the user to win every time.

### Decision 2: Frontend Architecture & Technology
- **Choice:** Single HTML index file, modular Vanilla JS, and Vanilla CSS served statically.
- **Rationale:** Keeping the frontend lightweight, direct, and zero-build. Vanilla CSS enables rich customization, custom HSL variable themes (dark mode), fluid grid animations, and transitions without the bloat of external npm packages.
- **Alternative Considered:** Vite + React. Adds substantial build pipelines, `node_modules`, and setup overhead for what is essentially a single-view interactive dashboard.

### Decision 3: Persistence for Statistics
- **Choice:** File-based JSON storage (`data/tic_tac_toe_stats.json`) with in-memory cache and locking.
- **Rationale:** Simple to implement, inspect, and maintain. Since statistics are basic (wins, losses, draws, and last 10 games), a JSON file is perfectly suited and avoids the overhead of SQLAlchemy or a SQLite database setup.
- **Alternative Considered:** SQLite database. While robust, it is unnecessary for storing single-record global statistics and a small array of recent game logs.

## Risks / Trade-offs

- **[Risk] Multiple simultaneous game sessions bloating memory:** Since we support session-based games on the backend, storing too many active games in memory could cause a leak.
  - *Mitigation:* We will implement an in-memory game registry with automatic expiration (e.g., discarding game sessions older than 30 minutes).
- **[Risk] Concurrent file writes to the JSON stats file:**
  - *Mitigation:* We will use a standard threading Lock (`threading.Lock`) in the Python backend to synchronize reads and writes to the JSON file, ensuring data integrity.
