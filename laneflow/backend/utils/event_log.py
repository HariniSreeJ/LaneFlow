import time
import os
from collections import deque

LOG_FILE = os.path.join(os.path.dirname(__file__), '..', '..', 'outputs', 'simulation.log')

class EventLog:
    def __init__(self, max_size=100):
        self.events = deque(maxlen=max_size)
        # Ensure outputs directory exists
        os.makedirs(os.path.dirname(os.path.abspath(LOG_FILE)), exist_ok=True)
        # Clear old log on startup
        with open(LOG_FILE, 'w', encoding='utf-8') as f:
            f.write('LMRTCS Simulation Log\n')
            f.write('=' * 60 + '\n')

    def log(self, robot_id, event_type, message):
        ts = time.strftime('%H:%M:%S')
        entry = {
            "time": round(time.time() * 1000),
            "ts": ts,
            "robot": robot_id,
            "type": event_type,
            "msg": message
        }
        self.events.append(entry)
        # Write to file
        try:
            with open(LOG_FILE, 'a', encoding='utf-8') as f:
                f.write(f'[{ts}] [{event_type.upper():8s}] {robot_id}: {message}\n')
        except Exception:
            pass

    def get_recent(self, n=30):
        return list(self.events)[-n:]
