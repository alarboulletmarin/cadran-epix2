import Toybox.Lang;
import Toybox.Math;
import Toybox.System;
import Toybox.Time;
import Toybox.Time.Gregorian;
import Toybox.Weather;

// Weather, temperature, sunrise and sunset.
module Sky {
    enum { CLEAR, PARTLY, CLOUDY, RAIN, STORM, SNOW, FOG, WIND, UNKNOWN }

    const MAX_AGE = 3 * 3600;    // s: older weather is considered stale

    var kind as Number = UNKNOWN;
    var temperature as Number or Null = null;
    var rise as Number = 7 * 60 + 30;   // minutes since midnight, defaults without a position
    var set as Number = 18 * 60 + 30;
    var _sunDay as Number = -1;

    function kindOf(c as Number or Null) as Number {
        if (c == null) { return UNKNOWN; }
        switch (c) {
            case Weather.CONDITION_CLEAR:
            case Weather.CONDITION_MOSTLY_CLEAR:
            case Weather.CONDITION_FAIR:
                return CLEAR;
            case Weather.CONDITION_PARTLY_CLOUDY:
            case Weather.CONDITION_PARTLY_CLEAR:
            case Weather.CONDITION_THIN_CLOUDS:
                return PARTLY;
            case Weather.CONDITION_MOSTLY_CLOUDY:
            case Weather.CONDITION_CLOUDY:
            case Weather.CONDITION_CLOUDY_CHANCE_OF_RAIN:
            case Weather.CONDITION_CLOUDY_CHANCE_OF_SNOW:
            case Weather.CONDITION_CLOUDY_CHANCE_OF_RAIN_SNOW:
            case Weather.CONDITION_CHANCE_OF_SHOWERS:
            case Weather.CONDITION_CHANCE_OF_THUNDERSTORMS:
            case Weather.CONDITION_CHANCE_OF_SNOW:
            case Weather.CONDITION_CHANCE_OF_RAIN_SNOW:
                return CLOUDY;
            case Weather.CONDITION_THUNDERSTORMS:
            case Weather.CONDITION_SCATTERED_THUNDERSTORMS:
            case Weather.CONDITION_TORNADO:
            case Weather.CONDITION_HURRICANE:
            case Weather.CONDITION_TROPICAL_STORM:
                return STORM;
            case Weather.CONDITION_SNOW:
            case Weather.CONDITION_LIGHT_SNOW:
            case Weather.CONDITION_HEAVY_SNOW:
            case Weather.CONDITION_FLURRIES:
            case Weather.CONDITION_ICE_SNOW:
            case Weather.CONDITION_ICE:
                return SNOW;
            case Weather.CONDITION_FOG:
            case Weather.CONDITION_HAZY:
            case Weather.CONDITION_HAZE:
            case Weather.CONDITION_MIST:
            case Weather.CONDITION_DUST:
            case Weather.CONDITION_SMOKE:
            case Weather.CONDITION_SAND:
            case Weather.CONDITION_SANDSTORM:
            case Weather.CONDITION_VOLCANIC_ASH:
                return FOG;
            case Weather.CONDITION_WINDY:
            case Weather.CONDITION_SQUALL:
                return WIND;
            case Weather.CONDITION_UNKNOWN:
                return UNKNOWN;
        }
        // Everything else is some form of rain: showers, drizzle, hail, sleet...
        return RAIN;
    }

    function isDay(now as Number) as Boolean {
        return now >= rise && now < set;
    }

    // Progress through the day (sunrise -> sunset) or the night (sunset -> sunrise), from 0 to 1.
    function progress(now as Number) as Float {
        var from = isDay(now) ? rise : set;
        var to = isDay(now) ? set : rise;
        return ((now - from + 1440) % 1440).toFloat() / ((to - from + 1440) % 1440);
    }

    // Call once a minute.
    function refresh() as Void {
        kind = UNKNOWN;
        temperature = null;
        var c = Weather.getCurrentConditions();
        if (c == null) { return; }

        var seen = c.observationTime;
        if (seen == null || Time.now().value() - seen.value() <= MAX_AGE) {
            kind = kindOf(c.condition);
            var deg = c.temperature;
            temperature = deg == null ? null : Math.round(deg).toNumber();
        }

        var where = c.observationLocationPosition;
        var today = Gregorian.info(Time.now(), Time.FORMAT_SHORT).day as Number;
        if (where != null && today != _sunDay) {
            var up = Weather.getSunrise(where, Time.now());
            var down = Weather.getSunset(where, Time.now());
            if (up != null && down != null) {
                var r = minuteOfDay(up);
                var s = minuteOfDay(down);
                if (s > r) { rise = r; set = s; _sunDay = today; }
            }
        }
    }

    function minuteOfDay(m as Time.Moment) as Number {
        var i = Gregorian.info(m, Time.FORMAT_SHORT);
        return i.hour * 60 + i.min;
    }
}
