// Редизайн «Nagra» — винтажная студийная дека. Эскиз-макет.
// z = 0 — низ шасси. Катушки лежат плашмя ПОЛНОСТЬЮ в контуре деки, без канавок/колодцев.
// Плоский корпус-плита: 520 x 245 x 52 мм, катушки Ø200 поверх деки, оси на 260 мм.
// Пульт — наклонная панель под 30° спереди. Нить — по поверхности деки в gap между
// катушками; натяжители — пассивные посты; намотка — спираль на лице диска.
// Цвета: щёчки — Wood PLA (коричневый), дека+панель — светло-серый,
// поддон/рамки/ручки — чёрный. Электроника под базой: show="elec".

part = "assembly"; // [assembly]
show = "all";      // all | chassis | deck | hubs | controls | spools | elec

$fn = 72;
e = 0.01;

// --- Габариты ---
X0 = -110; L = 520; D = 245; H = 52;
axis_y = 20;                             // ось катушек (плоские диски, y=20: диск 200x245)
spool_d = 200;
hub_d = 58;
hub_hole = 8.3;
src_x = 260;                              // межосевое расстояние катушек
sp_x = [150 - src_x / 2, 150 + src_x / 2]; // [20, 280]

// --- Конструкция (z) ---
base_t = 6;
deck_t = H - base_t;                      // 46 мм

// Передняя наклонная панель: фронт (y=-D/2) низкий (z=20), задний (y=-78) — 52
panel_bot_y = -D/2;
panel_top_y = -78;
panel_w = 230;

// --- Диски и катушки ---
spool_d_h = 5;            // толщина диска
rim_lip_h = 6;            // высота канта обода
hub_h = 10;               // высота ступицы
spool_z = H;              // диск лежит на деке
knurl_d = 64;
knurl_d_inner = 54;

// --- Тракт нити: натяжители и датчик на поверхности деки ---
posts_x = [150, 168];     // натяжители в gap между катушками
post_y = 20;
sensor_x = 126;           // датчик KY-010 в gap у кромки левой катушки

// ============================================================================
// --- Нижняя плита + передняя скошенная панель ---
module chassis() {
  color("#1c1c22") translate([X0, -D/2, 0]) cube([L, D, base_t]);
}

module front_wedge() {
  color("#c9cacd") hull() {
    translate([X0, panel_bot_y, base_t]) cube([L, 2, 14]);
    translate([X0, panel_top_y, base_t + 14]) cube([L, 2, H - base_t - 14]);
  }
}

module deck() {
  color("#c9cacd") difference() {
    union() {
      translate([X0, -D/2, base_t]) cube([L, D, 20 - base_t]);
      translate([X0, panel_top_y, 20]) cube([L, D/2 - panel_top_y, H - 20]);
      for (x = [X0 + L/3, X0 + 2*L/3])
        translate([x - 2, panel_top_y, 22]) cube([4, D/2 - panel_top_y, H - 30]);
    }
  }
}

// Передний клин: наклонная поверхность пульта
slope_a = atan2(H - 20, panel_top_y - panel_bot_y);   // ~35.7°
slope_mid = norm([panel_top_y - panel_bot_y, H - 20]) / 2;
sm_y = panel_bot_y + slope_mid * cos(slope_a);
sm_z = 20 + slope_mid * sin(slope_a);

module on_slope(x) {
  translate([x, sm_y, sm_z]) rotate([slope_a, 0, 0]) translate([0, 0, 0.8]) children();
}

// LCD 2004A: чёрная рамка 102×48 + стекло 98×40
module lcd_block() {
  color("#22222a") translate([-51, -24, 0]) cube([102, 48, 2]);
  color("#12333a") translate([-49, -20, 2]) cube([98, 40, 1]);
}

// RGB-индикатор в квадратном окошке + три огонька R/G/B
module rgb_window() {
  color("#22222a") difference() {
    translate([-8, -8, 0]) cube([16, 16, 2]);
    translate([-6, -6, 1]) cube([12, 12, 2]);
  }
  color("#ff3b30") translate([-4, 0, 1]) cylinder(d = 3.5, h = 1.2);
  color("#34c759") translate([0, 0, 1]) cylinder(d = 3.5, h = 1.2);
  color("#0a84ff") translate([4, 0, 1]) cylinder(d = 3.5, h = 1.2);
}

// Кнопка питания
module power_btn() {
  color("#c9cacd") cylinder(d = 12, h = 1.5);
  color("#22222a") translate([0, 0, 1.5]) cylinder(d = 9, h = 2.5);
}

// Джойстик — точёная ручка в стиле регулятора Nagra
module joystick() {
  color("#22222a") {
    cylinder(d = 26, h = 2);
    translate([0, 0, 2]) cylinder(d = 20, h = 7);
  }
  color("#c9cacd") translate([0, 0, 9]) cylinder(d = 14, h = 3);
  color("#22222a") translate([0, 0, 12]) sphere(d = 13);
}

// Клавиатура 4×4
module keyboard() {
  color("#8f9096") translate([-20, -22, 0]) cube([40, 44, 1.5]);
  color("#2a2a30") for (i = [0:3], j = [0:3])
    translate([-12.75 + i * 8.5, -12.75 + j * 8.5, 1.5]) cube([7, 7, 2]);
}

module controls() {
  on_slope(86) lcd_block();
  on_slope(152) rgb_window();
  on_slope(174) power_btn();
  on_slope(200) joystick();
  on_slope(240) keyboard();
}

// --- NAB-хаб ---
module hub() {
  color("#22222a") difference() {
    union() {
      for (a = [0:10:350]) rotate([0, 0, a]) translate([knurl_d/2 - 3, 0, 0]) cylinder(d = 5.5, h = hub_h);
      cylinder(d = knurl_d_inner, h = hub_h);
      for (a = [0, 120, 240]) rotate([0, 0, a]) translate([hub_d/2 - 8, 0, 0]) cube([14, 9, hub_h - 2]);
      translate([0, 0, hub_h]) cylinder(d1 = hub_d, d2 = hub_d - 8, h = 4);
    }
    translate([0, 0, -e]) cylinder(d = hub_hole, h = hub_h + 6);
  }
}

// --- Плоский диск Ø200: диск 5 мм + кант обода 6 мм + ступица с bore Ø8.3 ---
module spool() {
  color("#e6e3dc") difference() {
    union() {
      cylinder(d = spool_d, h = spool_d_h);                     // диск
      difference() {
        cylinder(d = spool_d, h = spool_d_h + rim_lip_h);
        translate([0, 0, -e]) cylinder(d = spool_d - 12, h = spool_d_h + rim_lip_h + 1);
      }
      translate([0, 0, spool_d_h]) cylinder(d = hub_d, h = hub_h);
      translate([0, 0, spool_d_h + hub_h]) cylinder(d1 = hub_d, d2 = hub_d - 8, h = 4);
    }
    translate([0, 0, -e]) cylinder(d = hub_hole, h = spool_d_h + hub_h + 6);
  }
}

// --- Боковые щёчки ---
module cheek() {
  color("#6b4a2e") translate([0, -D/2, 0]) cube([10, D, H + 12]);
}

// --- Пассивный натяжитель: низкое ребро с щелью, нить проходит под ним ---
module post(x) {
  color("#8f9096") difference() {
    union() {
      translate([x - 8, post_y - 8, H]) cube([16, 16, 3]);
      translate([x - 4, post_y - 3, H + 3]) cube([8, 6, 3]);
    }
    translate([x - 0.8, post_y - 4, H - e]) cube([1.6, 8, 6]);
  }
}

// --- Датчик KY-010 у кромки катушки (малый блок + светодиоды) ---
module sensor_block(x) {
  color("#22222a") translate([x - 6, post_y - 4, H]) cube([12, 8, 3]);
  color("#ff3b30") translate([x - 3, post_y - 1, H + 3]) cylinder(d = 2, h = 1);
  color("#34c759") translate([x + 3, post_y - 1, H + 3]) cylinder(d = 2, h = 1);
}

// --- Габарит электроники под базой (шилд 160x100 + высота стека ~20 мм) ---
module elec_envelope() {
  color("#2e7d32", 0.45) translate([150 - 80, -50, -20]) cube([160, 100, 20]);
}

// --- Нить на деке: линия вдоль gap + стрелки направления ---
module thread() {
  color("#22222a") {
    translate([sp_x[0] + spool_d/2, post_y, H + 1.2])
      cube([sp_x[1] - spool_d/2 - (sp_x[0] + spool_d/2), 2, 2]);
  }
  // направление намотки: от левой катушки вправо к приёмнику
  translate([(sp_x[0] + spool_d/2 + sp_x[1] - spool_d/2) / 2 - 6, post_y + 4, H + 1.6])
    linear_extrude(height = 1.5) polygon(points = [[-8, 0], [8, 4], [-8, 8]]);
}

// ============================================================================
module all_chassis() {
  chassis();
  front_wedge();
  deck();
  if (show == "all" || show == "hubs") for (x = sp_x) translate([x, axis_y, spool_z + spool_d_h]) hub();
  if (show == "all" || show == "spools") for (x = sp_x) translate([x, axis_y, spool_z]) spool();
  if (show == "all" || show == "controls") controls();
  if (show == "all" || show == "deck") {
    for (x = posts_x) post(x);
    sensor_block(sensor_x);
    thread();
  }
  if (show == "all") {
    translate([X0 + 1, 0, 0]) cheek();
    translate([X0 + L - 11, 0, 0]) cheek();
  }
  if (show == "elec") elec_envelope();
}

if (part == "assembly") all_chassis();
