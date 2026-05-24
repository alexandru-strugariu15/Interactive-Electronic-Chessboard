#include <Arduino.h>

int piniLinii[]   = {4, 13, 14, 27, 26, 25, 33, 32};
int piniColoane[] = {19, 18, 5, 17, 16, 21, 22, 23};

uint64_t currentState = 0;
uint64_t lastState = 0;

hw_timer_t * timer = NULL;
volatile bool scanFlag = false;

// Rutina de tratare a intreruperii (ISR) - Lab 3
void IRAM_ATTR onTimer() {
  scanFlag = true;
}

void setup() {
  Serial.begin(115200);
  
  // Lab 0: Initializare pini
  for (int i = 0; i < 8; i++) {
    pinMode(piniLinii[i], OUTPUT);
    digitalWrite(piniLinii[i], HIGH);
    pinMode(piniColoane[i], INPUT_PULLUP);
  }

  // Lab 3: Configurare Timer Hardware pentru scanare la 50ms (20Hz)
  timer = timerBegin(0, 80, true); // Prescaler 80 -> 1 tick = 1 microsecunda
  timerAttachInterrupt(timer, &onTimer, true);
  timerAlarmWrite(timer, 50000, true); // Alarma la 50.000 us (50 ms)
  timerAlarmEnable(timer);
}

void loop() {
  if (scanFlag) {
    scanFlag = false; // Resetam flag-ul
    currentState = 0; // Resetam starea curenta

    // Scanarea matricei
    for (int l = 0; l < 8; l++) {
      digitalWrite(piniLinii[l], LOW);
      
      for (int c = 0; c < 8; c++) {
        if (digitalRead(piniColoane[c]) == LOW) {
          // Daca detectam magnet, setam bitul corespunzator in variabila de 64 de biti
          currentState |= (1ULL << (l * 8 + c));
        }
      }
      digitalWrite(piniLinii[l], HIGH);
    }

    // Lab 1: Comunicatia UART. Transmitem DOAR cand starea tablei se modifica
    if (currentState != lastState) {
      for (int i = 0; i < 64; i++) {
        Serial.print((currentState & (1ULL << i)) ? "1" : "0");
      }
      Serial.println(); // Terminator de linie
      lastState = currentState;
    }
  }
}