import streamlit as st
import random
import math
import time

# ==========================================
# CONFIGURAÇÃO DA PÁGINA & DESIGN (CSS)
# ==========================================
st.set_page_config(
    page_title="Lig 4 — Edição Clássica",
    page_icon="🔴",
    layout="centered",
    initial_sidebar_state="expanded"
)

def inject_custom_css():
    st.markdown("""
        <style>
        /* Ajuste geral do container */
        .block-container {
            padding-top: 2rem;
            padding-bottom: 2rem;
            max-width: 680px;
        }
        
        /* Título estilizado */
        .game-title {
            text-align: center;
            font-size: 2.6rem;
            font-weight: 900;
            letter-spacing: 2px;
            background: linear-gradient(90deg, #ff4b4b, #f9d423);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            margin-bottom: 0.2rem;
        }
        
        .game-subtitle {
            text-align: center;
            color: #888;
            font-size: 0.95rem;
            margin-bottom: 1.5rem;
        }

        /* Banner de Status */
        .status-banner {
            text-align: center;
            padding: 12px 20px;
            border-radius: 12px;
            font-size: 1.15rem;
            font-weight: 700;
            margin-bottom: 1rem;
            box-shadow: 0 4px 10px rgba(0,0,0,0.15);
            transition: all 0.3s ease;
        }

        /* Tabuleiro Azul Clássico */
        .board-container {
            background: linear-gradient(145deg, #1e56a0, #163172);
            padding: 16px;
            border-radius: 18px;
            box-shadow: 0 12px 28px rgba(0, 0, 0, 0.35), inset 0 2px 4px rgba(255,255,255,0.2);
            border: 4px solid #0f2454;
            margin-top: 8px;
        }

        .board-row {
            display: flex;
            justify-content: space-between;
            margin-bottom: 10px;
        }
        .board-row:last-child {
            margin-bottom: 0;
        }

        /* Células e Fichas */
        .cell {
            width: 100%;
            aspect-ratio: 1 / 1;
            margin: 0 5px;
            border-radius: 50%;
            position: relative;
            transition: transform 0.2s ease;
        }

        /* Espaço Vazio (Furo no tabuleiro) */
        .empty {
            background-color: #0e1117;
            box-shadow: inset 0 5px 10px rgba(0, 0, 0, 0.8), 0 1px 1px rgba(255,255,255,0.15);
        }

        /* Ficha Jogador 1 (Vermelha) */
        .p1 {
            background: radial-gradient(circle at 35% 35%, #ff6b6b, #d90429);
            box-shadow: inset 0 -4px 6px rgba(0,0,0,0.4), 0 3px 6px rgba(0,0,0,0.5);
            border: 2px solid #9b001c;
        }

        /* Ficha Jogador 2 (Amarela) */
        .p2 {
            background: radial-gradient(circle at 35% 35%, #ffe66d, #f7b801);
            box-shadow: inset 0 -4px 6px rgba(0,0,0,0.35), 0 3px 6px rgba(0,0,0,0.5);
            border: 2px solid #c99300;
        }

        /* Destaque das 4 peças vencedoras */
        .winner-piece {
            animation: pulse-win 1s infinite alternate;
            border: 3px solid #ffffff !important;
            box-shadow: 0 0 18px #ffffff, 0 0 28px #00ff88 !important;
        }

        @keyframes pulse-win {
            from { transform: scale(0.96); }
            to { transform: scale(1.06); }
        }

        /* Botões das Colunas */
        div[data-testid="column"] button {
            width: 100%;
            border-radius: 10px;
            font-weight: bold;
            border: 1px solid rgba(255,255,255,0.15);
            transition: all 0.15s ease;
        }
        div[data-testid="column"] button:hover {
            transform: translateY(-2px);
            border-color: #f9d423;
        }
        </style>
    """, unsafe_allow_html=True)
# ==========================================
# CONSTANTES & MOTOR DO JOGO (LÓGICA)
# ==========================================
ROWS = 6
COLS = 7
EMPTY = 0
PLAYER_1 = 1
PLAYER_2 = 2
WINDOW_LENGTH = 4

def create_board():
    return [[EMPTY for _ in range(COLS)] for _ in range(ROWS)]

def is_valid_location(board, col):
    return board[0][col] == EMPTY

def get_valid_locations(board):
    return [c for c in range(COLS) if is_valid_location(board, c)]

def get_next_open_row(board, col):
    for r in range(ROWS - 1, -1, -1):
        if board[r][col] == EMPTY:
            return r
    return None

def drop_piece(board, row, col, piece):
    board[row][col] = piece

def check_win(board, piece):
    # Horizontal
    for r in range(ROWS):
        for c in range(COLS - 3):
            if all(board[r][c + i] == piece for i in range(4)):
                return [(r, c + i) for i in range(4)]

    # Vertical
    for c in range(COLS):
        for r in range(ROWS - 3):
            if all(board[r + i][c] == piece for i in range(4)):
                return [(r + i, c) for i in range(4)]

    # Diagonal positiva (/)
    for r in range(3, ROWS):
        for c in range(COLS - 3):
            if all(board[r - i][c + i] == piece for i in range(4)):
                return [(r - i, c + i) for i in range(4)]

    # Diagonal negativa (\)
    for r in range(ROWS - 3):
        for c in range(COLS - 3):
            if all(board[r + i][c + i] == piece for i in range(4)):
                return [(r + i, c + i) for i in range(4)]

    return []
# ==========================================
# INTELIGÊNCIA ARTIFICIAL (MINIMAX + ALFA-BETA)
# ==========================================
def evaluate_window(window, piece):
    score = 0
    opp_piece = PLAYER_1 if piece == PLAYER_2 else PLAYER_2

    if window.count(piece) == 4:
        score += 100
    elif window.count(piece) == 3 and window.count(EMPTY) == 1:
        score += 5
    elif window.count(piece) == 2 and window.count(EMPTY) == 2:
        score += 2

    if window.count(opp_piece) == 3 and window.count(EMPTY) == 1:
        score -= 4

    return score

def score_position(board, piece):
    score = 0
    # Prioriza a coluna central
    center_array = [board[r][COLS // 2] for r in range(ROWS)]
    score += center_array.count(piece) * 3

    # Pontuação Horizontal
    for r in range(ROWS):
        row_array = board[r]
        for c in range(COLS - 3):
            score += evaluate_window(row_array[c:c + WINDOW_LENGTH], piece)

    # Pontuação Vertical
    for c in range(COLS):
        col_array = [board[r][c] for r in range(ROWS)]
        for r in range(ROWS - 3):
            score += evaluate_window(col_array[r:r + WINDOW_LENGTH], piece)

    # Diagonais
    for r in range(ROWS - 3):
        for c in range(COLS - 3):
            window_neg = [board[r + i][c + i] for i in range(WINDOW_LENGTH)]
            score += evaluate_window(window_neg, piece)

            window_pos = [board[r + 3 - i][c + i] for i in range(WINDOW_LENGTH)]
            score += evaluate_window(window_pos, piece)

    return score

def is_terminal_node(board):
    return len(check_win(board, PLAYER_1)) > 0 or len(check_win(board, PLAYER_2)) > 0 or len(get_valid_locations(board)) == 0

def minimax(board, depth, alpha, beta, maximizing_player):
    valid_locations = get_valid_locations(board)
    is_terminal = is_terminal_node(board)

    if depth == 0 or is_terminal:
        if is_terminal:
            if check_win(board, PLAYER_2):
                return (None, 100000000)
            elif check_win(board, PLAYER_1):
                return (None, -100000000)
            else:
                return (None, 0)
        else:
            return (None, score_position(board, PLAYER_2))

    # Ordena colunas do centro para as bordas para otimizar a poda Alfa-Beta
    valid_locations.sort(key=lambda c: abs(c - COLS // 2))

    if maximizing_player:
        value = -math.inf
        best_col = random.choice(valid_locations)
        for col in valid_locations:
            row = get_next_open_row(board, col)
            b_copy = [r[:] for r in board]
            drop_piece(b_copy, row, col, PLAYER_2)
            new_score = minimax(b_copy, depth - 1, alpha, beta, False)[1]
            if new_score > value:
                value = new_score
                best_col = col
            alpha = max(alpha, value)
            if alpha >= beta:
                break
        return best_col, value
    else:
        value = math.inf
        best_col = random.choice(valid_locations)
        for col in valid_locations:
            row = get_next_open_row(board, col)
            b_copy = [r[:] for r in board]
            drop_piece(b_copy, row, col, PLAYER_1)
            new_score = minimax(b_copy, depth - 1, alpha, beta, True)[1]
            if new_score < value:
                value = new_score
                best_col = col
            beta = min(beta, value)
            if alpha >= beta:
                break
        return best_col, value
# ==========================================
# GERENCIAMENTO DE ESTADO (SESSION STATE)
# ==========================================
def init_state():
    if "board" not in st.session_state:
        st.session_state.board = create_board()
    if "turn" not in st.session_state:
        st.session_state.turn = PLAYER_1
    if "game_over" not in st.session_state:
        st.session_state.game_over = False
    if "winner" not in st.session_state:
        st.session_state.winner = None
    if "winning_cells" not in st.session_state:
        st.session_state.winning_cells = []
    if "scores" not in st.session_state:
        st.session_state.scores = {PLAYER_1: 0, PLAYER_2: 0, "Draws": 0}
    if "last_move" not in st.session_state:
        st.session_state.last_move = None

def reset_board():
    st.session_state.board = create_board()
    st.session_state.turn = PLAYER_1
    st.session_state.game_over = False
    st.session_state.winner = None
    st.session_state.winning_cells = []
    st.session_state.last_move = None

def handle_move(col):
    if st.session_state.game_over or not is_valid_location(st.session_state.board, col):
        return

    current_player = st.session_state.turn
    row = get_next_open_row(st.session_state.board, col)
    drop_piece(st.session_state.board, row, col, current_player)
    st.session_state.last_move = (row, col)

    win_cells = check_win(st.session_state.board, current_player)
    if win_cells:
        st.session_state.game_over = True
        st.session_state.winner = current_player
        st.session_state.winning_cells = win_cells
        st.session_state.scores[current_player] += 1
        st.balloons()
    elif len(get_valid_locations(st.session_state.board)) == 0:
        st.session_state.game_over = True
        st.session_state.winner = 0  # Empate
        st.session_state.scores["Draws"] += 1
    else:
        st.session_state.turn = PLAYER_2 if current_player == PLAYER_1 else PLAYER_1

# ==========================================
# RENDERIZAÇÃO DA INTERFACE (UI)
# ==========================================
def render_board_html(board, winning_cells):
    win_set = set(winning_cells)
    html = '<div class="board-container">'
    for r in range(ROWS):
        html += '<div class="board-row">'
        for c in range(COLS):
            val = board[r][c]
            piece_class = "empty"
            if val == PLAYER_1:
                piece_class = "p1"
            elif val == PLAYER_2:
                piece_class = "p2"

            if (r, c) in win_set:
                piece_class += " winner-piece"

            html += f'<div class="cell {piece_class}"></div>'
        html += '</div>'
    html += '</div>'
    st.markdown(html, unsafe_allow_html=True)
def main():
    inject_custom_css()
    init_state()

    # Barra Lateral: Configurações e Placar
    with st.sidebar:
        st.header("⚙️ Configurações")
        game_mode = st.radio(
            "Modo de Jogo:",
            ["🤖 Contra o Computador", "👥 2 Jogadores (Local)"],
            on_change=reset_board
        )

        difficulty = "Médio"
        if game_mode == "🤖 Contra o Computador":
            difficulty = st.select_slider(
                "Dificuldade da IA:",
                options=["Fácil", "Médio", "Difícil"],
                value="Médio"
            )

        st.divider()
        st.subheader("🏆 Placar da Sessão")
        p2_label = "🤖 IA" if game_mode == "🤖 Contra o Computador" else "🟡 Jogador 2"
        col_s1, col_s2, col_s3 = st.columns(3)
        col_s1.metric("🔴 Jog. 1", st.session_state.scores[PLAYER_1])
        col_s2.metric(p2_label, st.session_state.scores[PLAYER_2])
        col_s3.metric("🤝 Empates", st.session_state.scores["Draws"])

        st.divider()
        if st.button("🔄 Reiniciar Partida", use_container_width=True):
            reset_board()
            st.rerun()

        if st.button("🗑️ Zerar Placar", use_container_width=True):
            st.session_state.scores = {PLAYER_1: 0, PLAYER_2: 0, "Draws": 0}
            reset_board()
            st.rerun()

    # Cabeçalho Principal
    st.markdown('<div class="game-title">LIG 4</div>', unsafe_allow_html=True)
    st.markdown('<div class="game-subtitle">Alinhe 4 fichas na horizontal, vertical ou diagonal para vencer</div>', unsafe_allow_html=True)

    # Banner de Turno / Resultado
    is_vs_ai = (game_mode == "🤖 Contra o Computador")
    p2_name = "Computador (Amarelo)" if is_vs_ai else "Jogador 2 (Amarelo)"

    if st.session_state.game_over:
        if st.session_state.winner == PLAYER_1:
            st.markdown('<div class="status-banner" style="background-color: rgba(217, 4, 41, 0.25); border: 2px solid #ff4b4b;">🎉 Vitória do Jogador 1 (Vermelho)!</div>', unsafe_allow_html=True)
        elif st.session_state.winner == PLAYER_2:
            st.markdown(f'<div class="status-banner" style="background-color: rgba(247, 184, 1, 0.25); border: 2px solid #f9d423;">🎉 Vitória do {p2_name}!</div>', unsafe_allow_html=True)
        else:
            st.markdown('<div class="status-banner" style="background-color: rgba(150, 150, 150, 0.25); border: 2px solid #aaa;">🤝 Empate! O tabuleiro ficou cheio.</div>', unsafe_allow_html=True)
    else:
        if st.session_state.turn == PLAYER_1:
            st.markdown('<div class="status-banner" style="background-color: rgba(217, 4, 41, 0.15); border: 1px solid #ff4b4b;">🔴 Vez do Jogador 1 (Vermelho)</div>', unsafe_allow_html=True)
        else:
            st.markdown(f'<div class="status-banner" style="background-color: rgba(247, 184, 1, 0.15); border: 1px solid #f9d423;">🟡 Vez do {p2_name}</div>', unsafe_allow_html=True)

    # Botões de Soltar Ficha (7 Colunas)
    cols = st.columns(COLS)
    disable_buttons = st.session_state.game_over or (is_vs_ai and st.session_state.turn == PLAYER_2)

    for c in range(COLS):
        with cols[c]:
            col_full = not is_valid_location(st.session_state.board, c)
            if st.button(
                f"⬇ {c + 1}",
                key=f"col_btn_{c}",
                disabled=disable_buttons or col_full,
                use_container_width=True
            ):
                handle_move(c)
                st.rerun()

    # Renderização do Tabuleiro
    render_board_html(st.session_state.board, st.session_state.winning_cells)

    # Turno Automático da IA
    if is_vs_ai and not st.session_state.game_over and st.session_state.turn == PLAYER_2:
        with st.spinner("🤖 Computador pensando..."):
            time.sleep(0.45)  # Pequena pausa para UX natural
            valid_cols = get_valid_locations(st.session_state.board)
            if difficulty == "Fácil":
                ai_col = random.choice(valid_cols)
            elif difficulty == "Médio":
                ai_col, _ = minimax(st.session_state.board, 2, -math.inf, math.inf, True)
            else:  # Difícil
                ai_col, _ = minimax(st.session_state.board, 4, -math.inf, math.inf, True)

            handle_move(ai_col)
            st.rerun()

if __name__ == "__main__":
    main()
