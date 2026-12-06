import re
import serial
from time import monotonic, time

SERIAL_LINE = re.compile(
    r"^RMS=(\d+(?:\.\d+)?) g \| thr=(\d+(?:\.\d+)?) "
    r"\| ALARM=([01]) \| dt(?: min/max)?=\d+/(\d+) us\b"
)


def parse_vibration_line(line):
    match = SERIAL_LINE.match(line.strip())
    if match is None or int(match[4]) == 0:
        return None

    return {
        "rms_g": float(match[1]),
        "threshold_g": float(match[2]),
        "alarm": match[3] == "1",
    }

def read_vibration(device):
    raw_line = device.readline(256)
    if not raw_line.endswith(b"\n"):
        return None

    return parse_vibration_line(raw_line.decode("ascii", errors="replace"))

def stream_vibration(port, stop_event):
    with serial.Serial(port, baudrate=115200, timeout=0.5) as device:
        while not stop_event.is_set():
            reading = read_vibration(device)
            if reading is not None:
                yield reading

def collect_vibration(port, stop_event, state, lock):
    alarm_events = 0

    while not stop_event.is_set():
        previous_alarm = None

        try:
            for reading in stream_vibration(port, stop_event):
                alarm = reading["alarm"]
                if previous_alarm is False and alarm:
                    alarm_events += 1

                with lock:
                    state["reading"] = {**reading, "received_at": time()}
                    state["last_seen"] = monotonic()
                    state["alarm_events"] = alarm_events

                previous_alarm = alarm

        except (serial.SerialException, OSError):
            with lock:
                state["reading"] = None

            stop_event.wait(1)