# tic-tac-toe-api Specification

## Purpose
TBD - created by archiving change tic-tac-toe. Update Purpose after archive.
## Requirements
### Requirement: Create Game
The system SHALL allow players to create a new game specifying whether the opponent is an AI or a local human player.

#### Scenario: Create an AI game
- **WHEN** a user sends `POST /api/tic-tac-toe/games` with `{ "opponent_type": "ai" }`
- **THEN** the system SHALL initialize a new game, return a unique game ID, an empty board represented by 9 empty strings, and set the starting player to `"X"`.

#### Scenario: Create a human game
- **WHEN** a user sends `POST /api/tic-tac-toe/games` with `{ "opponent_type": "human" }`
- **THEN** the system SHALL initialize a new game, return a unique game ID, an empty board, and set the starting player to `"X"`.

### Requirement: Submit a Move
The system SHALL allow players to place their symbol (`X` or `O`) on any unoccupied cell (index 0 to 8) on the active game board, updating the board state accordingly.

#### Scenario: Place a valid move in human mode
- **WHEN** a user sends `POST /api/tic-tac-toe/games/{game_id}/move` with cell `4` and player `"X"` in a two-player game
- **THEN** the system SHALL update the board to show `"X"` at cell index `4`, toggle the active player to `"O"`, set the game status to `"progress"`, and return the updated board state.

#### Scenario: Place a valid move in AI mode
- **WHEN** a user sends `POST /api/tic-tac-toe/games/{game_id}/move` with cell `0` and player `"X"` in an AI game
- **THEN** the system SHALL update the board to show `"X"` at cell index `0`, automatically generate and execute a valid AI move for `"O"`, update the active player back to `"X"`, and return the updated board showing both moves.

#### Scenario: Invalid move on occupied cell
- **WHEN** a user sends `POST /api/tic-tac-toe/games/{game_id}/move` with cell `4` but cell index `4` is already occupied
- **THEN** the system SHALL reject the move with a `400` status code and an appropriate error message indicating that the cell is occupied.

#### Scenario: Move on completed game
- **WHEN** a user sends `POST /api/tic-tac-toe/games/{game_id}/move` on a game that has already ended in a win or a draw
- **THEN** the system SHALL reject the move with a `400` status code and an error message indicating that the game has finished.

### Requirement: Check Game Status
The system SHALL evaluate the board state after every move to determine if a win condition (three in a row horizontally, vertically, or diagonally) or a draw (all 9 cells filled with no winner) has been reached.

#### Scenario: Horizontal win detection
- **WHEN** player `"X"` occupies cells `0`, `1`, and `2`
- **THEN** the system SHALL set the game status to `"won_x"`, mark the game as completed, and record the outcome.

#### Scenario: Draw detection
- **WHEN** all 9 cells are filled and neither `"X"` nor `"O"` has three in a row
- **THEN** the system SHALL set the game status to `"draw"`, mark the game as completed, and record the outcome.

### Requirement: Statistics and History
The system SHALL store and serve cumulative statistics of all completed games (wins, losses, draws) and a list of recent games.

#### Scenario: Fetching statistics
- **WHEN** a user sends `GET /api/tic-tac-toe/stats`
- **THEN** the system SHALL return a summary JSON containing total games played, total `"X"` wins, total `"O"` wins, total draws, and a list of the last 10 completed games with their final outcomes and timestamps.

