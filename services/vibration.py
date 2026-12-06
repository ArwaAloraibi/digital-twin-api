import re
import serial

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