## 1. Backend Core & API Setup

- [x] 1.1 Create the core Tic Tac Toe game logic and the unbeatable Minimax AI opponent in a new module `app/tic_tac_toe.py`.
- [x] 1.2 Implement secure, thread-safe persistence for global game stats and recent history using `app/tic_tac_toe_stats.json`.
- [x] 1.3 Expose the REST API endpoints: `POST /api/tic-tac-toe/games` (create game), `POST /api/tic-tac-toe/games/{game_id}/move` (make a move), and `GET /api/tic-tac-toe/stats` (retrieve stats).
- [x] 1.4 Integrate and mount the new Tic Tac Toe routes inside the main FastAPI app in `app/main.py`.

## 2. Frontend Layout & Premium Styling

- [x] 2.1 Setup the static files directory and create `app/static/index.html` with proper semantic elements, standard tags, and container structures.
- [x] 2.2 Create `app/static/styles.css` using custom HSL colors, dark-mode elements, modern typography (Google Fonts Outfit/Inter), and a responsive 3x3 layout for the board grid.
- [x] 2.3 Implement CSS micro-animations for grid actions: cell fade-in/scale-up for marks (X and O), a subtle shake animation on invalid moves, and a pulsing glow overlay for winning tiles.
- [x] 2.4 Mount the static assets directory inside `app/main.py` so that the app serves the index.html page under `/` or `/tic-tac-toe`.

## 3. Frontend Interactive Logic & API Integration

- [x] 3.1 Write `app/static/app.js` to manage UI elements: board clicks, turn statuses, and toggle selectors for "vs AI" and "Pass & Play" modes.
- [x] 3.2 Integrate fetch requests in JS to bind frontend cell clicks with the backend game move endpoints, supporting automatic AI response delays.
- [x] 3.3 Add dashboard rendering logic in JS to parse and display real-time statistics (wins, losses, draws) and recent game logs returned by the backend.

## 4. Verification & Testing

- [x] 4.1 Perform sanity testing on the new REST API endpoints to ensure correct status checks (won, draw, progress) and validation limits.
- [x] 4.2 Validate the frontend in various screen sizes to verify responsive scaling, beautiful interactions, and overall polished user experience.
