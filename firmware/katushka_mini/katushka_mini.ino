// Перемотчик филамента. Плата: Arduino Mega 2560.
// Библиотеки LiquidCrystal входят в Arduino IDE.
#include <Arduino.h>
#include <EEPROM.h>
#include <LiquidCrystal.h>
#include <util/atomic.h>
#include "config.h"
#include "winding.h"

LiquidCrystal lcd(LCD_PINS);

struct Settings {
  uint16_t magic;
  int16_t value[7];  // см. enum Item
};
enum Item : uint8_t { I_MATERIAL, I_DIAM, I_TARGET, I_SPEED, I_CALIB, ITEM_COUNT };
const uint16_t MAGIC = 0x4E31;
Settings cfg;

const char *const NAMES[] = {"Material", "Prutok*100", "Dlina m", "Skorost", "Kalibr %"};
const int16_t DEFAULTS[] = {0, 175, 0, 60, 100};
const int16_t MINV[] = {0, 150, 0, RPM_MIN, 70};
const int16_t MAXV[] = {4, 300, 2000, RPM_MAX, 130};
const char *const MATERIALS[] = {"PLA", "PETG", "ABS", "TPU", "NYLON"};
const float DENSITY[] = {1.24f, 1.27f, 1.04f, 1.21f, 1.14f};

// ---------- Мотор: прерывание 20 кГц ----------
const uint16_t TICK_HZ = 20000;
volatile uint16_t targetInc = 0, curInc = 0;
volatile uint32_t stepCount = 0;

ISR(TIMER2_COMPB_vect) {
  static uint16_t phase = 0;
  static uint8_t ramp = 0;

  if (++ramp >= 100) {  // раз в 5 мс; до 60 об/мин около 2 секунд
    ramp = 0;
    if (curInc < targetInc) curInc += min((uint16_t)26, (uint16_t)(targetInc - curInc));
    else if (curInc > targetInc) curInc -= min((uint16_t)78, (uint16_t)(curInc - targetInc));
  }
  if (curInc == 0) return;
  uint16_t before = phase;
  phase += curInc;
  if (phase >= before) return;

  digitalWrite(STEP_PIN, HIGH);
  stepCount++;
  digitalWrite(STEP_PIN, LOW);
}

void motorEnable(bool on) { digitalWrite(EN_PIN, on ? LOW : HIGH); }

void setSpeed(int16_t rpm) {
  uint16_t inc = (uint32_t)rpm * STEPS_PER_REV * 65536ULL / 60 / TICK_HZ;
  ATOMIC_BLOCK(ATOMIC_RESTORESTATE) { targetInc = inc; }
}

// ---------- Клавиатура ----------
const char KEYS[4][4] = {{'1', '2', '3', 'A'}, {'4', '5', '6', 'B'}, {'7', '8', '9', 'C'}, {'*', '0', '#', 'D'}};

char scanKeys() {
  char found = 0;
  for (uint8_t r = 0; r < 4; r++) {
    pinMode(ROW_PINS[r], OUTPUT);
    digitalWrite(ROW_PINS[r], LOW);
    delayMicroseconds(5);
    for (uint8_t c = 0; c < 4; c++)
      if (digitalRead(COL_PINS[c]) == LOW) found = KEYS[r][c];
    pinMode(ROW_PINS[r], INPUT);
  }
  return found;
}

// Возвращает клавишу один раз на каждое нажатие
char readKey() {
  static char last = 0, stable = 0;
  static uint32_t since = 0;
  char k = scanKeys();
  if (k != last) { last = k; since = millis(); }
  if (millis() - since >= 25 && k != stable) { stable = k; return k; }
  return 0;
}

// ---------- Джойстик ----------
// Возвращает -1, 0 или +1; при удержании повторяет
int8_t joyAxis(uint8_t pin, bool invert, int8_t &held, uint32_t &next) {
  int v = analogRead(pin);  // середина около 512
  int8_t dir = v > 800 ? 1 : v < 220 ? -1 : 0;
  if (invert) dir = -dir;
  if (dir == 0) { held = 0; return 0; }
  if (dir != held) { held = dir; next = millis() + 500; return dir; }
  if ((int32_t)(millis() - next) >= 0) { next += 150; return dir; }
  return 0;
}

// Клик кнопки - '#', долгое нажатие - '*'
char joyButton() {
  static bool down = false, longSent = false;
  static uint32_t since = 0;
  if (digitalRead(JOY_SW_PIN) == LOW) {
    if (!down) { down = true; longSent = false; since = millis(); }
    if (!longSent && millis() - since >= 800) { longSent = true; return '*'; }
  } else if (down) {
    down = false;
    if (!longSent && millis() - since >= 30) return '#';
  }
  return 0;
}

// ---------- Интерфейс ----------
enum State : uint8_t { MENU, EDIT, WINDING, PAUSED, DONE };
State state = MENU;
int8_t menu = -1;       // -1 = START, дальше Item
int16_t typed = 0;
bool hasTyped = false, negative = false;
float meters = 0;
uint32_t counted = 0;
const char *doneText = "";

void light(bool r, bool g, bool b) {
  digitalWrite(LED_R_PIN, r);
  digitalWrite(LED_G_PIN, g);
  digitalWrite(LED_B_PIN, b);
}

void beep(uint8_t n) {
  while (n--) { tone(BUZZER_PIN, 2500, 100); delay(180); }
}

void line(uint8_t row, const char *text) {
  char buf[21];
  snprintf(buf, sizeof(buf), "%-20s", text);
  lcd.setCursor(0, row);
  lcd.print(buf);
}

void show(const char *a, const char *b, const char *c = "", const char *d = "") {
  line(0, a);
  line(1, b);
  line(2, c);
  line(3, d);
}

void valueText(uint8_t i, int16_t v, char *out, size_t n) {
  if (i == I_MATERIAL) snprintf(out, n, "%s", MATERIALS[v]);
  else snprintf(out, n, "%d", v);
}

void draw() {
  char buf[32], val[8];
  if (state == MENU) {
    // 4 строки из списка: START и настройки
    int8_t first = constrain(menu - 1, -1, ITEM_COUNT - 4);
    for (uint8_t r = 0; r < 4; r++) {
      int8_t i = first + r;
      char mark = i == menu ? '>' : ' ';
      if (i < 0) snprintf(buf, sizeof(buf), "%cSTART", mark);
      else {
        valueText(i, cfg.value[i], val, sizeof(val));
        snprintf(buf, sizeof(buf), "%c%-13s%6s", mark, NAMES[i], val);
      }
      line(r, buf);
    }
  } else if (state == EDIT) {
    if (hasTyped || negative) snprintf(buf, sizeof(buf), "? %s%d", negative ? "-" : "", typed);
    else valueText(menu, cfg.value[menu], buf, sizeof(buf));
    show(NAMES[menu], buf, "", "klik/#  - sohranit");
  } else {
    char m[10], l1[24], l2[24], l3[24];
    dtostrf(meters, 1, 1, m);
    snprintf(l1, sizeof(l1), "Dlina %s m", m);
    int grams = (int)gramsFor(meters, cfg.value[I_DIAM] / 100.0f, DENSITY[cfg.value[I_MATERIAL]]);
    uint16_t turn;
    ATOMIC_BLOCK(ATOMIC_RESTORESTATE) { turn = stepCount / STEPS_PER_REV; }
    snprintf(l2, sizeof(l2), "Ves %dg  tur %u", grams, turn);
    snprintf(l3, sizeof(l3), "%d ob/min", cfg.value[I_SPEED]);
    show(state == PAUSED ? "PAUZA   dolgo-STOP" : state == DONE ? doneText : "NAMOTKA", l1, l2, l3);
  }
}

void save() { EEPROM.put(0, cfg); }

bool filamentPresent() {
  if (!USE_FILAMENT_SENSOR) return true;
  static uint32_t ok = 0;
  if (digitalRead(FILAMENT_PIN) == FILAMENT_PRESENT) ok = millis();
  return millis() - ok < 100;
}

void updateLength() {
  uint32_t steps;
  ATOMIC_BLOCK(ATOMIC_RESTORESTATE) { steps = stepCount; }
  uint16_t turn = steps / STEPS_PER_REV;
  meters += (float)(steps - counted) / STEPS_PER_REV
            * mmPerRev(0.0f, cfg.value[I_DIAM] / 100.0f, turn) / 1000.0f
            * cfg.value[I_CALIB] / 100.0f;
  counted = steps;
}

void startWinding() {
  if (USE_FILAMENT_SENSOR && digitalRead(FILAMENT_PIN) != FILAMENT_PRESENT) { show("Oshibka:", "net prutka"); beep(3); delay(1500); return; }
  ATOMIC_BLOCK(ATOMIC_RESTORESTATE) { stepCount = 0; }
  counted = 0;
  meters = 0;
  digitalWrite(DIR_PIN, MOTOR_DIR_INVERT ? LOW : HIGH);
  motorEnable(true);
  state = WINDING;
  light(0, 1, 0);
  setSpeed(cfg.value[I_SPEED]);
}

// hard: стоп без торможения, чтобы хвост прутка не выскочил
void stopMotor(State next, const char *text, bool hard = false) {
  setSpeed(0);
  if (hard) ATOMIC_BLOCK(ATOMIC_RESTORESTATE) { curInc = 0; }
  while (true) {  // плавная остановка
    uint16_t v;
    ATOMIC_BLOCK(ATOMIC_RESTORESTATE) { v = curInc; }
    if (!v) break;
  }
  // на паузе мотор держит натяжение, в конце - отпускаем
  if (next == DONE) motorEnable(false);
  updateLength();
  state = next;
  doneText = text;
  if (next == DONE) { light(1, 0, 0); beep(3); }
  else light(1, 1, 0);
}

void changeValue(uint8_t i, int32_t v) {
  cfg.value[i] = constrain(v, (int32_t)MINV[i], (int32_t)MAXV[i]);
}

void handleKey(char k) {
  bool digit = k >= '0' && k <= '9';
  switch (state) {
    case MENU:
      if (k == 'A') menu = menu <= -1 ? ITEM_COUNT - 1 : menu - 1;
      if (k == 'B') menu = menu >= ITEM_COUNT - 1 ? -1 : menu + 1;
      if (k == '#') {
        if (menu < 0) startWinding();
        else {
          state = EDIT;
          typed = 0;
          hasTyped = negative = false;
        }
      }
      break;
    case EDIT:
      // A/B - на единицу больше/меньше, цифры - ввод числа, D - минус, * - стереть
      if (k == 'A') { changeValue(menu, cfg.value[menu] + 1); hasTyped = negative = false; typed = 0; }
      if (k == 'B') { changeValue(menu, cfg.value[menu] - 1); hasTyped = negative = false; typed = 0; }
      if (digit && typed < 1000) { typed = typed * 10 + (k - '0'); hasTyped = true; }
      if (k == 'D') negative = !negative;
      if (k == '*') { typed = 0; hasTyped = negative = false; }
      if (k == '#') {
        if (hasTyped) changeValue(menu, negative ? -typed : typed);
        save();
        state = MENU;
      }
      break;
    case WINDING:
      if (k == 'A' || k == 'B') {
        changeValue(I_SPEED, cfg.value[I_SPEED] + (k == 'A' ? 5 : -5));
        setSpeed(cfg.value[I_SPEED]);
      }
      if (k == '#' || k == '*') stopMotor(PAUSED, "");
      break;
    case PAUSED:
      if (k == '#' && filamentPresent()) { state = WINDING; light(0, 1, 0); setSpeed(cfg.value[I_SPEED]); }
      if (k == '*') { save(); stopMotor(DONE, "STOP"); }
      break;
    case DONE:
      if (k == '#') { state = MENU; light(0, 0, 1); }
      break;
  }
}

void setup() {
  pinMode(EN_PIN, OUTPUT);
  motorEnable(false);
  pinMode(STEP_PIN, OUTPUT);
  pinMode(DIR_PIN, OUTPUT);
  for (uint8_t i = 0; i < 4; i++) pinMode(COL_PINS[i], INPUT_PULLUP);
  pinMode(LED_R_PIN, OUTPUT);
  pinMode(LED_G_PIN, OUTPUT);
  pinMode(LED_B_PIN, OUTPUT);
  pinMode(BUZZER_PIN, OUTPUT);
  pinMode(FILAMENT_PIN, INPUT_PULLUP);

  EEPROM.get(0, cfg);
  if (cfg.magic != MAGIC) {
    cfg.magic = MAGIC;
    for (uint8_t i = 0; i < ITEM_COUNT; i++) cfg.value[i] = DEFAULTS[i];
  }

  lcd.begin(20, 4);
  pinMode(JOY_SW_PIN, INPUT_PULLUP);
  light(0, 0, 1);

  noInterrupts();  // Timer2: CTC, 20 кГц
  TCCR2A = _BV(WGM21) | _BV(WGM22);
  TCCR2B = _BV(CS21);
  OCR2B = F_CPU / 8 / TICK_HZ - 1;
  TIMSK2 = _BV(OCIE2B);
  interrupts();
  draw();
}

void loop() {
  char k = readKey();
  if (k) { handleKey(k); draw(); }

  // Вверх/вниз - как клавиши A/B
  static int8_t heldY = 0, heldX = 0;
  static uint32_t nextY = 0, nextX = 0;
  int8_t y = joyAxis(JOY_Y_PIN, !JOY_INVERT_Y, heldY, nextY);  // у модуля "вверх" - меньше 512
  if (y) { handleKey(y > 0 ? 'A' : 'B'); draw(); }
  // Влево/вправо при изменении числа - шаг 10
  int8_t x = joyAxis(JOY_X_PIN, JOY_INVERT_X, heldX, nextX);
  if (x && state == EDIT && menu != I_MATERIAL) {
    changeValue(menu, cfg.value[menu] + x * 10);
    hasTyped = negative = false;
    typed = 0;
    draw();
  }
  char b = joyButton();
  if (b) { handleKey(b); draw(); }

  if (state != WINDING) return;
  updateLength();

  static uint32_t lastDraw = 0;
  float cap = maxMeters(cfg.value[I_DIAM] / 100.0f);
  float goal = cfg.value[I_TARGET] ? (float)cfg.value[I_TARGET] : 0.0f;
  if (goal > cap) goal = cap;
  if (!filamentPresent()) { stopMotor(DONE, "KONEC", true); draw(); }
  else if (goal > 0.0f && meters >= goal) { stopMotor(DONE, "GOTOVO"); draw(); }
  else if (meters >= cap) { stopMotor(DONE, "POLY"); draw(); }
  else if (millis() - lastDraw >= 500) { lastDraw = millis(); draw(); }
}
