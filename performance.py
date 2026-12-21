"""Per-level records and active play time, measured in milliseconds."""
RESULT_MS = 6500


def clock_text(ms):
    if ms is None:
        return "—"
    seconds, millis = divmod(ms, 1000)
    return f"{seconds//60:02}:{seconds%60:02}.{millis:03}"


class Performance:
    def __init__(self, data=None):
        data = data or {}
        self.elapsed = data.get("elapsed", 0)
        self.undos = data.get("undos", 0)
        self.restarts = data.get("restarts", 0)
        self.started = data.get("started", False)
        self.eligible = data.get("eligible", True) is True
        self.previous = None
        self.record = False

    def snapshot(self):
        return dict(elapsed=self.elapsed, undos=self.undos,
                    restarts=self.restarts, started=self.started, eligible=self.eligible)

    def complete(self, best, index):
        key = str(index + 1)
        self.previous = best.get(key)
        if not self.eligible:
            return
        self.elapsed = max(1,self.elapsed)
        self.record = self.previous is None or self.elapsed < self.previous
        if self.record:
            best[key] = self.elapsed
