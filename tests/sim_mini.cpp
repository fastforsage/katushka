// Симуляция: нажимаем клавиши, крутим таймер, смотрим экран и мотор.
// g++ -std=c++11 -Itests/mock tests/sim_mini.cpp -o /tmp/s && /tmp/s
#include <cassert>
#include <Arduino.h>

static uint32_t ticks = 0;  // 1 тик = 50 мкс
static char pressed = 0;
static int pins[64];
static bool inIsr = false;
static bool filament = true, swDown = false;
static int joyX = 512, joyY = 512;
void TIMER2_COMPB_vect();
static void tick() { ticks++; inIsr = true; TIMER2_COMPB_vect(); inIsr = false; }
void mockTick() { tick(); }
uint32_t millis() {
  if (!inIsr) tick();  // время идёт, пока основной код ждёт
  return ticks / 20;
}
void delay(uint32_t ms) { for (uint32_t i = 0; i < ms * 20; i++) tick(); }
void pinMode(int p, int m) { if (p >= 30 && p <= 33) pins[p] = (m == OUTPUT) ? 100 : 0; }
void digitalWrite(int p, int v) { if (!(p >= 30 && p <= 33)) pins[p] = v; }
int analogRead(int p) { return p == A0 ? joyX : joyY; }
int digitalRead(int p) {
  if (p == 40) return filament ? HIGH : LOW;
  if (p == 43) return swDown ? LOW : HIGH;
  static const char *K = "123A456B789C*0#D";
  if (p >= 34 && p <= 37 && pressed) {
    int i = strchr(K, pressed) - K;
    if (i % 4 == p - 34 && pins[30 + i / 4] == 100) return LOW;
  }
  return HIGH;
}

#include "../firmware/katushka_mini/katushka_mini.ino"

static void run(uint32_t ms) { uint32_t end = ticks + ms * 20; while (ticks < end) { loop(); tick(); } }
static void press(const char *keys) {
  for (; *keys; keys++) { pressed = *keys; run(60); pressed = 0; run(60); }
}
static void screen() {
  for (int i = 0; i < 4; i++) printf("|%s|\n", lcd.rows[i].c_str());
  puts("");
}
static void stick(int &axis, int v) { axis = v; run(100); axis = 512; run(100); }
static void down() { stick(joyY, 1023); }
static void up() { stick(joyY, 0); }
static void click(int ms) { swDown = true; run(ms); swDown = false; run(50); }
int main() {
  setup();
  screen();
  // целевая длина 10 м (ёмкость катушки ~14.5 м при 1.75 мм)
  press("BBB#10#");
  assert(cfg.value[I_TARGET] == 10);
  press("AAA");
  assert(menu == -1);
  press("#");
  assert(state == WINDING);
  run(3000);  // разгон
  uint32_t s0 = stepCount;
  run(1000);
  assert(stepCount - s0 > 3190 && stepCount - s0 < 3210);  // 60 об/мин
  run(6000);
  screen();
  press("#");
  assert(state == PAUSED && pins[EN_PIN] == LOW);  // держит натяжение
  float m = meters;
  run(5000);
  assert(meters == m);
  press("#");
  assert(state == WINDING);
  uint32_t start = ticks;
  while (state == WINDING && ticks - start < 120UL * 60 * 20000) run(1000);
  screen();
  assert(state == DONE && pins[EN_PIN] == HIGH && meters >= 10 && meters < 10.5f);
  // джойстик: меню -> I_DIAM, +2 кнопкой, +10 джойстиком, сохранение
  press("#");  // DONE -> MENU
  assert(state == MENU);
  down();  // -1 -> 0 (I_MATERIAL)
  click(100);  // EDIT
  click(100);  // сохранить -> MENU
  down();  // 0 -> 1 (I_DIAM)
  click(100);  // EDIT
  up(); up();  // 175 -> 177
  stick(joyX, 1023);  // +10 -> 187
  click(100);  // сохранить -> MENU
  assert(cfg.value[I_DIAM] == 187);
  // конец прутка: луч KY-010 открыт
  up();  // 1 -> 0
  up();  // 0 -> -1 (START)
  filament = false;
  press("#");  // начать не должен: пруток отсутствует
  assert(state == MENU);
  filament = true;
  press("#");
  assert(state == WINDING);
  run(2000);
  filament = false;
  run(500);
  assert(state == DONE && strcmp(doneText, "KONEC") == 0);
  screen();
  printf("10 m: %.1f min, meters %.1f, turns %u\nOK\n", ticks / 1200000.0, meters, (unsigned int)(stepCount / STEPS_PER_REV));
}
