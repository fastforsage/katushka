// Заглушки Arduino для симуляции мини-версии на ПК.
#pragma once
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <string>
using std::asin;
#define HIGH 1
#define LOW 0
#define INPUT 0
#define OUTPUT 1
#define INPUT_PULLUP 2
#define A0 54
#define A1 55
int analogRead(int);
#define F_CPU 16000000UL
#define _BV(x) (1 << (x))
#define WGM21 1
#define WGM22 2
#define CS21 1
#define OCIE2B 1
#define ISR(v) void v()
#define min(a, b) ((a) < (b) ? (a) : (b))
#define max(a, b) ((a) > (b) ? (a) : (b))
#define constrain(x, a, b) ((x) < (a) ? (a) : (x) > (b) ? (b) : (x))
static int TCCR2A, TCCR2B, OCR2B, TIMSK2;
void pinMode(int, int);
void digitalWrite(int, int);
int digitalRead(int);
uint32_t millis();
void delay(uint32_t);
inline void delayMicroseconds(int) {}
inline void noInterrupts() {}
inline void interrupts() {}
inline void tone(int, int, int) {}
inline char *dtostrf(double v, int w, int p, char *s) { std::sprintf(s, "%*.*f", w, p, v); return s; }
