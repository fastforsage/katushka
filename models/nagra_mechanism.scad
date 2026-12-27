// План механизма натяжки и намотки «Nagra» — вид сверху (без подписей).
// Рендер: DISPLAY=:99 openscad -o docs/nagra/mechanism_top.png \
//   models/nagra_mechanism.scad --camera 150,0,900,150,0,0 --viewall --imgsize 1800,850

$fn = 96;
e = 0.01;

// --- Габариты (совпадают с nagra.scad) ---
X0 = -110; L = 520; D = 245;
axis_y = 20;
sp_x = [20, 280];                  // оси катушек: слева приёмная, справа источник
post_x = [80, 220];                // натяжители в канавке
groove_w = 16;
groove_y = 20;
servo_pivot_x = 150;               // серва под деку, прорезь в центре
arm_l = 50;                        // ARM_MM из config.h
eyelet_x = servo_pivot_x - arm_l;  // глазок рычага (x=100)
sensor_x = 55;                     // стойка-глазок KY-010
spool_a = 0.55;

// --- Цвета ---
deck_c = "#c9cacd";
black_c = "#22222a";
gray_c = "#8f9096";
groove_c = "#1c1c22";
spool_c = "#e6e3dc";
thread_c = "#e07b39";
accent_c = "#0a84ff";

// =============================================================
module deck_base() {
  color(deck_c) difference() {
    translate([X0, -D/2, 0]) cube([L, D, 8]);
    for (x = sp_x) translate([x, axis_y, -e]) cylinder(d = 204, h = 9);
  }
}

module groove() {
  color(groove_c) translate([sp_x[0], groove_y - groove_w/2, 8.05])
    cube([sp_x[1] - sp_x[0], groove_w, 2.2]);
}

module turntable_view(x) {
  color(gray_c) translate([x, axis_y, 8.1]) cylinder(d = 130, h = 2.5);
  color(black_c) translate([x, axis_y, 10.65]) cylinder(d = 9, h = 2);
}

module spool_view(x) {
  // внешний край катушки (тёмная окантовка)
  color(groove_c, 0.85) translate([x, axis_y, 8.05]) difference() {
    cylinder(d = 200, h = 2.4);
    translate([0, 0, -e]) cylinder(d = 192, h = 2.4);
  }
  // обод: кольцо Ø192 -> Ø92
  color(spool_c, 0.95) translate([x, axis_y, 8.05]) difference() {
    cylinder(d = 192, h = 3);
    translate([0, 0, -e]) cylinder(d = 92, h = 3.2);
  }
  // внутренний край
  color(groove_c, 0.85) translate([x, axis_y, 11.05]) difference() {
    cylinder(d = 92, h = 1.5);
    translate([0, 0, -e]) cylinder(d = 86, h = 1.7);
  }
}

module tensioner(x) {
  color(black_c) translate([x - 8, groove_y - 8, 9.6]) cube([16, 16, 4.5]);
  // крышка — два крылышка с V-вырезом посередине
  color(deck_c) {
    translate([x - 5, groove_y - 5, 14.1]) cube([10, 3.1, 3]);   // нижнее крылышко
    translate([x - 5, groove_y + 1.9, 14.1]) cube([10, 3.1, 3]);  // верхнее крылышко
  }
  // тёмная канавка + пруток, лежащий в ней
  color(groove_c) translate([x - 5, groove_y - 1.9, 14.1]) cube([10, 3.8, 1.2]);
  color(thread_c) translate([x - 6, groove_y - 1.5, 14.4]) cube([12, 3.0, 2.2]);
}

module arm_slot() {
  color("#e8e6df") translate([servo_pivot_x - 15, groove_y - 13, 8.02]) cube([30, 26, 0.9]);
}

module servo_arm() {
  color(black_c) translate([servo_pivot_x, groove_y, 12.4])
    difference() {
      hull() {
        cylinder(d = 13, h = 2.6);
        translate([eyelet_x - servo_pivot_x, 0, 0]) cylinder(d = 10.5, h = 2.6);
      }
      translate([0, 0, -e]) cylinder(d = 7.4, h = 3);
      translate([eyelet_x - servo_pivot_x, 0, -e]) cylinder(d = 3.2, h = 3.5);
    }
  color(accent_c) translate([eyelet_x, groove_y, 15.1]) cylinder(d = 3.6, h = 1.4);
}

module sensor_post() {
  color(black_c) translate([sensor_x - 4, groove_y - 10, 9.4]) cube([8, 20, 5]);
  color(black_c) translate([sensor_x - 4, groove_y - 2.4, 14.4]) cube([8, 4.8, 2.6]);
  color("#e74c3c", 0.85) translate([sensor_x - 0.8, groove_y - 12, 12.6])
    rotate([90, 0, 0]) cylinder(d = 1.6, h = 24);
}

// Пруток 175 мкм: источник (справа) -> натяжитель 220 -> глазок -> натяжитель 80 -> датчик -> приёмная
module filament_path() {
  color(thread_c) {
    // сегмент 1: источник (правая катушка) -> глазок (проходит натяжитель 220)
    translate([eyelet_x, groove_y - 2.0, 9.4]) cube([235 - eyelet_x, 4.0, 4.0]);
    // сегмент 2: глазок -> приёмная катушка (проходит натяжитель 80 и датчик 55)
    translate([35, groove_y - 2.0, 9.4]) cube([eyelet_x - 35, 4.0, 4.0]);
  }
}

module arrow(x, ang, c) {
  translate([x, groove_y, 12.2]) rotate([0, 0, ang])
    color(c) translate([0, 0, -1.2]) linear_extrude(height = 2.4)
      polygon(points = [[-9, -6.5], [10, 0], [-9, 6.5]]);
}

module mechanism() {
  union() {
    deck_base();
  groove();
  arm_slot();
    for (x = sp_x) {
      turntable_view(x);
      spool_view(x);
    }
    for (x = post_x) tensioner(x);
    servo_arm();
    sensor_post();
    filament_path();
    arrow(215, 180, thread_c);
    arrow(70, 180, thread_c);
  }
}

mechanism();
