# Smart Electronic Chessboard

This project is an interactive, sensor-based chessboard powered by an ESP32 microcontroller and a Python desktop GUI. It uses an 8x8 matrix of reed switches to detect chess pieces equipped with neodymium magnets. The ESP32 scans the matrix and sends the board state via UART to a PC, where a Python script processes the physical moves, validates them using a chess engine, and updates the graphical interface in real time.

## Pin Configuration

The 8x8 sensor matrix is wired to the ESP32 using specific GPIO pins chosen to avoid strapping pin conflicts and bootloop (brownout) issues:

* **Rows (OUTPUT):** GPIO 4, 13, 14, 27, 26, 25, 33, 32
* **Columns (INPUT_PULLUP):** GPIO 19, 18, 5, 17, 16, 21, 22, 23

## How to Run

1. **Flash the Firmware:** Open the project in VS Code using the PlatformIO extension. Build and upload the `src/main.cpp` code to your ESP32.
2. **Set up the Board:** Place all physical chess pieces in their standard starting positions.
3. **Install Dependencies:** Open a terminal and install the required Python libraries:
   ```bash
   python3.12 -m pip install pyserial pygame python-chess