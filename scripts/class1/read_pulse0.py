'''
Requires something like the following sketch on the Arduino:
#define BAUD        115200
#define ANALOG_PIN  A0
#define ENDLINE     '$'

void setup()
{
    Serial.begin(BAUD);
}

void loop()
{
    if(Serial.read() != -1) {
        Serial.print(analogRead(ANALOG_PIN));
        Serial.print(ENDLINE);
    }
}
'''

import time
import argparse
from serial.tools import list_ports

try:
    import serial  # pyserial
except ImportError as e:
    raise ImportError(
        "Missing dependency: pyserial. Install it with `python -m pip install pyserial`."
    ) from e

if not hasattr(serial, "Serial"):
    raise ImportError(
        "Found a different PyPI package named `serial` without `Serial`.\n"
        "Fix your environment with:\n"
        "  python -m pip uninstall -y serial\n"
        "  python -m pip install pyserial"
    )

Serial = serial.Serial

DEFAULT_PORT = '/dev/cu.usbmodem48CA435D50942'  # set to actual port (substring is ok)
DEFAULT_BAUD_RATE = 115200
DEFAULT_ENDLINE = '$'


def resolve_port(port_hint: str) -> str:
    if port_hint.startswith("/dev/"):
        return port_hint

    ports = list(list_ports.comports())
    if not ports:
        raise RuntimeError("No serial ports found. Is your device plugged in?")

    if port_hint.upper() == "AUTO":
        preferred_substrings = (
            "usbmodem",
            "usbserial",
            "wchusbserial",
            "/dev/cu.usb",
            "/dev/tty.usb",
        )
        excluded_substrings = ("bluetooth", "debug", "wireless", "iAP")

        def score(p) -> int:
            hay = " ".join([p.device or "", p.description or "", p.hwid or ""]).lower()
            if any(x.lower() in hay for x in excluded_substrings):
                return -1
            for i, sub in enumerate(preferred_substrings):
                if sub.lower() in hay:
                    return 100 - i
            return 0

        ports_sorted = sorted(ports, key=score, reverse=True)
        if score(ports_sorted[0]) <= 0:
            raise RuntimeError(
                "AUTO couldn't confidently pick a USB serial port.\n"
                "List ports with: python -m serial.tools.list_ports\n"
                "Then rerun with: --port /dev/cu.usbmodemXXXX (or /dev/cu.usbserialXXXX)"
            )

        return ports_sorted[0].device

    matches = [
        p.device
        for p in ports
        if port_hint in (p.device or "")
        or port_hint in (p.description or "")
        or port_hint in (p.hwid or "")
    ]

    if len(matches) == 1:
        return matches[0]
    if len(matches) > 1:
        raise RuntimeError(
            "Port hint matched multiple devices:\n  "
            + "\n  ".join(matches)
            + "\nUse `--port /dev/...` to pick one."
        )

    available = "\n  ".join(p.device for p in ports)
    raise RuntimeError(
        f"Port not found for hint: {port_hint!r}\nAvailable ports:\n  {available}\n"
        "Tip (macOS): ports usually look like /dev/cu.usbmodemXXXX or /dev/cu.usbserialXXXX."
    )


parser = argparse.ArgumentParser()
parser.add_argument("--port", default=DEFAULT_PORT, help="Serial port path or substring (or AUTO)")
parser.add_argument("--baud", type=int, default=DEFAULT_BAUD_RATE)
parser.add_argument("--endline", default=DEFAULT_ENDLINE, help="End-of-message marker (single char)")
args = parser.parse_args()

PORT_NAME = resolve_port(args.port)
BAUD_RATE = args.baud
ENDLINE = args.endline

with Serial(PORT_NAME, BAUD_RATE, timeout = 0) as port:
    while True:
        t0 = time.perf_counter()
        port.write(b'-')
        recv = ''
        done = False
        while not done:
            r = port.read(1)
            if len(r) > 0:
                ch = r.decode()
                if ch != ENDLINE:
                    recv += ch
                else:
                    done = True
        dur = time.perf_counter() - t0
        print(recv, int(recv), 1000*dur)
        time.sleep(0.1)
