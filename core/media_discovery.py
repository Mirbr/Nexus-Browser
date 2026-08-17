"""
Media/Cast-apparaat detectie op het lokale netwerk.

Chromecast en de meeste "smart TV" cast-doelen adverteren zichzelf via SSDP
(Simple Service Discovery Protocol, UDP multicast 239.255.255.250:1900) met
een DIAL (Discovery And Launch) ST-header. Dit is exact hoe Chrome zelf
Cast-apparaten vindt.

Deze module doet een ECHTE netwerk-discovery (geen simulatie): het stuurt een
M-SEARCH multicast request en verzamelt de HTTP-achtige antwoorden van
apparaten die reageren binnen de timeout.

Werkt binnen hetzelfde lokale netwerksegment (zoals gebruikelijk voor Chromecast).
"""
import socket
from dataclasses import dataclass
from typing import List

SSDP_ADDR = "239.255.255.250"
SSDP_PORT = 1900
DIAL_ST = "urn:dial-multiscreen-org:service:dial:1"

MSEARCH_REQUEST = (
    "M-SEARCH * HTTP/1.1\r\n"
    f"HOST: {SSDP_ADDR}:{SSDP_PORT}\r\n"
    'MAN: "ssdp:discover"\r\n'
    f"ST: {DIAL_ST}\r\n"
    "MX: 3\r\n"
    "\r\n"
).encode("utf-8")


@dataclass
class MediaDevice:
    friendly_name: str
    location: str
    address: str


def discover_devices(timeout: float = 3.0) -> List[MediaDevice]:
    """
    Voert een SSDP M-SEARCH discovery uit op het lokale netwerk.
    Retourneert een lijst van gevonden Cast/DIAL-apparaten (Chromecast, smart-TV's, etc.).

    Blokkerende call - bedoeld om in een worker thread aangeroepen te worden
    (zie ui/media_dialog.py) zodat de UI niet bevriest.
    """
    devices: List[MediaDevice] = []
    seen_locations = set()

    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM, socket.IPPROTO_UDP)
    sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    sock.settimeout(timeout)

    try:
        sock.sendto(MSEARCH_REQUEST, (SSDP_ADDR, SSDP_PORT))

        while True:
            try:
                data, addr = sock.recvfrom(4096)
            except socket.timeout:
                break

            response = data.decode("utf-8", errors="ignore")
            location = None
            for line in response.split("\r\n"):
                if line.lower().startswith("location:"):
                    location = line.split(":", 1)[1].strip()
                    break

            if location and location not in seen_locations:
                seen_locations.add(location)
                devices.append(MediaDevice(
                    friendly_name=f"Cast-apparaat ({addr[0]})",
                    location=location,
                    address=addr[0],
                ))
    except OSError:
        # Netwerk niet beschikbaar / multicast geblokkeerd door firewall - geef lege lijst terug
        pass
    finally:
        sock.close()

    return devices
