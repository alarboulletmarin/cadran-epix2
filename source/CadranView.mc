import Toybox.Graphics;
import Toybox.Lang;
import Toybox.Math;
import Toybox.System;
import Toybox.Time;
import Toybox.Time.Gregorian;
import Toybox.WatchUi;

class CadranView extends WatchUi.WatchFace {
    // Écran 416 x 416. Lignes de base des polices : voir la sortie de tools/gen_assets.py.
    private const C = 208;
    private const VALUE_BASE = 26;
    private const DATE_BASE = 26;
    private const SMALL_BASE = 18;

    private const INK = 0xECE8F8;
    private const SOFT = 0x9C97AC;
    private const FAINT = 0x57535F;
    private const RED = 0xFF4A32;
    private const BLACK = 0x000000;

    private const LOW_BATTERY = 20;    // % : en dessous, la batterie passe au rouge

    private const MONTHS = ["jan", "fév", "mar", "avr", "mai", "juin", "juil", "août", "sep", "oct", "nov", "déc"] as Array<String>;
    private const DAYS = ["Dim", "Lun", "Mar", "Mer", "Jeu", "Ven", "Sam"] as Array<String>;

    private var _asleep as Boolean = false;
    private var _minute as Number = -1;
    private var _date as String = "";
    private var _battery as Number = 100;
    private var _iconId as ResourceId or Null = null;
    private var _icon as BitmapResource or Null = null;

    private var _dial as BitmapResource;
    private var _value as FontResource;
    private var _dateFont as FontResource;
    private var _small as FontResource;

    function initialize() {
        WatchFace.initialize();
        _dial = WatchUi.loadResource(Rez.Drawables.Dial) as BitmapResource;
        _value = WatchUi.loadResource(Rez.Fonts.Value) as FontResource;
        _dateFont = WatchUi.loadResource(Rez.Fonts.Date) as FontResource;
        _small = WatchUi.loadResource(Rez.Fonts.Small) as FontResource;
    }

    function onEnterSleep() as Void {
        _asleep = true;
        WatchUi.requestUpdate();
    }

    function onExitSleep() as Void {
        _asleep = false;
        WatchUi.requestUpdate();
    }

    // Une fois par seconde poignet levé, une fois par minute en veille.
    function onUpdate(dc as Graphics.Dc) as Void {
        dc.setAntiAlias(true);
        dc.setColor(BLACK, BLACK);
        dc.clear();

        var clock = System.getClockTime();
        var now = clock.hour * 60 + clock.min;
        if (_asleep && System.getDeviceSettings().requiresBurnInProtection) {
            drawAlwaysOn(dc, now);
            return;
        }
        if (now != _minute) {
            _minute = now;
            refresh(now);
        }

        dc.drawBitmap(0, 0, _dial);
        drawSunArc(dc, now);
        drawWeather(dc);
        text(dc, C, 160 - DATE_BASE, _dateFont, _date, INK);
        drawStat(dc, 124, 220, Stats.steps(), "pas");
        drawStat(dc, 292, 220, Stats.heartRate(), "bpm");
        drawStat(dc, 158, 290, Stats.distance(), "km");
        drawStat(dc, 258, 290, Stats.floors(), "étages");
        drawBattery(dc);
        drawHands(dc, now, clock.sec);
    }

    private function refresh(now as Number) as Void {
        Sky.refresh();
        var day = Gregorian.info(Time.now(), Time.FORMAT_SHORT);
        _date = DAYS[(day.day_of_week as Number) - 1] + " " + day.day + " " + MONTHS[(day.month as Number) - 1];
        _battery = System.getSystemStats().battery.toNumber();

        var id = iconFor(Sky.kind, Sky.isDay(now));
        if (id != _iconId) {
            _iconId = id;
            _icon = id == null ? null : WatchUi.loadResource(id) as BitmapResource;
        }
    }

    private function iconFor(kind as Number, day as Boolean) as ResourceId or Null {
        switch (kind) {
            case Sky.CLEAR: return day ? Rez.Drawables.Sun : Rez.Drawables.Moon;
            case Sky.PARTLY: return day ? Rez.Drawables.Partly : Rez.Drawables.Cloud;
            case Sky.CLOUDY: return Rez.Drawables.Cloud;
            case Sky.RAIN: return Rez.Drawables.Rain;
            case Sky.STORM: return Rez.Drawables.Storm;
            case Sky.SNOW: return Rez.Drawables.Snow;
            case Sky.FOG: return Rez.Drawables.Fog;
            case Sky.WIND: return Rez.Drawables.Wind;
        }
        return null;
    }

    private function text(dc as Graphics.Dc, x as Number, y as Number, font as FontResource, s as String, color as Number) as Void {
        dc.setColor(color, Graphics.COLOR_TRANSPARENT);
        dc.drawText(x, y, font, s, Graphics.TEXT_JUSTIFY_CENTER);
    }

    private function drawStat(dc as Graphics.Dc, x as Number, y as Number, value as String, label as String) as Void {
        text(dc, x, y - VALUE_BASE, _value, value, INK);
        text(dc, x, y + 22 - SMALL_BASE, _small, label, SOFT);
    }

    // Du lever au coucher le point est rouge ; la nuit il devient blanc et va du coucher au lever.
    private function drawSunArc(dc as Graphics.Dc, now as Number) as Void {
        var p = Sky.progress(now);
        dc.setPenWidth(2);
        dc.setColor(FAINT, Graphics.COLOR_TRANSPARENT);
        dc.drawArc(C, 160, 90, Graphics.ARC_CLOCKWISE, 150, 30);
        if (p > 0.03) {
            dc.setColor(SOFT, Graphics.COLOR_TRANSPARENT);
            dc.drawArc(C, 160, 90, Graphics.ARC_CLOCKWISE, 150, 150 - 120 * p);
        }
        var a = Math.toRadians(210 + 120 * p);
        var x = C + 90 * Math.cos(a);
        var y = 160 + 90 * Math.sin(a);
        dc.setColor(BLACK, Graphics.COLOR_TRANSPARENT);
        dc.fillCircle(x, y, 9);
        dc.setColor(Sky.isDay(now) ? RED : INK, Graphics.COLOR_TRANSPARENT);
        dc.fillCircle(x, y, 6);
    }

    private function drawWeather(dc as Graphics.Dc) as Void {
        var deg = Sky.temperature;
        var s = deg == null ? "--" : deg.toString() + "°";
        var icon = _icon;
        if (icon == null) {
            text(dc, C, 120 - VALUE_BASE, _value, s, SOFT);
            return;
        }
        var x = C - (38 + dc.getTextWidthInPixels(s, _value)) / 2;
        dc.drawBitmap(x, 91, icon);
        dc.setColor(INK, Graphics.COLOR_TRANSPARENT);
        dc.drawText(x + 38, 120 - VALUE_BASE, _value, s, Graphics.TEXT_JUSTIFY_LEFT);
    }

    private function drawBattery(dc as Graphics.Dc) as Void {
        var s = _battery.toString() + " %";
        var x = C - (32 + dc.getTextWidthInPixels(s, _small)) / 2;
        dc.setColor(_battery < LOW_BATTERY ? RED : SOFT, Graphics.COLOR_TRANSPARENT);
        dc.setPenWidth(2);
        dc.drawRoundedRectangle(x, 335, 22, 12, 3);
        dc.fillRectangle(x + 23, 338, 2, 6);
        dc.fillRectangle(x + 3, 338, 16 * _battery / 100, 6);
        dc.drawText(x + 32, 348 - SMALL_BASE, _small, s, Graphics.TEXT_JUSTIFY_LEFT);
    }

    private function drawHands(dc as Graphics.Dc, now as Number, sec as Number) as Void {
        var hour = Math.toRadians(now / 2.0);
        var minute = Math.toRadians(now % 60 * 6);
        baton(dc, hour, 82, 10);
        baton(dc, minute, 140, 7);

        bar(dc, Math.toRadians(sec * 6), -24, 150, 2, RED);
        dc.fillCircle(C, C, 7);
        dc.setColor(BLACK, Graphics.COLOR_TRANSPARENT);
        dc.fillCircle(C, C, 2);
    }

    // Aiguille : tige fine au centre, bâton arrondi ensuite, liseré noir pour rester lisible sur les textes.
    private function baton(dc as Graphics.Dc, angle as Decimal, length as Number, width as Number) as Void {
        bar(dc, angle, 26, length, width + 6, BLACK);
        bar(dc, angle, 0, 26, 3, INK);
        bar(dc, angle, 26, length, width, INK);
    }

    private function bar(dc as Graphics.Dc, angle as Decimal, from as Number, to as Number, width as Number, color as Number) as Void {
        var sin = Math.sin(angle);
        var cos = Math.cos(angle);
        var half = width / 2.0;
        var x0 = C + from * sin;
        var y0 = C - from * cos;
        var x1 = C + to * sin;
        var y1 = C - to * cos;
        dc.setColor(color, Graphics.COLOR_TRANSPARENT);
        dc.fillPolygon([
            [x0 - half * cos, y0 - half * sin], [x1 - half * cos, y1 - half * sin],
            [x1 + half * cos, y1 + half * sin], [x0 + half * cos, y0 + half * sin]
        ]);
        if (width > 3) {
            dc.fillCircle(x0, y0, half);
            dc.fillCircle(x1, y1, half);
        }
    }

    // AMOLED en veille : aiguilles en contour et douze repères. Une ligne sur deux est éteinte, en alternance
    // chaque minute : aucun pixel ne reste allumé deux minutes de suite (Garmin coupe l'écran au-delà de trois).
    private function drawAlwaysOn(dc as Graphics.Dc, now as Number) as Void {
        for (var i = 0; i < 12; i++) {
            bar(dc, Math.toRadians(i * 30), 188, 198, 3, SOFT);
        }
        var hour = Math.toRadians(now / 2.0);
        var minute = Math.toRadians(now % 60 * 6);
        baton(dc, hour, 82, 10);
        bar(dc, hour, 26, 82, 6, BLACK);
        baton(dc, minute, 140, 7);
        bar(dc, minute, 26, 140, 4, BLACK);

        dc.setAntiAlias(false);
        dc.setPenWidth(1);
        dc.setColor(BLACK, Graphics.COLOR_TRANSPARENT);
        for (var y = now % 2; y < 416; y += 2) {
            dc.drawLine(0, y, 416, y);
        }
    }
}
