"""
Tic-Tac-Toe AI — Minimax with Alpha-Beta Pruning
Human plays X, AI plays O (unbeatable)
"""

import math
import os
import time

# ─── ANSI colours ────────────────────────────────────────────────────────────
RESET  = "\033[0m"
BOLD   = "\033[1m"
DIM    = "\033[2m"
RED    = "\033[91m"
BLUE   = "\033[94m"
CYAN   = "\033[96m"
GREEN  = "\033[92m"
YELLOW = "\033[93m"
WHITE  = "\033[97m"
GRAY   = "\033[90m"
BG_DARK = "\033[48;5;235m"

# ─── Board helpers ────────────────────────────────────────────────────────────
EMPTY = " "
HUMAN = "X"
AI    = "O"

def new_board():
    return [EMPTY] * 9

def available_moves(board):
    return [i for i, c in enumerate(board) if c == EMPTY]

def check_winner(board):
    wins = [
        (0,1,2),(3,4,5),(6,7,8),  # rows
        (0,3,6),(1,4,7),(2,5,8),  # cols
        (0,4,8),(2,4,6),           # diags
    ]
    for a,b,c in wins:
        if board[a] == board[b] == board[c] != EMPTY:
            return board[a], (a,b,c)
    return None, None

def is_terminal(board):
    winner, _ = check_winner(board)
    return winner is not None or not available_moves(board)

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
                break          # ✂ Beta cut-off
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
                break          # ✂ Alpha cut-off
        return best

def best_ai_move(board):
    best_score = -math.inf
    best_move  = None
    for move in available_moves(board):
        board[move] = AI
        score = minimax(board, 0, -math.inf, math.inf, False)
        board[move] = EMPTY
        if score > best_score:
            best_score = score
            best_move  = move
    return best_move

# ─── Display ─────────────────────────────────────────────────────────────────
def cell_str(ch, winning_cells, idx):
    if ch == HUMAN:
        colour = RED if (winning_cells and idx in winning_cells) else RED
        sym = f"{BOLD}{colour} {ch} {RESET}"
    elif ch == AI:
        colour = BLUE if (winning_cells and idx in winning_cells) else BLUE
        sym = f"{BOLD}{colour} {ch} {RESET}"
    else:
        sym = f"{DIM}{GRAY} {idx+1} {RESET}"

    if winning_cells and idx in winning_cells:
        sym = f"{BOLD}{GREEN}{ch}{RESET}"
        sym = f"{BOLD}{GREEN} {ch} {RESET}"
    return sym

def print_board(board, winning_cells=None):
    print()
    divider = f"  {GRAY}───┼───┼───{RESET}"
    for row in range(3):
        cells = [cell_str(board[row*3+col], winning_cells, row*3+col)
                 for col in range(3)]
        print(f"  {cells[0]}{GRAY}│{RESET}{cells[1]}{GRAY}│{RESET}{cells[2]}")
        if row < 2:
            print(divider)
    print()

def clear():
    os.system("cls" if os.name == "nt" else "clear")

def header():
    print(f"\n{BOLD}{CYAN}  ╔══════════════════════╗{RESET}")
    print(f"{BOLD}{CYAN}  ║   TIC-TAC-TOE  AI    ║{RESET}")
    print(f"{BOLD}{CYAN}  ╚══════════════════════╝{RESET}")
    print(f"  {RED}{BOLD}X{RESET} = You   {BLUE}{BOLD}O{RESET} = AI (Minimax + α-β)\n")

def show_legend():
    print(f"  {GRAY}Position reference:{RESET}")
    for row in range(3):
        nums = [f"{GRAY} {row*3+col+1} {RESET}" for col in range(3)]
        print(f"  {nums[0]}{GRAY}│{RESET}{nums[1]}{GRAY}│{RESET}{nums[2]}")
        if row < 2:
            print(f"  {GRAY}───┼───┼───{RESET}")
    print()

# ─── Game loop ────────────────────────────────────────────────────────────────
def choose_first():
    while True:
        print(f"  Who goes first?  {BOLD}[1]{RESET} You (X)   {BOLD}[2]{RESET} AI (O)   {BOLD}[3]{RESET} Random")
        choice = input(f"  {CYAN}> {RESET}").strip()
        if choice == "1": return HUMAN
        if choice == "2": return AI
        if choice == "3":
            import random
            return random.choice([HUMAN, AI])
        print(f"  {YELLOW}Please enter 1, 2, or 3.{RESET}\n")

def human_turn(board):
    while True:
        try:
            raw = input(f"  {RED}Your move {RESET}{GRAY}(1–9): {RESET}").strip()
            pos = int(raw) - 1
            if pos < 0 or pos > 8:
                raise ValueError
            if board[pos] != EMPTY:
                print(f"  {YELLOW}That cell is taken. Try again.{RESET}\n")
                continue
            return pos
        except ValueError:
            print(f"  {YELLOW}Enter a number from 1 to 9.{RESET}\n")

def play():
    scores = {"human": 0, "ai": 0, "draw": 0}

    while True:
        clear()
        header()
        show_legend()
        current_player = choose_first()

        board = new_board()
        winner = None
        winning_cells = None

        while True:
            clear()
            header()
            print_board(board)

            if current_player == HUMAN:
                print(f"  {RED}{BOLD}Your turn (X){RESET}")
                move = human_turn(board)
                board[move] = HUMAN
            else:
                print(f"  {BLUE}{BOLD}AI is thinking…{RESET}")
                time.sleep(0.4)
                move = best_ai_move(board)
                board[move] = AI

            winner, winning_cells = check_winner(board)
            if winner or not available_moves(board):
                break

            current_player = AI if current_player == HUMAN else HUMAN

        # ── Result ──
        clear()
        header()
        print_board(board, winning_cells)

        if winner == HUMAN:
            scores["human"] += 1
            print(f"  {GREEN}{BOLD}🎉  You win!  (Somehow you beat an unbeatable AI…){RESET}\n")
        elif winner == AI:
            scores["ai"] += 1
            print(f"  {BLUE}{BOLD}🤖  AI wins!  Better luck next time.{RESET}\n")
        else:
            scores["draw"] += 1
            print(f"  {YELLOW}{BOLD}🤝  It's a draw!{RESET}\n")

        print(f"  {GRAY}Score — You: {scores['human']}  AI: {scores['ai']}  Draws: {scores['draw']}{RESET}\n")

        again = input(f"  Play again? {BOLD}[y/n]{RESET}: ").strip().lower()
        if again not in ("y", "yes"):
            clear()
            header()
            print(f"  {CYAN}Thanks for playing!{RESET}\n")
            print(f"  Final score — {RED}You: {scores['human']}{RESET}  "
                  f"{BLUE}AI: {scores['ai']}{RESET}  "
                  f"{YELLOW}Draws: {scores['draw']}{RESET}\n")
            break

if __name__ == "__main__":
    play()