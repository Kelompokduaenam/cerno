"""Run existing locked cleanup immediately and every 15 minutes."""
import signal
import subprocess
import sys
import threading

stop = threading.Event()
signal.signal(signal.SIGTERM, lambda *_: stop.set())
signal.signal(signal.SIGINT, lambda *_: stop.set())
while not stop.is_set():
    # maintenance prints sanitized counts and persists its own rotated log.
    result = subprocess.run([sys.executable, '-m', 'app.maintenance'], check=False)
    print(f'cleanup_exit={result.returncode}', flush=True)
    stop.wait(900)
