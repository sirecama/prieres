
import os, re, json
base = "app/src/main/java/com/aly/prieres/"

def patch(file, old, new):
    s = open(base + file, encoding="utf-8").read()
    assert old in s, "Introuvable : " + old
    open(base + file, "w", encoding="utf-8").write(s.replace(old, new, 1))

def rep(file, old, new):
    s = open(base + file, encoding="utf-8").read().replace(old, new)
    open(base + file, "w", encoding="utf-8").write(s)

# Ville
patch("Times.java", "static final double LAT = 49.2402, LNG = 6.9969, R = Math.PI / 180;", '''static double LAT = 49.2402, LNG = 6.9969;
static final double R = Math.PI / 180;
static void load(android.content.Context c) {
  android.content.SharedPreferences s = c.getSharedPreferences("p", 0);
  LAT = s.getFloat("lat", 49.2402f);
  LNG = s.getFloat("lng", 6.9969f);
}''')
patch("Times.java", "return Math.acos((-sin(a) - sin(LAT) * sin(dec)) / (cos(LAT) * cos(dec))) / R / 15;", "return Math.acos(Math.max(-1, Math.min(1, (-sin(a) - sin(LAT) * sin(dec)) / (cos(LAT) * cos(dec))))) / R / 15;")
patch("Alarm.java", "static void schedule(Context c) {", "static void schedule(Context c) { Times.load(c);")
patch("Main.java", "long now = System.currentTimeMillis();", "Times.load(this); Lang.load(this); long now = System.currentTimeMillis();")
patch("Main.java", 'page.addView(text("Sarrebruck", 22, WHITE), space(10));', 'TextView pv = text("📍 " + getSharedPreferences("p", 0).getString("city", "Sarrebruck") + "  ▼", 22, WHITE); pv.setOnClickListener(x -> choose()); page.addView(pv, space(10));')
patch("Main.java", "page.addView(jumua, space(14));", "if (Math.abs(Times.LAT - 49.24) < 0.1 && Math.abs(Times.LNG - 6.99) < 0.15) page.addView(jumua, space(14));")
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

# Qibla verte
patch("Main.java", "SensorEventListener ear =", '''double la = Math.toRadians(Times.LAT), mk = Math.toRadians(21.4225), dlon = Math.toRadians(39.8262 - Times.LNG);
double bearing = Math.toDegrees(Math.atan2(Math.sin(dlon) * Math.cos(mk), Math.cos(la) * Math.sin(mk) - Math.sin(la) * Math.cos(mk) * Math.cos(dlon))) - new android.hardware.GeomagneticField((float) Times.LAT, (float) Times.LNG, 0, System.currentTimeMillis()).getDeclination();
SensorEventListener ear =''')
patch("Main.java", "arrow.setRotation((float) (122 - Math.toDegrees(o[0])));", "arrow.setRotation((float) (bearing - Math.toDegrees(o[0]))); boolean ok = Math.abs(((arrow.getRotation() % 360) + 540) % 360 - 180) < 5; ring.setColor(ok ? 0xFF1E8449 : CARD); ring.setStroke(dp(8), ok ? 0xFF2ECC71 : GOLD);")

# Calendrier
os.makedirs("app/src/main/res/values", exist_ok=True)
open("app/src/main/res/values/styles.xml", "w").write('<resources><style name="Cal" parent="@android:style/Theme.Material"><item name="android:colorControlActivated">#3D6FA5</item><item name="android:textColorPrimaryInverse">#FFFFFF</item></style></resources>')
patch("Main.java", "new CalendarView(this)", "new CalendarView(new android.view.ContextThemeWrapper(this, R.style.Cal))")

# Images en bas et Reglages
patch("Main.java", "TextView btn = button(l[0], GOLD, CARD);", 'TextView btn = button(l[0].equals("Coran") ? "📖" : l[0].equals("Douas") ? "🤲" : "📜", GOLD, CARD); btn.setTextSize(30);')
patch("Main.java", 'TextView qb = button("Qibla", GOLD, CARD);', 'TextView qb = button("🕋", GOLD, CARD); qb.setTextSize(30);')
patch("Main.java", "page.addView(bar, space(14));", 'TextView gear = button("⚙️", GOLD, CARD); gear.setTextSize(30); gear.setOnClickListener(x -> new AlertDialog.Builder(this).setTitle("🌐").setItems(new String[]{"Français", "العربية", "Deutsch", "English"}, (dg, i) -> { getSharedPreferences("p", 0).edit().putString("lang", new String[]{"fr", "ar", "de", "en"}[i]).apply(); recreate(); }).show()); bar.addView(gear, part()); page.addView(bar, space(14));')

# Langues
rows = [
 ("Prières","Gebete","Prayers","الصلوات"), ("Calendrier","Kalender","Calendar","التقويم"),
 ("À venir","Demnächst","Upcoming","القادم"), (" dans"," in"," in"," بعد"),
 ("Fajr","Fadschr","Fajr","الفجر"), ("Chourouk","Sonnenaufgang","Sunrise","الشروق"),
 ("Dhuhr","Dhuhr","Dhuhr","الظهر"), ("Asr","Asr","Asr","العصر"),
 ("Maghrib","Maghrib","Maghrib","المغرب"), ("Isha","Ischa","Isha","العشاء"),
 ("Qibla","Qibla","Qibla","القبلة"), ("Jumu'a","Freitagsgebet","Jumu'ah","الجمعة"),
 ("Sarrebruck","Saarbrücken","Saarbrücken","ساربروكن"),
 ("Choisir une ville","Stadt wählen","Choose a city","اختر مدينة"),
 ("Ville, pays","Stadt, Land","City, country","المدينة، البلد"),
 ("Annuler","Abbrechen","Cancel","إلغاء"),
 ("Ville introuvable, vérifiez Internet","Stadt nicht gefunden, Internet prüfen","City not found, check Internet","المدينة غير موجودة، تحقق من الإنترنت"),
 ("Notification : ","Benachrichtigung: ","Notification: ","الإشعار: "),
 ("Toutes silencieuses","Alle stumm","All silent","كلها صامتة"),
 ("Toutes par défaut","Alle Standard","All default","كلها افتراضية"),
 ("Silencieux","Stumm","Silent","صامت"), ("Par défaut","Standard","Default","افتراضي"),
 ("C'est l'heure de ","Es ist Zeit für ","It is time for ","حان وقت "),
 ("Posez le téléphone à plat. Quand la Kaaba est en haut, vous êtes face à la Qibla.","Handy flach halten. Ist die Kaaba oben, stehen Sie zur Qibla.","Hold the phone flat. When the Kaaba is on top, you face the Qibla.","ضع الهاتف أفقياً. عندما تكون الكعبة في الأعلى فأنت باتجاه القبلة."),
 ("Début du Ramadan","Beginn des Ramadan","Start of Ramadan","بداية رمضان"),
 ("Aïd al-Fitr","Eid al-Fitr","Eid al-Fitr","عيد الفطر"), ("Aïd al-Adha","Eid al-Adha","Eid al-Adha","عيد الأضحى"),
 ("Jour d'Arafat","Tag von Arafat","Day of Arafah","يوم عرفة"),
 ("Nouvel an hégirien","Islamisches Neujahr","Islamic New Year","رأس السنة الهجرية"),
 ("Dates indicatives, à confirmer par la mosquée.","Daten ohne Gewähr, bitte mit der Moschee prüfen.","Dates are estimates, check with your mosque.","تواريخ تقريبية، يرجى التأكد من المسجد."),
 ("Rajab","Radschab","Rajab","رجب"), ("Chaabane","Schaban","Shaban","شعبان"),
 ("Ramadan","Ramadan","Ramadan","رمضان"), ("Chawwal","Schawwal","Shawwal","شوال"),
]
rows.sort(key=lambda r: len(r[0]), reverse=True)
table = ",".join("{" + ",".join(json.dumps(x, ensure_ascii=False) for x in r) + "}" for r in rows)
java = '''package com.aly.prieres;
import java.util.Locale;
class Lang {
  static String code = "fr";
  static final String[][] T = {TABLE};
  static void load(android.content.Context c) { code = c.getSharedPreferences("p", 0).getString("lang", "fr"); }
  static String tr(String s) {
    int col = code.equals("de") ? 1 : code.equals("en") ? 2 : code.equals("ar") ? 3 : 0;
    if (col > 0) for (String[] r : T) s = s.replace(r[0], r[col]);
    return s;
  }
  static Locale locale() {
    return code.equals("de") ? Locale.GERMANY : code.equals("en") ? Locale.UK : code.equals("ar") ? new Locale("ar") : Locale.FRANCE;
  }
}
'''.replace("TABLE", table)
open(base + "Lang.java", "w", encoding="utf-8").write(java)

s = open(base + "Main.java", encoding="utf-8").read()
s = re.sub(r'setTitle\(("[^"]*")\)', r'setTitle(Lang.tr(\1))', s)
open(base + "Main.java", "w", encoding="utf-8").write(s)
rep("Main.java", 'setTitle("Notification : " + name)', 'setTitle(Lang.tr("Notification : " + name))')
for w in ["🔕 Silencieux", "🔔 Par défaut", "🔕 Toutes silencieuses", "🔔 Toutes par défaut"]:
    rep("Main.java", '"' + w + '",', 'Lang.tr("' + w + '"),')
    rep("Main.java", '"' + w + '"}', 'Lang.tr("' + w + '")}')
rep("Main.java", 'setNegativeButton("Annuler",', 'setNegativeButton(Lang.tr("Annuler"),')
rep("Main.java", 'in.setHint("Ville, pays");', 'in.setHint(Lang.tr("Ville, pays"));')
rep("Main.java", '"Ville introuvable, vérifiez Internet"', 'Lang.tr("Ville introuvable, vérifiez Internet")')
rep("Main.java", "setMessage(msg)", "setMessage(Lang.tr(msg.toString()))")
rep("Main.java", "info.setText(day(Calendar.getInstance()));", "info.setText(Lang.tr(day(Calendar.getInstance())));")
rep("Main.java", "info.setText(day(c));", "info.setText(Lang.tr(day(c)));")
rep("Main.java", "v.setText(s);", "v.setText(Lang.tr(s));")
rep("Main.java", 'new SimpleDateFormat("EEE d MMM", Locale.FRANCE)', 'new SimpleDateFormat("EEE d MMM", Lang.locale())')
rep("Main.java", 'ofPattern("d MMMM yyyy", Locale.FRANCE)', 'ofPattern("d MMMM yyyy", Lang.locale())')
rep("Alarm.java", 'String name = i.getStringExtra("name");', 'Lang.load(c); String name = i.getStringExtra("name");')
rep("Alarm.java", '.setContentTitle("C\'est l\'heure de " + name)', '.setContentTitle(Lang.tr("C\'est l\'heure de " + name))')
patch("Main.java", "page.addView(tabs, space(10));", 'int jours = 0; LocalDate jd = LocalDate.now(); while (HijrahDate.from(jd).get(ChronoField.MONTH_OF_YEAR) != 9) { jd = jd.plusDays(1); jours++; } TextView rm = text(jours > 0 ? "🌙 Ramadan  J-" + jours : "🌙 Ramadan " + h.get(ChronoField.DAY_OF_MONTH) + "  |  Fajr " + f.format(new Date(t[0])) + "  |  Iftar " + f.format(new Date(t[3])), 17, GOLD); rm.setGravity(Gravity.CENTER); rm.setPadding(dp(8), dp(10), dp(8), dp(10)); rm.setBackground(box(CARD)); page.addView(rm, space(10)); page.addView(tabs, space(10));')
patch("Main.java", "page.addView(rm, space(10));", "rm.setOnClickListener(x -> ramadan()); page.addView(rm, space(10));")
patch("Main.java", "void qibla() {", '''void ramadan() {
  LocalDate d = LocalDate.now();
  while (HijrahDate.from(d).get(ChronoField.MONTH_OF_YEAR) != 9) d = d.plusDays(1);
  while (HijrahDate.from(d.minusDays(1)).get(ChronoField.MONTH_OF_YEAR) == 9) d = d.minusDays(1);
  StringBuilder msg = new StringBuilder();
  for (int n = 1; HijrahDate.from(d).get(ChronoField.MONTH_OF_YEAR) == 9; n++, d = d.plusDays(1)) {
    Calendar c = Calendar.getInstance();
    c.set(d.getYear(), d.getMonthValue() - 1, d.getDayOfMonth(), 12, 0);
    long[] t = Times.of(c);
    msg.append(n).append(". ").append(d.format(DateTimeFormatter.ofPattern("EEE d MMM", Lang.locale())))
       .append(" : Fajr ").append(f.format(new Date(t[0])))
       .append("  Iftar ").append(f.format(new Date(t[3]))).append((char) 10);
  }
  new AlertDialog.Builder(this).setTitle("🌙 Ramadan").setMessage(Lang.tr(msg.toString())).setPositiveButton("OK", null).show();
}
void qibla() {''')
for old, new in [
    ("r.setPadding(dp(18), dp(12), dp(14), dp(12));", "r.setPadding(dp(18), dp(6), dp(14), dp(6));"),
    ("v.setPadding(0, dp(12), 0, dp(12));", "v.setPadding(0, dp(7), 0, dp(7));"),
    ("rm.setPadding(dp(8), dp(10), dp(8), dp(10));", "rm.setPadding(dp(8), dp(5), dp(8), dp(5));"),
    ("page.setPadding(dp(18), dp(16), dp(18), dp(16));", "page.setPadding(dp(18), dp(6), dp(18), dp(6));"),
    ('TextView big = text("", 46, GOLD);', 'TextView big = text("", 36, GOLD);'),
    ("space(8)", "space(4)"), ("space(10)", "space(5)"), ("space(14)", "space(5)"),
    ("setTextSize(30)", "setTextSize(25)"),
]:
    rep("Main.java", old, new)
rep("Main.java", ", false), space(4));", ", false), flex(4));")
rep("Main.java", "k == next), space(4));", "k == next), flex(4));")
rep("Main.java", "s.setBackgroundColor(BG);", "s.setFillViewport(true); s.setBackgroundColor(BG);")
patch("Main.java", "void qibla() {", '''LinearLayout.LayoutParams flex(int top) {
  LinearLayout.LayoutParams p = new LinearLayout.LayoutParams(-1, -2, 1);
  p.topMargin = dp(top);
  return p;
}
void qibla() {''')
