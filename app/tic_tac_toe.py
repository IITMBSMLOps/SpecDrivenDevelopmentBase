"""Core game engine logic, AI player, thread-safe persistence, and API router for Tic Tac Toe."""

from __future__ import annotations

import json
import os
import threading
import time
import uuid
from typing import List, Optional, Literal, Dict
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

# File-based persistence configuration
STATS_FILE_PATH = os.path.join(os.path.dirname(__file__), "tic_tac_toe_stats.json")
stats_lock = threading.Lock()

WINNING_COMBOS = [
    (0, 1, 2), (3, 4, 5), (6, 7, 8),  # Rows
    (0, 3, 6), (1, 4, 7), (2, 5, 8),  # Columns
    (0, 4, 8), (2, 4, 6)              # Diagonals
]

def load_stats() -> Dict:
    """Load statistics from the JSON file. Initialize if file does not exist."""
    with stats_lock:
        if not os.path.exists(STATS_FILE_PATH):
            default_stats = {
                "total_games": 0,
                "wins_x": 0,
                "wins_o": 0,
                "draws": 0,
                "recent_games": []
            }
            try:
                os.makedirs(os.path.dirname(STATS_FILE_PATH), exist_ok=True)
                with open(STATS_FILE_PATH, "w") as f:
                    json.dump(default_stats, f, indent=2)
            except Exception:
                pass
            return default_stats
            
        try:
            with open(STATS_FILE_PATH, "r") as f:
                return json.load(f)
        except Exception:
            return {
                "total_games": 0,
                "wins_x": 0,
                "wins_o": 0,
                "draws": 0,
                "recent_games": []
            }

def save_stats(stats: Dict) -> None:
    """Save statistics to the JSON file in a thread-safe manner."""
    with stats_lock:
        try:
            os.makedirs(os.path.dirname(STATS_FILE_PATH), exist_ok=True)
            with open(STATS_FILE_PATH, "w") as f:
                json.dump(stats, f, indent=2)
        except Exception:
            pass

def record_game_completion(status: Literal["won_x", "won_o", "draw"], opponent_type: Literal["ai", "human"]) -> None:
    """Update statistics with the outcome of a completed game."""
    stats = load_stats()
    stats["total_games"] += 1
    if status == "won_x":
        stats["wins_x"] += 1
    elif status == "won_o":
        stats["wins_o"] += 1
    elif status == "draw":
        stats["draws"] += 1

    new_record = {
        "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
        "status": status,
        "opponent_type": opponent_type
    }
    stats["recent_games"] = [new_record] + stats["recent_games"]
    stats["recent_games"] = stats["recent_games"][:10]
    
    save_stats(stats)

def check_winner(board: List[str]) -> Optional[str]:
    """Return the winning symbol ('X' or 'O') if a player has three in a row, else None."""
    for combo in WINNING_COMBOS:
        if board[combo[0]] == board[combo[1]] == board[combo[2]] != "":
            return board[combo[0]]
    return None

def is_board_full(board: List[str]) -> bool:
    """Return True if there are no empty spots left on the board."""
    return all(cell != "" for cell in board)

def get_game_status(board: List[str]) -> Literal["progress", "draw", "won_x", "won_o"]:
    """Determine the current status of the game board."""
    winner = check_winner(board)
    if winner == "X":
        return "won_x"
    elif winner == "O":
        return "won_o"
    elif is_board_full(board):
        return "draw"
    else:
        return "progress"

def get_best_move(board: List[str], ai_player: Literal["X", "O"] = "O") -> int:
    """Calculate the mathematically optimal move for the AI using the Minimax algorithm."""
    opponent = "X" if ai_player == "O" else "O"

    def minimax(temp_board: List[str], depth: int, is_maximizing: bool) -> int:
        status = get_game_status(temp_board)
        if status == f"won_{ai_player.lower()}":
            return 10 - depth
        elif status == f"won_{opponent.lower()}":
            return depth - 10
        elif status == "draw":
            return 0

        if is_maximizing:
            best_score = -1000
            for i in range(9):
                if temp_board[i] == "":
                    temp_board[i] = ai_player
                    score = minimax(temp_board, depth + 1, False)
                    temp_board[i] = ""
                    best_score = max(best_score, score)
            return best_score
        else:
            best_score = 1000
            for i in range(9):
                if temp_board[i] == "":
                    temp_board[i] = opponent
                    score = minimax(temp_board, depth + 1, True)
                    temp_board[i] = ""
                    best_score = min(best_score, score)
            return best_score

    best_score = -1000
    best_move = -1
    
    empty_cells = [i for i, cell in enumerate(board) if cell == ""]
    if len(empty_cells) == 9:
        return 4  # Take center

    for i in range(9):
        if board[i] == "":
            board[i] = ai_player
            score = minimax(board, 0, False)
            board[i] = ""
            if score > best_score:
                best_score = score
                best_move = i

    if best_move == -1 and empty_cells:
        return empty_cells[0]

    return best_move

class TicTacToeGame:
    """Class tracking the game session state."""
    
    def __init__(self, opponent_type: Literal["ai", "human"]):
        self.game_id = str(uuid.uuid4())
        self.board: List[str] = [""] * 9
        self.current_player: Literal["X", "O"] = "X"
        self.status: Literal["progress", "draw", "won_x", "won_o"] = "progress"
        self.opponent_type: Literal["ai", "human"] = opponent_type
        self.last_activity = time.time()

    def make_move(self, cell_index: int, player: Literal["X", "O"]) -> bool:
        """Apply a player's move to the board.
        
        Returns:
            True if move is valid and applied, False otherwise.
        """
        if self.status != "progress":
            return False
        if not (0 <= cell_index < 9):
            return False
        if self.board[cell_index] != "":
            return False
        if self.current_player != player:
            return False

        # Apply player's move
        self.board[cell_index] = player
        self.status = get_game_status(self.board)
        self.last_activity = time.time()

        if self.status in ("won_x", "won_o", "draw"):
            record_game_completion(self.status, self.opponent_type)
            return True

        # Toggle player
        self.current_player = "O" if player == "X" else "X"
        
        # If next player is AI, automatically make the move
        if self.opponent_type == "ai" and self.current_player == "O":
            ai_move = get_best_move(self.board, "O")
            self.board[ai_move] = "O"
            self.status = get_game_status(self.board)
            self.last_activity = time.time()
            
            if self.status in ("won_x", "won_o", "draw"):
                record_game_completion(self.status, self.opponent_type)
                return True
                
            self.current_player = "X"

        return True

    def to_dict(self) -> Dict:
        """Serialize game state to dict."""
        return {
            "game_id": self.game_id,
            "board": self.board,
            "current_player": self.current_player,
            "status": self.status,
            "opponent_type": self.opponent_type
        }


# ==================== FastAPI Routing & API ====================

# In-memory store for active games
active_games: Dict[str, TicTacToeGame] = {}

def clean_inactive_games():
    """Remove active game sessions that have been inactive for more than 30 minutes."""
    now = time.time()
    inactive_ids = [
        gid for gid, game in active_games.items()
        if now - game.last_activity > 1800
    ]
    for gid in inactive_ids:
        del active_games[gid]

router = APIRouter(prefix="/api/tic-tac-toe", tags=["Tic Tac Toe"])

class CreateGameRequest(BaseModel):
    opponent_type: Literal["ai", "human"] = Field(..., description="Type of opponent: 'ai' or 'human'")

class MakeMoveRequest(BaseModel):
    cell_index: int = Field(..., ge=0, le=8, description="Cell index to place move (0-8)")
    player: Literal["X", "O"] = Field(..., description="Player mark 'X' or 'O'")

@router.post("/games")
def create_game(req: CreateGameRequest):
    """Start a new game session."""
    clean_inactive_games()
    game = TicTacToeGame(opponent_type=req.opponent_type)
    active_games[game.game_id] = game
    return game.to_dict()

@router.post("/games/{game_id}/move")
def make_move(game_id: str, req: MakeMoveRequest):
    """Place a mark on the game board."""
    if game_id not in active_games:
        raise HTTPException(status_code=404, detail="Game session not found")
        
    game = active_games[game_id]
    
    if req.cell_index < 0 or req.cell_index > 8:
        raise HTTPException(status_code=400, detail="Invalid cell index")
        
    if game.board[req.cell_index] != "":
        raise HTTPException(status_code=400, detail="Cell is already occupied")
        
    if game.status != "progress":
        raise HTTPException(status_code=400, detail="Game is already finished")
        
    if game.current_player != req.player:
        raise HTTPException(status_code=400, detail="It is not this player's turn")
        
    success = game.make_move(req.cell_index, req.player)
    if not success:
        raise HTTPException(status_code=400, detail="Invalid move details")
        
    return game.to_dict()

@router.get("/stats")
def get_statistics():
    """Retrieve cumulative statistics of all completed games and recent logs."""
    return load_stats()
