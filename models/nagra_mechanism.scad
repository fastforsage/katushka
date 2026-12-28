// План механизма натяжки и намотки «Nagra» — вид сверху (без подписей).
// Рендер: DISPLAY=:99 openscad -o docs/nagra/mechanism_top.png \
//   models/nagra_mechanism.scad --camera 150,0,900,150,0,0 --viewall --imgsize 1800,850

$fn = 96;
e = 0.01;

// --- Габариты ---
X0 = -110; L = 520; D = 245;
axis_y = 20;
sp_x = [20, 280];                 // оси катушек (плоские диски)
spool_d = 200;
hub_d = 58;
posts_x = [150, 168];             // натяжители в gap
sensor_x = 126;                   // датчик KY-010 в gap у кромки левой катушки

// --- Цвета ---
deck_c = "#c9cacd";
black_c = "#22222a";
gray_c = "#8f9096";
spool_c = "#e6e3dc";
thread_c = "#e07b39";
accent_c = "#0a84ff";

// =============================================================
module deck_base() {
  color(deck_c) translate([X0, -D/2, 0]) cube([L, D, 8]);
}

module spool_view(x) {
  // обод (тёмная окантовка)
  color("#d6d2c8", 0.97) translate([x, axis_y, 8.05]) difference() {
    cylinder(d = spool_d, h = 3);
    translate([0, 0, -e]) cylinder(d = spool_d - 12, h = 3.2);
  }
  // ступица + bore
  color(gray_c) translate([x, axis_y, 8.05]) cylinder(d = hub_d, h = 2.5);
  color(black_c) translate([x, axis_y, 10.6]) cylinder(d = 8.3, h = 1.2);
}

module tensioner(x) {
  color(black_c) translate([x - 8, axis_y - 8, 8.1]) cube([16, 16, 3.2]);
  color(deck_c) {
    translate([x - 4, axis_y - 7.5, 11.3]) cube([8, 3.4, 2.6]);
    translate([x - 4, axis_y + 4.1, 11.3]) cube([8, 3.4, 2.6]);
  }
  color("#f0ede6") translate([x - 4, axis_y - 1.3, 11.5]) cube([8, 2.6, 1.8]);
}

module sensor_block() {
  color(black_c) translate([sensor_x - 6, axis_y - 4, 8.1]) cube([12, 8, 3]);
  color("#e74c3c") translate([sensor_x - 1.5, axis_y, 11.2]) cylinder(d = 2.2, h = 1.4);
}

// Пруток 1.75 мм: справа (источник) -> натяжитель 168 -> натяжитель 150 -> датчик -> слева (приёмник)
module filament_path() {
  color(thread_c) {
    translate([sp_x[0] + spool_d/2, axis_y - 1.0, 9.2])
      cube([sp_x[1] - spool_d/2 - (sp_x[0] + spool_d/2), 2.0, 2.0]);
  }
}

module arrow(x, ang, c) {
  translate([x, axis_y + 6, 10.6]) rotate([0, 0, ang])
    color(c) translate([0, 0, -1.2]) linear_extrude(height = 2.4)
      polygon(points = [[-9, -6.5], [10, 0], [-9, 6.5]]);
}

module mechanism() {
  union() {
    deck_base();
    for (x = sp_x) spool_view(x);
    for (x = posts_x) tensioner(x);
    sensor_block();
    filament_path();
    arrow(160, 180, thread_c);
  }
}

mechanism();
