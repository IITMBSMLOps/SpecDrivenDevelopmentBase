// Premium Tic-Tac-Toe Interactive Logic & API Integration

document.addEventListener("DOMContentLoaded", () => {
    // Game State
    let gameId = null;
    let board = Array(9).fill("");
    let currentPlayer = "X";
    let gameStatus = "progress";
    let opponentType = "ai"; // 'ai' or 'human'
    let isWaitingForAI = false;

    // DOM Elements
    const cells = document.querySelectorAll(".cell");
    const turnIndicator = document.getElementById("turn-indicator");
    const turnIndicatorBar = document.querySelector(".turn-indicator-bar");
    const modeAiBtn = document.getElementById("mode-ai");
    const modeHumanBtn = document.getElementById("mode-human");
    const gameOverOverlay = document.getElementById("game-over-overlay");
    const gameResultTitle = document.getElementById("game-result-title");
    const gameResultDesc = document.getElementById("game-result-desc");
    const restartBtn = document.getElementById("btn-restart");
    
    // Stats Elements
    const statWinsX = document.getElementById("stat-wins-x");
    const statWinsO = document.getElementById("stat-wins-o");
    const statDraws = document.getElementById("stat-draws");
    const historyList = document.getElementById("history-list");

    // Winning Combinations for Highlighting
    const WINNING_COMBOS = [
        [0, 1, 2], [3, 4, 5], [6, 7, 8],  // Rows
        [0, 3, 6], [1, 4, 7], [2, 5, 8],  // Columns
        [0, 4, 8], [2, 4, 6]              // Diagonals
    ];

    // Initialize Game
    init();

    async function init() {
        setupEventListeners();
        await fetchStats();
        await startNewGame();
    }

    function setupEventListeners() {
        // Mode Selector clicks
        modeAiBtn.addEventListener("click", () => switchMode("ai"));
        modeHumanBtn.addEventListener("click", () => switchMode("human"));

        // Cell clicks
        cells.forEach(cell => {
            cell.addEventListener("click", () => {
                const index = parseInt(cell.getAttribute("data-index"), 10);
                handleCellClick(index);
            });
        });

        // Restart button click
        restartBtn.addEventListener("click", async () => {
            await startNewGame();
        });
    }

    // Switch Opponent Mode
    async function switchMode(mode) {
        if (opponentType === mode || isWaitingForAI) return;
        
        opponentType = mode;
        if (mode === "ai") {
            modeAiBtn.classList.add("active");
            modeHumanBtn.classList.remove("active");
        } else {
            modeHumanBtn.classList.add("active");
            modeAiBtn.classList.remove("active");
        }

        await startNewGame();
    }

    // Start New Game Session
    async function startNewGame() {
        try {
            const response = await fetch("/api/tic-tac-toe/games", {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify({ opponent_type: opponentType })
            });

            if (!response.ok) throw new Error("Failed to start game session");
            
            const data = await response.json();
            gameId = data.game_id;
            board = data.board;
            currentPlayer = data.current_player;
            gameStatus = data.status;
            isWaitingForAI = false;

            // Reset Board UI
            cells.forEach(cell => {
                cell.className = "cell"; // remove marks & highlight classes
            });

            // Hide overlay with transitions
            gameOverOverlay.classList.add("hidden");
            
            updateTurnIndicator();
        } catch (error) {
            console.error("Error starting game:", error);
        }
    }

    // Handle Cell Selection
    async function handleCellClick(index) {
        // Prevent click if game finished, waiting for AI, or cell is occupied
        if (gameStatus !== "progress" || isWaitingForAI) return;

        const cell = document.getElementById(`cell-${index}`);
        if (board[index] !== "") {
            // Shake cell to indicate invalid move
            cell.classList.add("invalid-shake");
            setTimeout(() => cell.classList.remove("invalid-shake"), 350);
            return;
        }

        // Optimistic UI update: draw player's mark instantly
        board[index] = currentPlayer;
        cell.classList.add(currentPlayer === "X" ? "x-mark" : "o-mark");

        // If playing against AI, simulate a thinking delay
        if (opponentType === "ai") {
            isWaitingForAI = true;
            turnIndicator.className = "turn-indicator o-turn";
            turnIndicator.innerHTML = `<span class="indicator-mark">O</span><span class="indicator-text">AI is thinking...</span>`;
            
            try {
                const response = await fetch(`/api/tic-tac-toe/games/${gameId}/move`, {
                    method: "POST",
                    headers: {
                        "Content-Type": "application/json"
                    },
                    body: JSON.stringify({
                        cell_index: index,
                        player: currentPlayer
                    })
                });

                if (!response.ok) {
                    // Rollback optimistic update on error
                    board[index] = "";
                    cell.className = "cell";
                    isWaitingForAI = false;
                    updateTurnIndicator();
                    return;
                }

                const data = await response.json();
                
                // Pause for 450ms for a premium simulated delay
                await sleep(450);

                board = data.board;
                currentPlayer = data.current_player;
                gameStatus = data.status;
                isWaitingForAI = false;

                // Sync and render the complete board state (including AI's move)
                renderBoard();

                if (gameStatus !== "progress") {
                    handleGameEnd();
                } else {
                    updateTurnIndicator();
                }
            } catch (error) {
                console.error("Error making move:", error);
                isWaitingForAI = false;
                updateTurnIndicator();
            }
        } else {
            // Local multiplayer: Pass & Play
            try {
                const response = await fetch(`/api/tic-tac-toe/games/${gameId}/move`, {
                    method: "POST",
                    headers: {
                        "Content-Type": "application/json"
                    },
                    body: JSON.stringify({
                        cell_index: index,
                        player: currentPlayer
                    })
                });

                if (!response.ok) return;

                const data = await response.json();
                board = data.board;
                currentPlayer = data.current_player;
                gameStatus = data.status;

                renderBoard();

                if (gameStatus !== "progress") {
                    handleGameEnd();
                } else {
                    updateTurnIndicator();
                }
            } catch (error) {
                console.error("Error making move:", error);
            }
        }
    }

    // Synchronize UI Board with board state
    function renderBoard() {
        board.forEach((mark, index) => {
            const cell = document.getElementById(`cell-${index}`);
            cell.className = "cell";
            if (mark === "X") {
                cell.classList.add("x-mark");
            } else if (mark === "O") {
                cell.classList.add("o-mark");
            }
        });
    }

    // Update Player Turn Indicator
    function updateTurnIndicator() {
        if (gameStatus !== "progress") return;

        turnIndicator.className = `turn-indicator ${currentPlayer.toLowerCase()}-turn`;
        
        let label = "Your Turn";
        if (opponentType === "human") {
            label = `${currentPlayer}'s Turn`;
        }
        
        turnIndicator.innerHTML = `
            <span class="indicator-mark">${currentPlayer}</span>
            <span class="indicator-text">${label}</span>
        `;
    }

    // Handle game outcomes (Win/Draw)
    async function handleGameEnd() {
        await fetchStats();

        // Find winning combo if not a draw
        if (gameStatus === "won_x" || gameStatus === "won_o") {
            const winner = gameStatus === "won_x" ? "X" : "O";
            const winningCombo = getWinningCombo();
            
            if (winningCombo) {
                winningCombo.forEach(idx => {
                    const cell = document.getElementById(`cell-${idx}`);
                    cell.classList.add("winning-cell");
                });
            }

            // Set overlay details
            gameResultTitle.textContent = `Player ${winner} Wins!`;
            gameResultTitle.style.color = winner === "X" ? "var(--color-x)" : "var(--color-o)";
            
            if (opponentType === "ai") {
                gameResultDesc.textContent = winner === "X" 
                    ? "Spectacular! You beat the unbeatable AI opponent." 
                    : "The Minimax AI calculations remain undefeated.";
            } else {
                gameResultDesc.textContent = "A brilliant pass-and-play victory!";
            }
        } else {
            // Draw
            gameResultTitle.textContent = "It's a Draw!";
            gameResultTitle.style.color = "var(--color-draw)";
            gameResultDesc.textContent = "Perfect defensive moves from both players.";
        }

        // Show overlay with transition
        setTimeout(() => {
            gameOverOverlay.classList.remove("hidden");
        }, 800);
    }

    // Find the winning combination indices on the current board
    function getWinningCombo() {
        for (let combo of WINNING_COMBOS) {
            const [a, b, c] = combo;
            if (board[a] && board[a] === board[b] && board[a] === board[c]) {
                return combo;
            }
        }
        return null;
    }

    // Fetch and Update Statistics dashboard
    async function fetchStats() {
        try {
            const response = await fetch("/api/tic-tac-toe/stats");
            if (!response.ok) throw new Error("Failed to fetch statistics");

            const stats = await response.json();
            
            // Animate number updates
            animateCounter(statWinsX, stats.wins_x);
            animateCounter(statWinsO, stats.wins_o);
            animateCounter(statDraws, stats.draws);

            // Render Recent Games List
            if (stats.recent_games.length === 0) {
                historyList.innerHTML = `<div class="empty-state">No games played yet</div>`;
                return;
            }

            historyList.innerHTML = stats.recent_games.map(game => {
                let statusText = "Draw";
                let statusClass = "draw";
                
                if (game.status === "won_x") {
                    statusText = "Win X";
                    statusClass = "win-x";
                } else if (game.status === "won_o") {
                    statusText = "Win O";
                    statusClass = "win-o";
                }

                const modeLabel = game.opponent_type === "ai" ? "vs AI" : "Pass & Play";

                return `
                    <div class="history-item">
                        <span class="history-result ${statusClass}">${statusText}</span>
                        <div class="history-details">
                            <span class="history-mode">${modeLabel}</span>
                            <span class="history-time">${game.timestamp}</span>
                        </div>
                    </div>
                `;
            }).join("");
        } catch (error) {
            console.error("Error fetching stats:", error);
        }
    }

    // Helper: Animate numeric counters
    function animateCounter(element, targetValue) {
        const startValue = parseInt(element.textContent, 10) || 0;
        if (startValue === targetValue) return;

        const duration = 400; // ms
        const startTime = performance.now();

        function update(currentTime) {
            const elapsed = currentTime - startTime;
            const progress = Math.min(elapsed / duration, 1);
            
            // Ease out quad formula
            const easeProgress = progress * (2 - progress);
            const currentValue = Math.floor(startValue + (targetValue - startValue) * easeProgress);
            
            element.textContent = currentValue;

            if (progress < 1) {
                requestAnimationFrame(update);
            } else {
                element.textContent = targetValue;
            }
        }

        requestAnimationFrame(update);
    }

    // Helper: Sleep function
    function sleep(ms) {
        return new Promise(resolve => setTimeout(resolve, ms));
    }
});
