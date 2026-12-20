import Toybox.Activity;
import Toybox.ActivityMonitor;
import Toybox.Lang;

// Les quatre mesures du jour, déjà mises en forme. "--" quand la montre n'a pas la valeur.
module Stats {
    const NONE = "--";

    // 8432 -> "8 432"
    function steps() as String {
        var n = ActivityMonitor.getInfo().steps;
        return n == null ? NONE : grouped(n);
    }

    function grouped(n as Number) as String {
        return n < 1000 ? n.toString() : (n / 1000).toString() + " " + (n % 1000).format("%03d");
    }

    // Distance du jour, marche et course confondues. Garmin la donne en centimètres.
    function distance() as String {
        var cm = ActivityMonitor.getInfo().distance;
        return cm == null ? NONE : kilometres(cm);
    }

    function kilometres(cm as Number) as String {
        var tenths = (cm + 5000) / 10000;
        if (tenths >= 1000) { return (tenths / 10).toString(); }
        return (tenths / 10).toString() + "," + (tenths % 10).toString();
    }

    function floors() as String {
        var n = ActivityMonitor.getInfo().floorsClimbed;
        return n == null ? NONE : n.toString();
    }

    function heartRate() as String {
        var info = Activity.getActivityInfo();
        if (info != null) {
            var now = info.currentHeartRate;
            if (now != null) { return now.toString(); }
        }
        var last = ActivityMonitor.getHeartRateHistory(1, true).next();
        if (last != null) {
            var bpm = last.heartRate;
            if (bpm != null && bpm != ActivityMonitor.INVALID_HR_SAMPLE) { return bpm.toString(); }
        }
        return NONE;
    }
}
