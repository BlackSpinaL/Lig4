import streamlit as st
import random
import math
import time

# ==========================================
# CONFIGURAÇÃO DA PÁGINA & DESIGN (CSS)
# ==========================================
st.set_page_config(
    page_title="Lig 4 — Edição Acessível & Online",
    page_icon="⚪",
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
            background: linear-gradient(90deg, #ffffff, #ff4b4b);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            margin-bottom: 0.2rem;
        }
        
        .game-subtitle {
            text-align: center;
            color: #999;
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
            background: linear-gradient(145deg, #1b4988, #12285c);
            padding: 16px;
            border-radius: 18px;
            box-shadow: 0 12px 28px rgba(0, 0, 0, 0.4), inset 0 2px 4px rgba(255,255,255,0.2);
            border: 4px solid #0b1b40;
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
            display: flex;
            align-items: center;
            justify-content: center;
            font-weight: 900;
            font-size: 1.25rem;
            user-select: none;
            transition: transform 0.2s ease;
        }

        /* Espaço Vazio (Furo no tabuleiro) */
        .empty {
            background-color: #0b0e14;
            box-shadow: inset 0 5px 10px rgba(0, 0, 0, 0.85), 0 1px 1px rgba(255,255,255,0.15);
        }

        /* Ficha Jogador 1 (Branca - Alto Contraste) */
        .p1 {
            background: radial-gradient(circle at 35% 35%, #ffffff, #d9dfe8);
            box-shadow: inset 0 -4px 6px rgba(0,0,0,0.25), 0 3px 6px rgba(0,0,0,0.55);
            border: 2px solid #9aa5b4;
            color: #1e293b;
        }

        /* Ficha Jogador 2 (Vermelha/Laranja Escuro) */
        .p2 {
            background: radial-gradient(circle at 35% 35%, #ff595e, #b8001f);
            box-shadow: inset 0 -4px 6px rgba(0,0,0,0.45), 0 3px 6px rgba(0,0,0,0.55);
            border: 2px solid #7a0014;
            color: #ffffff;
        }

        /* Destaque das 4 peças vencedoras */
        .winner-piece {
            animation: pulse-win 1s infinite alternate;
            border: 3px solid #00f5d4 !important;
            box-shadow: 0 0 18px #00f5d4, 0 0 28px #ffffff !important;
        }

        @keyframes pulse-win {
            from { transform: scale(0.95); }
            to { transform: scale(1.06); }
        }

        /* Botões das Colunas */
        div[data-testid="column"] button {
            width: 100%;
            border-radius: 10px;
            font-weight: bold;
            border: 1px solid rgba(255,255,255,0.2);
            transition: all 0.15s ease;
        }
        div[data-testid="column"] button:hover {
            transform: translateY(-2px);
            border-color: #ffffff;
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
# SALAS MULTIPLAYER ONLINE (MEMÓRIA GLOBAL)
# ==========================================
@st.cache_resource
def get_online_rooms():
    return {}

def get_or_create_room(room_code):
    rooms = get_online_rooms()
    code = room_code.strip().upper()
    if code not in rooms:
        rooms[code] = {
            "board": create_board(),
            "turn": PLAYER_1,
            "game_over": False,
            "winner": None,
            "winning_cells": [],
            "scores": {PLAYER_1: 0, PLAYER_2: 0, "Draws": 0},
            "last_update": time.time()
        }
    return rooms[code]

def reset_online_room(room_code):
    rooms = get_online_rooms()
    code = room_code.strip().upper()
    if code in rooms:
        scores = rooms[code]["scores"]
        rooms[code] = {
            "board": create_board(),
            "turn": PLAYER_1,
            "game_over": False,
            "winner": None,
            "winning_cells": [],
            "scores": scores,
            "last_update": time.time()
        }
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
    center_array = [board[r][COLS // 2] for r in range(ROWS)]
    score += center_array.count(piece) * 3

    for r in range(ROWS):
        row_array = board[r]
        for c in range(COLS - 3):
            score += evaluate_window(row_array[c:c + WINDOW_LENGTH], piece)

    for c in range(COLS):
        col_array = [board[r][c] for r in range(ROWS)]
        for r in range(ROWS - 3):
            score += evaluate_window(col_array[r:r + WINDOW_LENGTH], piece)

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
# GERENCIAMENTO DE ESTADO & JOGADAS
# ==========================================
def init_local_state():
    if "local_state" not in st.session_state:
        st.session_state.local_state = {
            "board": create_board(),
            "turn": PLAYER_1,
            "game_over": False,
            "winner": None,
            "winning_cells": [],
            "scores": {PLAYER_1: 0, PLAYER_2: 0, "Draws": 0}
        }

def reset_local_state():
    scores = st.session_state.local_state["scores"]
    st.session_state.local_state = {
        "board": create_board(),
        "turn": PLAYER_1,
        "game_over": False,
        "winner": None,
        "winning_cells": [],
        "scores": scores
    }

def process_move(game_data, col):
    board = game_data["board"]
    if game_data["game_over"] or not is_valid_location(board, col):
        return

    current_player = game_data["turn"]
    row = get_next_open_row(board, col)
    drop_piece(board, row, col, current_player)
    game_data["last_update"] = time.time()

    win_cells = check_win(board, current_player)
    if win_cells:
        game_data["game_over"] = True
        game_data["winner"] = current_player
        game_data["winning_cells"] = win_cells
        game_data["scores"][current_player] += 1
    elif len(get_valid_locations(board)) == 0:
        game_data["game_over"] = True
        game_data["winner"] = 0
        game_data["scores"]["Draws"] += 1
    else:
        game_data["turn"] = PLAYER_2 if current_player == PLAYER_1 else PLAYER_1

# ==========================================
# RENDERIZAÇÃO DA INTERFACE (UI)
# ==========================================
def render_board_html(board, winning_cells, show_symbols=True):
    win_set = set(winning_cells)
    html = '<div class="board-container">'
    for r in range(ROWS):
        html += '<div class="board-row">'
        for c in range(COLS):
            val = board[r][c]
            piece_class = "empty"
            symbol = ""
            if val == PLAYER_1:
                piece_class = "p1"
                symbol = "✕" if show_symbols else ""
            elif val == PLAYER_2:
                piece_class = "p2"
                symbol = "●" if show_symbols else ""

            if (r, c) in win_set:
                piece_class += " winner-piece"

            html += f'<div class="cell {piece_class}">{symbol}</div>'
        html += '</div>'
    html += '</div>'
    st.markdown(html, unsafe_allow_html=True)
def main():
    inject_custom_css()
    init_local_state()

    # Barra Lateral: Configurações
    with st.sidebar:
        st.header("⚙️ Configurações")
        game_mode = st.radio(
            "Modo de Jogo:",
            [
                "🌐 Online (Com Amigo)",
                "🤖 Contra o Computador",
                "👥 2 Jogadores (Mesmo PC)"
            ]
        )

        room_code = "SALA1"
        my_player = PLAYER_1
        difficulty = "Médio"

        if game_mode == "🌐 Online (Com Amigo)":
            st.info("Envie o link do site e o código da sala para seu amigo.")
            room_code = st.text_input("🔑 Código da Sala:", value="SALA1", max_chars=15).strip().upper()
            if not room_code:
                room_code = "SALA1"
            player_choice = st.radio(
                "Sua Ficha na Sala:",
                ["⚪ Jogador 1 (Branca - ✕)", "🔴 Jogador 2 (Vermelha - ●)"]
            )
            my_player = PLAYER_1 if "Jogador 1" in player_choice else PLAYER_2

        elif game_mode == "🤖 Contra o Computador":
            difficulty = st.select_slider(
                "Dificuldade da IA:",
                options=["Fácil", "Médio", "Difícil"],
                value="Médio"
            )

        show_symbols = st.checkbox("Mostrar símbolos nas fichas (✕ / ●)", value=True)

        st.divider()

        # Seleciona a fonte de dados (Sala Online ou Sessão Local)
        if game_mode == "🌐 Online (Com Amigo)":
            active_game = get_or_create_room(room_code)
            p2_label = "🔴 Jog. 2"
        else:
            active_game = st.session_state.local_state
            p2_label = "🤖 IA" if game_mode == "🤖 Contra o Computador" else "🔴 Jog. 2"

        st.subheader("🏆 Placar")
        col_s1, col_s2, col_s3 = st.columns(3)
        col_s1.metric("⚪ Jog. 1", active_game["scores"][PLAYER_1])
        col_s2.metric(p2_label, active_game["scores"][PLAYER_2])
        col_s3.metric("🤝 Empates", active_game["scores"]["Draws"])

        st.divider()
        if st.button("🔄 Nova Partida", use_container_width=True):
            if game_mode == "🌐 Online (Com Amigo)":
                reset_online_room(room_code)
            else:
                reset_local_state()
            st.rerun()

        if st.button("🗑️ Zerar Placar", use_container_width=True):
            active_game["scores"] = {PLAYER_1: 0, PLAYER_2: 0, "Draws": 0}
            if game_mode == "🌐 Online (Com Amigo)":
                reset_online_room(room_code)
            else:
                reset_local_state()
            st.rerun()

    # Cabeçalho Principal
    st.markdown('<div class="game-title">LIG 4</div>', unsafe_allow_html=True)
    if game_mode == "🌐 Online (Com Amigo)":
        st.markdown(f'<div class="game-subtitle">Sala Online: <b>{room_code}</b> • Você é o <b>{"Jogador 1 (Branca)" if my_player == PLAYER_1 else "Jogador 2 (Vermelha)"}</b></div>', unsafe_allow_html=True)
    else:
        st.markdown('<div class="game-subtitle">Alinhe 4 fichas na horizontal, vertical ou diagonal para vencer</div>', unsafe_allow_html=True)

    # Fragmento com auto-refresh a cada 2s no modo Online
    refresh_interval = 2 if game_mode == "🌐 Online (Com Amigo)" else None

    @st.fragment(run_every=refresh_interval)
    def render_game_area():
        if game_mode == "🌐 Online (Com Amigo)":
            game = get_or_create_room(room_code)
        else:
            game = st.session_state.local_state

        is_vs_ai = (game_mode == "🤖 Contra o Computador")
        is_online = (game_mode == "🌐 Online (Com Amigo)")
        p2_name = "Computador (Vermelha)" if is_vs_ai else "Jogador 2 (Vermelha)"

        # Banner de Status
        if game["game_over"]:
            if game["winner"] == PLAYER_1:
                st.markdown('<div class="status-banner" style="background-color: rgba(255, 255, 255, 0.2); border: 2px solid #ffffff;">🎉 Vitória do Jogador 1 (Branca - ✕)!</div>', unsafe_allow_html=True)
            elif game["winner"] == PLAYER_2:
                st.markdown(f'<div class="status-banner" style="background-color: rgba(255, 89, 94, 0.25); border: 2px solid #ff595e;">🎉 Vitória do {p2_name}!</div>', unsafe_allow_html=True)
            else:
                st.markdown('<div class="status-banner" style="background-color: rgba(150, 150, 150, 0.25); border: 2px solid #aaa;">🤝 Empate! O tabuleiro ficou cheio.</div>', unsafe_allow_html=True)
        else:
            if game["turn"] == PLAYER_1:
                wait_msg = " (Aguardando...)" if (is_online and my_player != PLAYER_1) else ""
                st.markdown(f'<div class="status-banner" style="background-color: rgba(255, 255, 255, 0.12); border: 1px solid #ffffff;">⚪ Vez do Jogador 1 (Branca - ✕){wait_msg}</div>', unsafe_allow_html=True)
            else:
                wait_msg = " (Aguardando...)" if (is_online and my_player != PLAYER_2) else ""
                st.markdown(f'<div class="status-banner" style="background-color: rgba(255, 89, 94, 0.15); border: 1px solid #ff595e;">🔴 Vez do {p2_name}{wait_msg}</div>', unsafe_allow_html=True)

        # Controle de bloqueio dos botões
        disable_buttons = game["game_over"]
        if is_vs_ai and game["turn"] == PLAYER_2:
            disable_buttons = True
        if is_online and game["turn"] != my_player:
            disable_buttons = True

        # Botões das 7 Colunas
        cols = st.columns(COLS)
        for c in range(COLS):
            with cols[c]:
                col_full = not is_valid_location(game["board"], c)
                if st.button(
                    f"⬇ {c + 1}",
                    key=f"col_btn_{c}_{game_mode}",
                    disabled=disable_buttons or col_full,
                    use_container_width=True
                ):
                    process_move(game, c)
                    st.rerun()

        # Renderiza Tabuleiro
        render_board_html(game["board"], game["winning_cells"], show_symbols=show_symbols)

        # Turno da IA
        if is_vs_ai and not game["game_over"] and game["turn"] == PLAYER_2:
            with st.spinner("🤖 Computador pensando..."):
                time.sleep(0.45)
                valid_cols = get_valid_locations(game["board"])
                if difficulty == "Fácil":
                    ai_col = random.choice(valid_cols)
                elif difficulty == "Médio":
                    ai_col, _ = minimax(game["board"], 2, -math.inf, math.inf, True)
                else:
                    ai_col, _ = minimax(game["board"], 4, -math.inf, math.inf, True)

                process_move(game, ai_col)
                st.rerun()

    render_game_area()

if __name__ == "__main__":
    main()
