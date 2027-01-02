def patch(file, old, new):
    p = "app/src/main/java/com/aly/prieres/" + file
    s = open(p, encoding="utf-8").read()
    assert old in s, "Introuvable : " + old
    open(p, "w", encoding="utf-8").write(s.replace(old, new, 1))

patch("Times.java", "static final double LAT = 49.2402, LNG = 6.9969, R = Math.PI / 180;", '''static double LAT = 49.2402, LNG = 6.9969;
static final double R = Math.PI / 180;
static void load(android.content.Context c) {
  android.content.SharedPreferences s = c.getSharedPreferences("p", 0);
  LAT = s.getFloat("lat", 49.2402f);
  LNG = s.getFloat("lng", 6.9969f);
}''')
patch("Times.java", "return Math.acos((-sin(a) - sin(LAT) * sin(dec)) / (cos(LAT) * cos(dec))) / R / 15;", "return Math.acos(Math.max(-1, Math.min(1, (-sin(a) - sin(LAT) * sin(dec)) / (cos(LAT) * cos(dec))))) / R / 15;")
patch("Alarm.java", "static void schedule(Context c) {", "static void schedule(Context c) { Times.load(c);")
patch("Main.java", "long now = System.currentTimeMillis();", "Times.load(this); long now = System.currentTimeMillis();")
patch("Main.java", 'page.addView(text("Sarrebruck", 22, WHITE), space(10));', 'TextView pv = text("📍 " + getSharedPreferences("p", 0).getString("city", "Sarrebruck") + "  ▼", 22, WHITE); pv.setOnClickListener(x -> choose()); page.addView(pv, space(10));')
patch("Main.java", "page.addView(jumua, space(14));", 'if (getSharedPreferences("p", 0).getString("city", "Sarrebruck").equalsIgnoreCase("Sarrebruck")) page.addView(jumua, space(14));')
patch("Main.java", "SensorEventListener ear =", '''double la = Math.toRadians(Times.LAT), mk = Math.toRadians(21.4225), dlon = Math.toRadians(39.8262 - Times.LNG);
double bearing = Math.toDegrees(Math.atan2(Math.sin(dlon) * Math.cos(mk), Math.cos(la) * Math.sin(mk) - Math.sin(la) * Math.cos(mk) * Math.cos(dlon))) - new android.hardware.GeomagneticField((float) Times.LAT, (float) Times.LNG, 0, System.currentTimeMillis()).getDeclination();
SensorEventListener ear =''')
patch("Main.java", "(122 - Math.toDegrees", "(bearing - Math.toDegrees")
patch("Main.java", "void qibla() {", '''void choose() {
  EditText in = new EditText(this);
  in.setHint("Ville, pays");
  new AlertDialog.Builder(this).setTitle("Choisir une ville").setView(in)
    .setPositiveButton("OK", (d, w) -> search(in.getText().toString().trim()))
    .setNegativeButton("Annuler", null).show();
}
void search(String q) {
  new Thread(() -> {
    try {
      android.location.Address a = new android.location.Geocoder(this, Locale.FRANCE).getFromLocationName(q, 1).get(0);
      getSharedPreferences("p", 0).edit().putFloat("lat", (float) a.getLatitude()).putFloat("lng", (float) a.getLongitude()).putString("city", q).apply();
      runOnUiThread(() -> recreate());
    } catch (Exception e) {
      runOnUiThread(() -> Toast.makeText(this, "Ville introuvable, vérifiez Internet", Toast.LENGTH_LONG).show());
    }
  }).start();
}
void qibla() {''')
import os
os.makedirs("app/src/main/res/values", exist_ok=True)
open("app/src/main/res/values/styles.xml", "w").write('<resources><style name="Cal" parent="@android:style/Theme.Material"><item name="android:colorControlActivated">#3D6FA5</item><item name="android:textColorPrimaryInverse">#FFFFFF</item></style></resources>')
patch("Main.java", "new CalendarView(this)", "new CalendarView(new android.view.ContextThemeWrapper(this, R.style.Cal))")
patch("Main.java", "button(l[0], GOLD, CARD)", 'button((l[0].equals("Coran") ? "📖" : l[0].equals("Douas") ? "🤲" : "📜") + (char) 10 + l[0], GOLD, CARD)')
patch("Main.java", 'button("Qibla", GOLD, CARD)', 'button("🕋" + (char) 10 + "Qibla", GOLD, CARD)')
