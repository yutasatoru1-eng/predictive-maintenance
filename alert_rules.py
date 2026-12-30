QUIET_READINGS = 10  # an alert is over after this many calm readings


class AlertTracker:
    """Turns many dangerous readings in a row into one alert.

    A failing machine gives about 10 dangerous readings, and the probability can
    move above and below the limit. The history should show that as one event.
    """

    def __init__(self):
        self.calm = QUIET_READINGS

    def is_new(self, dangerous):
        if not dangerous:
            self.calm += 1
            return False
        new = self.calm >= QUIET_READINGS
        self.calm = 0
        return new
