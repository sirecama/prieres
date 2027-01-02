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
import re, json
base = "app/src/main/java/com/aly/prieres/"
rows = [
 ("Prières","Gebete","Prayers","الصلوات"), ("Calendrier","Kalender","Calendar","التقويم"),
 ("À venir","Demnächst","Upcoming","القادم"), (" dans"," in"," in"," بعد"),
 ("Fajr","Fadschr","Fajr","الفجر"), ("Chourouk","Sonnenaufgang","Sunrise","الشروق"),
 ("Dhuhr","Dhuhr","Dhuhr","الظهر"), ("Asr","Asr","Asr","العصر"),
 ("Maghrib","Maghrib","Maghrib","المغرب"), ("Isha","Ischa","Isha","العشاء"),
 ("Coran","Koran","Quran","القرآن"), ("Douas","Bittgebete","Duas","الأدعية"),
 ("Hadiths","Hadithe","Hadiths","الأحاديث"), ("Qibla","Qibla","Qibla","القبلة"),
 ("Jumu'a","Freitagsgebet","Jumu'ah","الجمعة"), ("Sarrebruck","Saarbrücken","Saarbrücken","ساربروكن"),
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

def rep(file, old, new):
    s = open(base + file, encoding="utf-8").read().replace(old, new)
    open(base + file, "w", encoding="utf-8").write(s)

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
rep("Main.java", "Times.load(this);", "Times.load(this); Lang.load(this);")
rep("Main.java", "page.addView(pv, space(10));", 'page.addView(pv, space(10)); TextView lg = text("🌐 Français | العربية | Deutsch | English", 14, GOLD); lg.setPadding(0, dp(6), 0, dp(6)); lg.setOnClickListener(x -> new AlertDialog.Builder(this).setItems(new String[]{"Français", "العربية", "Deutsch", "English"}, (dg, i) -> { getSharedPreferences("p", 0).edit().putString("lang", new String[]{"fr", "ar", "de", "en"}[i]).apply(); recreate(); }).show()); page.addView(lg);')
rep("Alarm.java", 'String name = i.getStringExtra("name");', 'Lang.load(c); String name = i.getStringExtra("name");')
rep("Alarm.java", '.setContentTitle("C\'est l\'heure de " + name)', '.setContentTitle(Lang.tr("C\'est l\'heure de " + name))')
patch("Main.java", " + (char) 10 + l[0]", "")
patch("Main.java", ' + (char) 10 + "Qibla"', "")
patch("Main.java", "bar.addView(btn, part());", "btn.setTextSize(30); bar.addView(btn, part());")
patch("Main.java", "bar.addView(qb, part());", "qb.setTextSize(30); bar.addView(qb, part());")
patch("Main.java", "arrow.setRotation((float) (bearing - Math.toDegrees(o[0])));", "arrow.setRotation((float) (bearing - Math.toDegrees(o[0]))); boolean ok = Math.abs(((arrow.getRotation() % 360) + 540) % 360 - 180) < 5; ring.setColor(ok ? 0xFF1E8449 : CARD); ring.setStroke(dp(8), ok ? 0xFF2ECC71 : GOLD);")
# ===== MODE RAMADAN =====
# Traductions FR / AR / DE / EN

ramadan_texts = {
    "fr": {
        "title": "🌙 Ramadan",
        "imsak": "Début du jeûne",
        "iftar": "Rupture du jeûne",
        "countdown": "Temps restant avant l'Iftar",
        "day": "Jour du Ramadan"
    },
    "ar": {
        "title": "🌙 رمضان",
        "imsak": "الإمساك",
        "iftar": "الإفطار",
        "countdown": "الوقت المتبقي للإفطار",
        "day": "يوم رمضان"
    },
    "de": {
        "title": "🌙 Ramadan",
        "imsak": "Fastenbeginn",
        "iftar": "Fastenbrechen",
        "countdown": "Zeit bis zum Iftar",
        "day": "Ramadan-Tag"
    },
    "en": {
        "title": "🌙 Ramadan",
        "imsak": "Start of fasting",
        "iftar": "Breaking the fast",
        "countdown": "Time until Iftar",
        "day": "Ramadan day"
    }
}
# ===== FIN MODE RAMADAN =====
# ===== BOUTON RAMADAN =====

from pathlib import Path

main_file = Path(base) / "Main.java"
source = main_file.read_text(encoding="utf-8")

ramadan_code = '''
android.widget.Button ramadanBtn =
    new android.widget.Button(this);

ramadanBtn.setText("🌙 Ramadan");

ramadanBtn.setTextColor(
    android.graphics.Color.rgb(230, 190, 100)
);

ramadanBtn.setBackgroundTintList(
    android.content.res.ColorStateList.valueOf(
        android.graphics.Color.rgb(42, 76, 108)
    )
);

ramadanBtn.setOnClickListener(v -> {

    android.widget.LinearLayout layout =
        new android.widget.LinearLayout(v.getContext());

    layout.setOrientation(1);
    layout.setPadding(40, 30, 40, 30);

    String[] labels = {
        "🌅 Imsak",
        "🌇 Iftar",
        "⏳ Compte à rebours",
        "📅 Calendrier Ramadan",
        "🤲 Invocations"
    };

    for (String label : labels) {
        android.widget.TextView text =
            new android.widget.TextView(v.getContext());

        text.setText(label);
        text.setTextSize(20);
        text.setPadding(10, 20, 10, 20);

        layout.addView(text);
    }

    new android.app.AlertDialog.Builder(v.getContext())
        .setTitle("🌙 Ramadan Mubarak")
        .setView(layout)
        .setPositiveButton("Fermer", null)
        .show();
});

bar.addView(ramadanBtn, part());
'''

target = "bar.addView(btn, part());"

if "ramadanBtn" not in source:
    if target in source:
        source = source.replace(
            target,
            target + "\n" + ramadan_code,
            1
        )
        main_file.write_text(source, encoding="utf-8")
        print("Bouton Ramadan ajouté !")
    else:
        print("ERREUR : emplacement du bouton introuvable")
else:
    print("Bouton Ramadan déjà présent")

# ===== FIN BOUTON RAMADAN =====
# ===== RAMADAN : HORAIRES ET COMPTE A REBOURS =====

from pathlib import Path

f = Path(base) / "Main.java"
s = f.read_text(encoding="utf-8")

old = '''    String[] labels = {
        "🌅 Imsak",
        "🌇 Iftar",
        "⏳ Compte à rebours",
        "📅 Calendrier Ramadan",
        "🤲 Invocations"
    };'''

new = '''    String fajrTime = "--:--";
    String maghribTime = "--:--";

    java.util.ArrayList<String> screenTexts =
        new java.util.ArrayList<>();

    java.util.ArrayList<android.view.View> pending =
        new java.util.ArrayList<>();

    pending.add(getWindow().getDecorView());

    while (!pending.isEmpty()) {
        android.view.View item =
            pending.remove(pending.size() - 1);

        if (item instanceof android.widget.TextView) {
            String value = ((android.widget.TextView)item)
                .getText().toString().trim();

            if (!value.isEmpty()) screenTexts.add(value);
        }

        if (item instanceof android.view.ViewGroup) {
            android.view.ViewGroup group =
                (android.view.ViewGroup)item;

            for (int j = 0; j < group.getChildCount(); j++) {
                pending.add(group.getChildAt(j));
            }
        }
    }

    java.util.regex.Pattern timePattern =
        java.util.regex.Pattern.compile(
            "(?<?![0-9]"
        );

    for (int j = 0; j < screenTexts.size(); j++) {
        String value = screenTexts.get(j);
        String lower = value.toLowerCase(java.util.Locale.ROOT);

        boolean fajr = lower.contains("fajr");
        boolean maghrib = lower.contains("maghrib");

        if (!fajr && !maghrib) continue;

        String candidate = value;

        if (j + 1 < screenTexts.size()) {
            candidate += " " + screenTexts.get(j + 1);
        }

        java.util.regex.Matcher match =
            timePattern.matcher(candidate);

        if (match.find()) {
            if (fajr) fajrTime = match.group();
            if (maghrib) maghribTime = match.group();
        }
    }

    String countdown = "Horaire indisponible";

    if (!maghribTime.equals("--:--")) {
        try {
            String[] parts = maghribTime.split(":");

            java.util.Calendar now =
                java.util.Calendar.getInstance();

            java.util.Calendar target =
                (java.util.Calendar) now.clone();

            target.set(
                java.util.Calendar.HOUR_OF_DAY,
                Integer.parseInt(parts[0])
            );

            target.set(
                java.util.Calendar.MINUTE,
                Integer.parseInt(parts[1])
            );

            target.set(java.util.Calendar.SECOND, 0);
            target.set(java.util.Calendar.MILLISECOND, 0);

            if (!target.after(now)) {
                target.add(java.util.Calendar.DAY_OF_YEAR, 1);
            }

            long seconds =
                (target.getTimeInMillis()
                - now.getTimeInMillis()) / 1000;

            countdown = String.format(
                java.util.Locale.ROOT,
                "%02d:%02d:%02d",
                seconds / 3600,
                (seconds % 3600) / 60,
                seconds % 60
            );

        } catch (Exception e) {
            countdown = "Indisponible";
        }
    }

    String[] labels = {
        "🌅 Fajr : " + fajrTime,
        "🌇 Iftar : " + maghribTime,
        "⏳ Prochain Maghrib : " + countdown,
        "📅 Calendrier Ramadan",
        "🤲 Invocations"
    };'''

if old in s:
    s = s.replace(old, new, 1)

    s = s.replace(
        'text.setTextSize(20);',
        'text.setTextSize(20);\\n'
        '        text.setTextColor('
        'android.graphics.Color.rgb(230,190,100));',
        1
    )

    f.write_text(s, encoding="utf-8")
    print("Ramadan : horaires ajoutés")
else:
    print("Ramadan : bloc introuvable, aucune modification")

# ===== FIN =====
