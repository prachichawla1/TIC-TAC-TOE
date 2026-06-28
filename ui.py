import math
import random
import time
import streamlit as streamlit

# ─── Game Helpers ─────────────────────────────────────────────────────────────
EMPTY = " "
HUMAN = "X"
AI = "O"


def available_moves(board):
    return [i for i, c in enumerate(board) if c == EMPTY]


def check_winner(board):
    wins = [
        (0, 1, 2),
        (3, 4, 5),
        (6, 7, 8),  # rows
        (0, 3, 6),
        (1, 4, 7),
        (2, 5, 8),  # cols
        (0, 4, 8),
        (2, 4, 6),  # diags
    ]
    for a, b, c in wins:
        if board[a] == board[b] == board[c] != EMPTY:
            return board[a], (a, b, c)
    return None, None


# ─── Minimax with Alpha-Beta Pruning ─────────────────────────────────────────
def minimax(board, depth, alpha, beta, is_maximising):
    winner, _ = check_winner(board)
    if winner == AI:
        return 10 - depth
    if winner == HUMAN:
        return depth - 10
    if not available_moves(board):
        return 0

    if is_maximising:
        best = -math.inf
        for move in available_moves(board):
            board[move] = AI
            score = minimax(board, depth + 1, alpha, beta, False)
            board[move] = EMPTY
            best = max(best, score)
            alpha = max(alpha, best)
            if beta <= alpha:
                break
        return best
    else:
        best = math.inf
        for move in available_moves(board):
            board[move] = HUMAN
            score = minimax(board, depth + 1, alpha, beta, True)
            board[move] = EMPTY
            best = min(best, score)
            beta = min(beta, best)
            if beta <= alpha:
                break
        return best


def best_ai_move(board):
    best_score = -math.inf
    best_move = None
    for move in available_moves(board):
        board[move] = AI
        score = minimax(board, 0, -math.inf, math.inf, False)
        board[move] = EMPTY
        if score > best_score:
            best_score = score
            best_move = move
    return best_move


# ─── Streamlit App & State Management ─────────────────────────────────────────
import streamlit as st

st.set_page_config(page_title="Tic-Tac-Toe AI", page_icon="🤖", layout="centered")

# Initialize persistent session states
if "board" not in st.session_state:
    st.session_state.board = [EMPTY] * 9
if "scores" not in st.session_state:
    st.session_state.scores = {"human": 0, "ai": 0, "draws": 0}
if "current_player" not in st.session_state:
    st.session_state.current_player = None
if "game_over" not in st.session_state:
    st.session_state.game_over = False
if "winner" not in st.session_state:
    st.session_state.winner = None
if "winning_cells" not in st.session_state:
    st.session_state.winning_cells = None


def reset_game(starting_player):
    st.session_state.board = [EMPTY] * 9
    st.session_state.game_over = False
    st.session_state.winner = None
    st.session_state.winning_cells = None

    if starting_player == "Random":
        st.session_state.current_player = random.choice([HUMAN, AI])
    else:
        st.session_state.current_player = (
            HUMAN if starting_player == "You (X)" else AI
        )


# ─── UI Header & Sidebar ──────────────────────────────────────────────────────
st.title("🤖 Tic-Tac-Toe AI")
st.write("Challenge the unbeatable Minimax algorithm with Alpha-Beta pruning!")

with st.sidebar:
    st.header("Game Settings")
    first_player = st.selectbox(
        "Who goes first?", ["You (X)", "AI (O)", "Random"], index=0
    )

    if st.button("New Game / Reset", use_container_width=True):
        reset_game(first_player)
        st.rerun()

    st.markdown("---")
    st.header("Scoreboard")
    st.metric(label="👤 You (X)", value=st.session_state.scores["human"])
    st.metric(label="🤖 AI (O)", value=st.session_state.scores["ai"])
    st.metric(label="🤝 Draws", value=st.session_state.scores["draws"])

# Safety check if game hasn't started yet
if st.session_state.current_player is None:
    reset_game(first_player)

# ─── Game Logic Interception (AI Turn) ────────────────────────────────────────
winner, winning_cells = check_winner(st.session_state.board)

if not winner and not available_moves(st.session_state.board):
    if not st.session_state.game_over:
        st.session_state.scores["draws"] += 1
        st.session_state.game_over = True
elif winner and not st.session_state.game_over:
    st.session_state.winner = winner
    st.session_state.winning_cells = winning_cells
    st.session_state.game_over = True
    if winner == HUMAN:
        st.session_state.scores["human"] += 1
    else:
        st.session_state.scores["ai"] += 1

# Trigger AI Move if it's AI's turn and game isn't over
if (
    st.session_state.current_player == AI
    and not st.session_state.game_over
    and available_moves(st.session_state.board)
):
    with st.spinner("AI is thinking..."):
        time.sleep(0.3)  # Brief visual break
        ai_move = best_ai_move(st.session_state.board)
        if ai_move is not None:
            st.session_state.board[ai_move] = AI
            st.session_state.current_player = HUMAN
            st.rerun()


# ─── Render Game Grid ─────────────────────────────────────────────────────────
# Custom CSS to eliminate scrollbars and scale the board cleanly
st.markdown(
    """
    <style>
    /* Prevent vertical scrolling on the page from layout paddings */
    .main .block-container {
        padding-top: 2rem !important;
        padding-bottom: 2rem !important;
    }
    
    /* Center the grid and lock its total size down to 360px */
    div[data-testid="stHorizontalBlock"] {
        max-width: 360px !important;
        margin: 0 auto !important;
        gap: 8px !important; /* Tightens space between columns */
    }
    
    /* Style buttons to be smaller squares with no hidden overflow triggers */
    div.stButton > button {
        font-size: 28px !important;
        font-weight: bold !important;
        height: 100px !important; /* Explicit fixed height to stop scroll calculation bugs */
        width: 100% !important;
        margin: 0 !important;
        padding: 0 !important;
        border-radius: 12px !important;
        line-height: 100px !important;
    }

    /* Force row blocks to not add extra bottom margins */
    div[data-testid="stVerticalBlock"] > div {
        margin-bottom: -4px !important;
    }
    </style>
""",
    unsafe_allow_html=True,
)

# Render grid layout (3 rows of 3 columns)
for row in range(3):
    cols = st.columns(3)
    for col in range(3):
        idx = row * 3 + col
        cell_value = st.session_state.board[idx]

        # Formatting labels depending on state
        if st.session_state.winning_cells and idx in st.session_state.winning_cells:
            button_label = "🟩"
        elif cell_value == HUMAN:
            button_label = "❌"
        elif cell_value == AI:
            button_label = "⭕"
        else:
            button_label = " "

        is_disabled = (
            st.session_state.game_over
            or cell_value != EMPTY
            or st.session_state.current_player == AI
        )

        if cols[col].button(
            button_label,
            key=f"btn_{idx}",
            disabled=is_disabled,
            use_container_width=True,
        ):
            st.session_state.board[idx] = HUMAN
            st.session_state.current_player = AI
            st.rerun()

# ─── Status Announcements ────────────────────────────────────────────────────
st.markdown("---")
if st.session_state.game_over:
    if st.session_state.winner == HUMAN:
        st.success("🎉 You win! (Somehow you beat an unbeatable AI...)")
    elif st.session_state.winner == AI:
        st.error("🤖 AI wins! Better luck next time.")
    else:
        st.warning("🤝 It's a draw!")
else:
    if st.session_state.current_player == HUMAN:
        st.info("Your turn! Click an empty square.")
    else:
        st.info("AI is calculating the optimal move...")