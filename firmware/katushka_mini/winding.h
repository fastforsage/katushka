// Математика намотки на плоской катушке (Ø200 плашмя на деке, без колодцев).
// Нить лежит спиралью на лице диска: каждый оборот катушки = один виток,
// радиус витка уменьшается на filMm за оборот, начиная от внешней кромки.
#pragma once
#include <stdint.h>

// Геометрия плоской катушки (см. models/nagra.scad):
//  disc Ø200, hub Ø58 (hub radius 29), rim outer radius 100 (disc edge),
//  кольцевая зона намотки от R=29 (ступица) до R=94 (отступ от края диска).
inline float spoolHubRadiusMm()  { return 29.0f; }   // ступица Ø58
inline float spoolRimRadiusMm()  { return 94.0f; }    // виток стартует отсюда

// Радиус витка после `turn` оборотов (уменьш. на filMm за виток).
// Если виток ушел под ступицу (r <= hub), вернёт 0.
inline float turnRadiusMm(float filMm, uint16_t turn) {
  float r = spoolRimRadiusMm() - filMm * (float)turn;
  if (r <= spoolHubRadiusMm()) return 0.0f;
  return r;
}

// Окружность витка в `turn`-м витке (0, если витки нет).
inline float mmPerRev(float rim, float filMm, uint16_t turn) {
  float r = turnRadiusMm(filMm, turn);
  if (r <= 0.0f) return 0.0f;
  (void)rim;
  return 2.0f * 3.14159265f * r;
}

// Максимальная длина намотки (до ступицы).
inline float maxMeters(float filMm) {
  float rim = spoolRimRadiusMm(), hub = spoolHubRadiusMm();
  if (filMm <= 0.0f || rim <= hub) return 0.0f;
  float w = rim - hub;              // ширина кольца зоны намотки
  int turns = (int)(w / filMm);     // количество витков
  float sum = 0.0f;
  for (int t = 0; t < turns; t++) {
    float r = rim - filMm * t;
    if (r <= hub) break;
    sum += 2.0f * 3.14159265f * r;
  }
  return sum / 1000.0f;
}

// Объёмная масса прутка на метр (density в г/см3).
inline float gramsFor(float meters, float filMm, float density) {
  float r = filMm / 2.0f;
  return meters * 3.14159265f * r * r * density;
}
