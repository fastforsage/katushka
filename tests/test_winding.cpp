// g++ -std=c++11 tests/test_winding.cpp -o /tmp/t && /tmp/t
#include <cassert>
#include <cmath>
#include <cstdio>
#include "../firmware/katushka_mini/winding.h"

int main() {
  // Радиус витка убывает на filMm за оборот катушки
  const float fil = 1.75f;
  assert(std::fabs(turnRadiusMm(fil, 0) - 94.0f) < 1e-3);
  assert(std::fabs(turnRadiusMm(fil, 1) - 92.25f) < 1e-3);
  assert(std::fabs(turnRadiusMm(fil, 10) - 76.5f) < 1e-3);
  // витка не должно быть, если радиус ниже ступицы (29 мм)
  assert(std::fabs(turnRadiusMm(fil, 34) - 34.5f) < 1e-3);
  assert(std::fabs(turnRadiusMm(fil, 37) - 29.25f) < 1e-3);
  assert(turnRadiusMm(fil, 38) == 0.0f);   // 94 - 66.5 = 27.5 <= 29

  // окружность витка уменьшается с радиусом
  float c0 = mmPerRev(0.0f, fil, 0);
  float c10 = mmPerRev(0.0f, fil, 10);
  assert(c0 > c10);
  assert(std::fabs(c0 - 2.0f * 3.14159265f * 94.0f) < 1e-3);

  // ёмкость катушки ~14.5 м при 1.75 мм
  float cap = maxMeters(1.75f);
  assert(cap > 13.0f && cap < 16.0f);

  // 330 м PLA 1.75 — около килограмма
  float g = gramsFor(330, 1.75f, 1.24f);
  assert(g > 970 && g < 1010);

  puts("OK");
}
