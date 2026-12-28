// Arduino Mega 2560, NEMA17 + TMC2209, LCD 2004A, джойстик, клавиатура 4x4.
// Плоские катушки Ø200 плашмя на деке (без канавок/колодцев): нить спиралью
// на лице диска, без сервы.
#pragma once

// LCD 2004A без I2C: RS, E, D4..D7 (RW -> GND, V0 -> средний вывод потенциометра)
#define LCD_PINS 22, 23, 24, 25, 26, 27

// Клавиатура 4x4: 8 проводов по порядку в пины 30..37
const uint8_t ROW_PINS[4] = {30, 31, 32, 33};
const uint8_t COL_PINS[4] = {34, 35, 36, 37};

// Драйвер TMC2209 (MS1 и MS2 -> 5V: микрошаг 1/16)
#define STEP_PIN      8
#define DIR_PIN       9
#define EN_PIN       10   // активный LOW
#define BUZZER_PIN    7
#define LED_R_PIN     4   // RGB-модуль HW-479
#define LED_G_PIN     5
#define LED_B_PIN     6

// Модуль джойстика: VRx, VRy, SW (+5V и GND)
#define JOY_X_PIN    A0
#define JOY_Y_PIN    A1
#define JOY_SW_PIN   43
#define JOY_INVERT_X 0
#define JOY_INVERT_Y 0

// Датчик прутка: оптический прерыватель KY-010, пруток перекрывает луч.
// Если при заправленном прутке пишет "нет прутка", замените HIGH на LOW.
#define USE_FILAMENT_SENSOR 1
#define FILAMENT_PIN 40
#define FILAMENT_PRESENT HIGH

#define MOTOR_DIR_INVERT 0
#define STEPS_PER_REV    3200UL   // 200 шагов * 1/16
#define RPM_MIN   10
#define RPM_MAX  120

// Геометрия плоской катушки (см. models/nagra.scad): диск Ø200, hub Ø58.
#define SPOOL_HUB_MM 58.0f     // ступица
#define SPOOL_OUTER_MM 200.0f  // внешний диаметр диска
