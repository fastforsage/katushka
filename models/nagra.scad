// Редизайн «Nagra» — винтажная студийная дека. Эскиз-макет (геометрия уточняется примеркой).
// z = 0 — низ шасси. Катушки лежат плашмя ПОЛНОСТЬЮ в контуре деки (без свесов).
// Плоский корпус-плита: 520 x 245 x 52 мм, катушки Ø200 поверх деки, оси на 260 мм.
// Пульт — наклонная панель под 30° спереди. Протяжка нити — канавкой в деке, под катушками.
// Цвета по решению: щёчки — Wood PLA (коричневый), дека+панель — светло-серый,
// поддон/рамки/ручки — чёрный. Электроника (шилд 160x100) — под базой: show="elec".

part = "assembly"; // [assembly]
show = "all";      // all | chassis | deck | hubs | controls | spools | elec

$fn = 72;
e = 0.01;

// --- Габариты ---
X0 = -110; L = 520; D = 245; H = 52;
axis_y = 20;                                  // ось катушки: катушка целиком в контуре
spool_d = 200;
table_d = 130;
well_d = 204;
hub_d = 58;
hub_hole = 8.3;
src_x = 260;                                    // межосевое расстояние катушек
sp_x = [150 - src_x / 2, 150 + src_x / 2];       // оси катушек симметрично центру деки

// --- Конструкция (z) ---
base_t = 6;
deck_t = H - base_t;          // 46 мм
well_depth = 12;
well_z = base_t + deck_t - well_depth;   // низ колодца = 40

// Передняя наклонная панель: фронт (y=-D/2) низкий (z=20), задний (y=-78) — 52
panel_bot_y = -D/2;
panel_top_y = -78;
panel_w = 230;

// --- Диски и катушки ---
table_h = 6;
spool_h = 62;
spool_z = H;

// --- NAB-хаб ---
hub_h = 10;
knurl_d = 64;
knurl_d_inner = 54;

// --- Тракт нити: канавка в деке под катушками, натяжители заподлицо ---
posts_x = [80, 220];                             // под внутренними кромками катушек
post_y = 20;
groove_w = 16;
groove_d = 6;                                       // глубина канавки в деке

// ==========================================================
// --- Нижняя плита + передняя скошенная панель ---
module chassis() {
  color("#1c1c22") translate([X0, -D/2, 0]) cube([L, D, base_t]);
}

// --- Передний клин (наклонная зона пульта): по цветовой схеме он светло-серый,
//     как дека и панель, а не чёрный как поддон ---
module front_wedge() {
  color("#c9cacd") hull() {
    translate([X0, panel_bot_y, base_t]) cube([L, 2, 14]);
    translate([X0, panel_top_y, base_t + 14]) cube([L, 2, H - base_t - 14]);
  }
}

// --- Верхняя дека с колодцами ---
module deck() {
  color("#c9cacd") difference() {
    union() {
      // нижняя часть деки, на всю глубину
      translate([X0, -D/2, base_t]) cube([L, D, 20 - base_t]);
      // верхняя часть деки — только позади наклонной панели
      translate([X0, panel_top_y, 20]) cube([L, D/2 - panel_top_y, H - 20]);
      // декоративные молдинги по стыкам
      for (x = [X0 + L/3, X0 + 2*L/3])
        translate([x - 2, panel_top_y, 22]) cube([4, D/2 - panel_top_y, H - 30]);
    }
    // колодцы под катушки
    for (x = sp_x)
      translate([x, axis_y, base_t]) cylinder(d = well_d, h = well_depth + 1);
    // протяжка нити: канавка в верхней кромке деки, проходит ПОД катушками
    translate([sp_x[0], post_y - groove_w / 2, H - groove_d])
      cube([sp_x[1] - sp_x[0], groove_w, groove_d + e]);
  }
}

// --- Панель (наклонная; по решению цвет деки — светло-серый) ---
// Наклонная поверхность пульта = front_wedge(); элементы управления кладутся
// на неё через on_slope(x): rotate([slope_a,0,0]) в точке середины скоса.
slope_a = atan2(H - 20, panel_top_y - panel_bot_y);      // угол скоса ~35.7°
slope_mid = norm([panel_top_y - panel_bot_y, H - 20]) / 2;
sm_y = panel_bot_y + slope_mid * cos(slope_a);
sm_z = 20 + slope_mid * sin(slope_a);

module on_slope(x) {
  // +0.8 по нормали: нижняя плоскость элемента не совпадает с плоскостью клина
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

// Кнопка питания: серебристое кольцо + чёрная кнопка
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

// Клавиатура 4×4 под алюминиево-серой маской, клавиши квадратные
module keyboard() {
  color("#8f9096") translate([-20, -22, 0]) cube([40, 44, 1.5]);
  color("#2a2a30") for (i = [0:3], j = [0:3])
    translate([-12.75 + i * 8.5, -12.75 + j * 8.5, 1.5]) cube([7, 7, 2]);
}

// Раскладка пульта слева направо: LCD, окошко RGB, кнопка, джойстик, клавиатура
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

// --- Диск turntable ---
module turntable() {
  color("#8f9096") difference() {
    union() {
      cylinder(d = table_d, h = table_h);
      translate([0, 0, table_h]) cylinder(d = 52, h = 8);
    }
    translate([0, 0, -e]) cylinder(d = 8.3, h = table_h + 12);
  }
}

// --- Катушка ---
module spool() {
  color("#e6e3dc") difference() {
    union() {
      for (z = [0, spool_h - 4]) translate([0, 0, z]) cylinder(d = spool_d, h = 4);
      cylinder(d = 95, h = spool_h);
      translate([0, 0, spool_h - 6]) cylinder(d = 95, h = 6);
    }
    translate([0, 0, -1]) cylinder(d = 52.5, h = spool_h + 1.5);
  }
}

// --- Боковые щёчки ---
module cheek() {
  color("#6b4a2e") translate([0, -D/2, 0]) cube([10, D, H + 12]);
}

// --- Стойка-натяжитель: низкая, сидит в канавке деки (не выше катушки) ---
module post(x) {
  color("#c9cacd") difference() {
    union() {
      translate([x - 8, post_y - 8, H - groove_d]) cube([16, 16, groove_d + 2]);
      translate([x - 5, post_y - 5, H + 2]) cube([10, 10, 4]);
      translate([x - 5, post_y - 9, H + 6]) cube([10, 2, 2.5]);
    }
    translate([x, post_y, H - groove_d - e]) cylinder(d = 2.5, h = groove_d + 8);
  }
}

// --- Габарит электроники под базой (шилд 160x100 + высота стека ~20 мм) ---
module elec_envelope() {
  color("#2e7d32", 0.45) translate([150 - 80, -50, -20]) cube([160, 100, 20]);
}

// ==========================================================
module all_chassis() {
  chassis();
  front_wedge();
  deck();
  if (show == "all" || show == "hubs") for (x = sp_x) translate([x, axis_y, spool_z + spool_h - 4]) hub();
  if (show == "all" || show == "spools") for (x = sp_x) {
    translate([x, axis_y, well_z]) turntable();
    translate([x, axis_y, spool_z]) spool();
  }
  if (show == "all" || show == "controls") controls();
  if (show == "all" || show == "deck") for (x = posts_x) post(x);
  if (show == "all") {
    translate([X0 + 1, 0, 0]) cheek();
    translate([X0 + L - 11, 0, 0]) cheek();
  }
  if (show == "elec") elec_envelope();
}

if (part == "assembly") all_chassis();
