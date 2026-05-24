import serial
import pygame
import chess
import sys

# --- SETARI CONFIGURARE ---
COM_PORT = 'COM6' 
BAUD_RATE = 115200

# Setari Interfata Grafica
SQ_SIZE = 80
WIDTH = SQ_SIZE * 8
HEIGHT = SQ_SIZE * 8

COLOR_LIGHT = (240, 217, 181)
COLOR_DARK = (181, 136, 99)
COLOR_HW_ACTIVE = (0, 255, 0, 70) 
COLOR_CHECK = (255, 0, 0)          

PIECE_SYMBOLS = {
    'R': '♜', 'N': '♞', 'B': '♝', 'Q': '♛', 'K': '♚', 'P': '♟',
    'r': '♖', 'n': '♘', 'b': '♗', 'q': '♕', 'k': '♔', 'p': '♙'
}

# Transforma coordonatele grafice (row, col) in notatie sah (ex: "e2")
def get_square_name(row, col):
    files = ['a', 'b', 'c', 'd', 'e', 'f', 'g', 'h']
    ranks = ['8', '7', '6', '5', '4', '3', '2', '1']
    return files[col] + ranks[row]

def draw_board(screen, board, hardware_state):
    pygame.font.init()
    font = pygame.font.SysFont('Segoe UI Symbol', 60)
    
    is_in_check = board.is_check()
    king_square = None
    if is_in_check:
        king_square = board.king(board.turn)

    for row in range(8):
        for col in range(8):
            chess_row = 7 - row
            chess_col = col
            square = chess.square(chess_col, chess_row)
            
            if is_in_check and square == king_square:
                color = COLOR_CHECK
            else:
                color = COLOR_LIGHT if (row + col) % 2 == 0 else COLOR_DARK
                
            pygame.draw.rect(screen, color, pygame.Rect(col*SQ_SIZE, row*SQ_SIZE, SQ_SIZE, SQ_SIZE))
            
            # Desenam starea senzorilor (Verde transparent)
            string_index = row * 8 + col
            if string_index < len(hardware_state) and hardware_state[string_index] == '1':
                s = pygame.Surface((SQ_SIZE, SQ_SIZE), pygame.SRCALPHA)
                s.fill((0, 255, 0, 70)) 
                screen.blit(s, (col*SQ_SIZE, row*SQ_SIZE))

            piece = board.piece_at(square)
            if piece:
                symbol = PIECE_SYMBOLS.get(piece.symbol(), '')
                text_color = (0, 0, 0) if piece.color == chess.WHITE else (255, 255, 255)
                text_surface = font.render(symbol, True, text_color)
                text_rect = text_surface.get_rect(center=(col*SQ_SIZE + SQ_SIZE//2, row*SQ_SIZE + SQ_SIZE//2))
                screen.blit(text_surface, text_rect)

def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Smart Chessboard - Real Game Mode")
    
    try:
        ser = serial.Serial(COM_PORT, BAUD_RATE, timeout=0.1)
    except Exception as e:
        print(f"Eroare la deschiderea portului {COM_PORT}: {e}")
        sys.exit(1)

    board = chess.Board()
    hardware_state = "0" * 64
    previous_stable_state = None
    
    # Variabile pentru detectarea algoritmului de mutare
    square_from = None
    square_to = None

    print("Sistem pregatit! Fa o mutare pe tabla fizica.")

    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

        if ser.in_waiting > 0:
            try:
                line = ser.readline().decode('utf-8', errors='ignore').strip()
                if len(line) == 64:
                    current_state = line
                    
                    # Initializam starea precedenta la prima citire valida
                    if previous_stable_state is None:
                        previous_stable_state = current_state
                        hardware_state = current_state
                        continue

                    # ALGORITM DETECTIE MUTARE: Comparam schimbarile bit cu bit
                    if current_state != previous_stable_state:
                        for row in range(8):
                            for col in range(8):
                                idx = row * 8 + col
                                old_bit = previous_stable_state[idx]
                                new_bit = current_state[idx]
                                
                                if old_bit == '1' and new_bit == '0':
                                    # O piesa a fost ridicata!
                                    square_from = get_square_name(row, col)
                                    print(f"Piesa ridicata de la: {square_from}")
                                
                                elif old_bit == '0' and new_bit == '1':
                                    # O piesa a fost asezata!
                                    square_to = get_square_name(row, col)
                                    print(f"Piesa asezata la: {square_to}")

                        # Daca avem ambele capete ale mutarii, incercam sa o executam in engine
                        if square_from and square_to and square_from != square_to:
                            move_str = square_from + square_to
                            try:
                                move = chess.Move.from_uci(move_str)
                                if move in board.legal_moves:
                                    board.push(move)
                                    print(f"MUTARE LEGALA EXECUTATA: {move_str}")
                                else:
                                    # Verificam daca este o captura (piesa neagra era deja pe square_to)
                                    # In caz de captura, ridicarea piesei capturate genereaza evenimente.
                                    # Incercam mutarea directa daca e validata partial de reguli
                                    print(f"Mutare ilegala conform regulilor: {move_str}")
                            except Exception as uci_err:
                                pass
                            
                            # Resetam starile pentru urmatoarea mutare
                            square_from = None
                            square_to = None
                        
                        previous_stable_state = current_state
                        hardware_state = current_state

            except Exception as e:
                pass

        screen.fill((0, 0, 0))
        draw_board(screen, board, hardware_state)
        pygame.display.flip()
        pygame.time.Clock().tick(30)

    ser.close()
    pygame.quit()

if __name__ == "__main__":
    main()