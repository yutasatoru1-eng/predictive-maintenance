from alert_rules import QUIET_READINGS, AlertTracker


def count_alerts(readings):
    tracker = AlertTracker()
    return sum(tracker.is_new(dangerous) for dangerous in readings)


def test_calm_machine_has_no_alert():
    assert count_alerts([False] * 50) == 0


def test_unstable_readings_are_one_alert():
    assert count_alerts([False, True, False, True, True, False, True]) == 1


def test_next_machine_gets_its_own_alert():
    assert count_alerts([True] * 5 + [False] * QUIET_READINGS + [True] * 5) == 2
