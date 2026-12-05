#!/usr/bin/env python3
"""YOUmod Instant-Stop Multi-Scale BLE ScaleRunner -> Sanremo YOU.

Supports Acaia (Lunar Classic & 2021/Pyxis/Pearl/Cinco), Felicita (Arc/Parallel/Incline),
Bookoo (Themis/Mini/Ultra), Decent Scale, Timemore Black Mirror, DiFluid Microbalance,
Eureka Precisa / CFS-9002, Skale 2, and Hiroia Jimmy.

License: All Rights Reserved — personal, non-commercial use only (see LICENSE).

Runs on any Linux, Raspberry Pi, macOS, or Meticulous host (standalone or alongside SIAM):
  - Connects directly to any supported BLE espresso scale at 10 Hz (0 ms lag).
  - Reads Sanremo YOU state from SIAM's local http://127.0.0.1:8765/api/state (zero extra
    HTTP load on the YOU's Wi-Fi ESP32; falls back to direct /api/runtime if SIAM is down).
  - Sends a gentle 8 s idle `keyTea` heartbeat so the Sanremo YOU lights its green Scale icon.
  - During an active shot, tares locally, tracks 10 Hz weight + 1.0 s smoothed flow, and fires
    the YOU's instant stop endpoint (`/api/action/{p1,p2,p3,man}/stop`, < 100 ms latency) when
    predicted weight (`w_rel + flow * lead_s`) hits target (Override g or YOU Pro Mode Global Output).
  - Exposes a local JSON control/status API on 127.0.0.1:8766 for SIAM's live ScaleRunner card:
      GET  /status  -> live scale + YOU + BBW + scan_results JSON
      POST /config  -> update {enabled, override_g, lead_s} (persisted to JSON)
      POST /tare    -> send BLE tare command to connected scale
      POST /scan    -> trigger 4.5 s BLE scan and populate scan_results
      POST /pair    -> pin {mac, name} and connect immediately
      POST /unpair  -> clear pinned scale and resume auto-connect

Usage:
  python3 -u youmod_scalerunner.py 192.168.1.162
  python3 -u youmod_scalerunner.py --self-test
"""
import argparse
import asyncio
import collections
import http.client
import http.server
import json
import os
import socketserver
import sys
import threading
import time
import urllib.request
from typing import Callable, Deque, List, Optional, Set, Tuple

# Multi-Scale BLE GATT UUIDs (see SCALE_PROTOCOLS.md)
ACAIA_OLD_CHAR = "00002a80-0000-1000-8000-00805f9b34fb"
ACAIA_PYXIS_WRITE = "49535343-8841-43f4-a8d4-ecbe34729bb3"
ACAIA_PYXIS_NOTIFY = "49535343-1e4d-4bd9-ba61-23c647249616"
ACAIA_NAME_PREFIXES = ("LUNAR", "ACAIA", "PYXIS", "PROCH", "PEARL", "CINCO")

FELICITA_CHAR = "0000ffe1-0000-1000-8000-00805f9b34fb"
BOOKOO_WRITE = "0000ff12-0000-1000-8000-00805f9b34fb"
BOOKOO_NOTIFY = "0000ff11-0000-1000-8000-00805f9b34fb"
DECENT_WRITE = "000036f5-0000-1000-8000-00805f9b34fb"
DECENT_NOTIFY = "0000fff4-0000-1000-8000-00805f9b34fb"
TIMEMORE_WRITE = "0000553f-0000-1000-8000-00805f9b34fb"
TIMEMORE_NOTIFY = "00002a9d-0000-1000-8000-00805f9b34fb"
DIFLUID_CHAR = "0000aa01-0000-1000-8000-00805f9b34fb"
EUREKA_WRITE_1 = "0000fff2-0000-1000-8000-00805f9b34fb"
EUREKA_NOTIFY_1 = "0000fff1-0000-1000-8000-00805f9b34fb"
EUREKA_WRITE_2 = "0000af31-0000-1000-8000-00805f9b34fb"
EUREKA_NOTIFY_2 = "0000af32-0000-1000-8000-00805f9b34fb"
SKALE_WRITE = "0000ef80-0000-1000-8000-00805f9b34fb"
SKALE_NOTIFY = "0000ef81-0000-1000-8000-00805f9b34fb"
HIROIA_WRITE = "06c31823-8682-4744-9211-febc93e3bece"
HIROIA_NOTIFY = "06c31824-8682-4744-9211-febc93e3bece"

KNOWN_SCALE_PREFIXES: List[Tuple[str, Tuple[str, ...]]] = [
    ("Acaia", ACAIA_NAME_PREFIXES),
    ("Felicita", ("FELICITA",)),
    ("Bookoo", ("BOOKOO_SC", "BOOKOO")),
    ("Decent", ("DECENT SCALE", "DECENT")),
    ("Timemore", ("TIMEMORE",)),
    ("DiFluid", ("MICROBALANCE", "DIFLUID")),
    ("Eureka", ("CFS-9002", "EUREKA", "PRECISA", "LSJ-001")),
    ("Skale 2", ("SKALE",)),
    ("Hiroia", ("JIMMY", "HIROIA")),
]


def guess_proto_from_name(name: str) -> str:
    upper = (name or "").strip().upper()
    if not upper:
        return ""
    for proto_hint, prefixes in KNOWN_SCALE_PREFIXES:
        if any(upper.startswith(p) for p in prefixes):
            return proto_hint
    return ""


def acaia_cksum(payload: bytes) -> Tuple[int, int]:
    c1 = c2 = 0
    for i, b in enumerate(payload):
        if i % 2 == 0:
            c1 = (c1 + b) & 0xFF
        else:
            c2 = (c2 + b) & 0xFF
    return c1, c2


def acaia_encode(msg_type: int, payload: bytes) -> bytes:
    """Build an Acaia BLE frame: 0xEF 0xDD <type> <payload> <cksum1> <cksum2>."""
    c1, c2 = acaia_cksum(payload)
    return bytes([0xEF, 0xDD, msg_type]) + payload + bytes([c1, c2])


def acaia_ident() -> bytes:
    return acaia_encode(0x0B, bytes([
        0x30, 0x31, 0x32, 0x33, 0x34, 0x35, 0x36, 0x37,
        0x38, 0x39, 0x30, 0x31, 0x32, 0x33, 0x34,
    ]))


def acaia_notify_cfg() -> bytes:
    return acaia_encode(0x0C, bytes([9, 0, 1, 1, 2, 2, 5, 3, 4]))


def acaia_heartbeat() -> bytes:
    return acaia_encode(0x00, bytes([0x02, 0x00]))


def acaia_tare() -> bytes:
    return acaia_encode(0x04, bytes([0x00]))


def parse_weight_bytes(p: bytes) -> Optional[float]:
    """Decode a 6-byte Acaia weight payload: [lo, b1, b2, b3, unit, flags]."""
    if len(p) < 6:
        return None
    raw = p[0] | (p[1] << 8) | (p[2] << 16) | (p[3] << 24)
    unit = p[4]
    div = {1: 10.0, 2: 100.0, 3: 1000.0, 4: 10000.0}.get(unit, 10.0)
    val = raw / div
    if p[5] & 0x02:
        val = -val
    return val


def parse_acaia_packets(buf: bytearray) -> Optional[float]:
    """Consume complete 0xEF 0xDD frames from buf and return the latest weight in grams."""
    latest: Optional[float] = None
    while True:
        idx = buf.find(b"\xEF\xDD")
        if idx < 0:
            buf.clear()
            return latest
        if idx > 0:
            del buf[:idx]
        if len(buf) < 6:
            return latest
        mtype = buf[2]
        if mtype == 12:
            plen = buf[3]
            if plen < 2 or plen > 64:
                del buf[:2]
                continue
            total_inc = 3 + plen + 2
            total_exc = 4 + plen + 2
            if len(buf) < total_inc:
                return latest
            c1, c2 = acaia_cksum(bytes(buf[3 : 3 + plen]))
            if buf[3 + plen] == c1 and buf[3 + plen + 1] == c2:
                ev = bytes(buf[4 : 3 + plen])
                del buf[:total_inc]
            else:
                if len(buf) < total_exc:
                    return latest
                c1e, c2e = acaia_cksum(bytes(buf[3 : 4 + plen]))
                if buf[4 + plen] == c1e and buf[4 + plen + 1] == c2e:
                    ev = bytes(buf[4 : 4 + plen])
                    del buf[:total_exc]
                else:
                    del buf[:2]
                    continue
            pos = 0
            while pos < len(ev):
                sub = ev[pos]
                if sub == 5 and pos + 7 <= len(ev):
                    w = parse_weight_bytes(ev[pos + 1 : pos + 7])
                    if w is not None:
                        latest = w
                    pos += 7
                elif sub == 8 and pos + 4 <= len(ev):
                    pos += 4
                elif sub == 7 and pos + 4 <= len(ev):
                    pos += 4
                elif sub == 11 and pos + 3 <= len(ev):
                    pos += 3
                else:
                    break
        elif mtype == 5:
            if len(buf) < 11:
                return latest
            w = parse_weight_bytes(bytes(buf[3:9]))
            if w is not None:
                latest = w
            del buf[:11]
        elif mtype in (7, 8):
            plen = buf[3]
            total = 3 + plen + 2
            if plen < 2 or plen > 64:
                del buf[:2]
                continue
            if len(buf) < total:
                return latest
            del buf[:total]
        else:
            del buf[:2]
    return latest


def _xor_bytes(data: bytes) -> int:
    x = 0
    for b in data:
        x ^= b
    return x


def parse_felicita_packet(data: bytes) -> Optional[float]:
    """Decode Felicita (Arc/Parallel/Incline) 18-byte ASCII weight packet."""
    if len(data) < 18 or data[0] != 0x01 or data[1] != 0x02:
        return None
    sign = -1.0 if data[2] == 0x2D else 1.0
    raw_digits = bytes(data[3:9])
    if not all(0x30 <= b <= 0x39 for b in raw_digits):
        return None
    val = int(raw_digits.decode("ascii")) / 100.0
    unit = bytes(data[9:11]).strip().lower()
    if unit == b"oz":
        val *= 28.349523125
    return sign * val


def parse_bookoo_packet(data: bytes) -> Optional[float]:
    """Decode Bookoo (Themis/Mini/Ultra) 20-byte weight packet."""
    if len(data) < 20 or data[0] != 0x03 or data[1] != 0x0B:
        return None
    if _xor_bytes(data[:19]) != data[19]:
        return None
    sign = -1.0 if data[6] == 0x2D else 1.0
    raw = (data[7] << 16) | (data[8] << 8) | data[9]
    return sign * (raw / 100.0)


def parse_decent_packet(data: bytes) -> Optional[float]:
    """Decode Decent Scale 7-byte weight packet (0xCE changing / 0xCA stable)."""
    if len(data) < 7 or data[0] != 0x03 or data[1] not in (0xCE, 0xCA):
        return None
    if _xor_bytes(data[:6]) != data[6]:
        return None
    raw = int.from_bytes(data[2:4], "big", signed=True)
    return raw / 10.0


def parse_timemore_packet(data: bytes) -> Optional[float]:
    """Decode Timemore Black Mirror weight packet (2A9D, signed 16-bit LE / 10)."""
    if len(data) < 5:
        return None
    raw = int.from_bytes(data[1:3], "little", signed=True)
    return raw / 10.0


def parse_difluid_packet(data: bytes) -> Optional[float]:
    """Decode DiFluid Microbalance weight packet (DF DF 03 00 ..., signed 32-bit BE / 10)."""
    if len(data) < 10 or data[0] != 0xDF or data[1] != 0xDF or data[2] != 0x03 or data[3] != 0x00:
        return None
    raw = int.from_bytes(data[5:9], "big", signed=True)
    return raw / 10.0


def parse_eureka_packet(data: bytes) -> Optional[float]:
    """Decode Eureka Precisa / CFS-9002 weight packet (len>=11, sign at [6], uint16 LE at [7:9] / 10)."""
    if len(data) < 11:
        return None
    sign = -1.0 if data[6] != 0 else 1.0
    raw = data[7] | (data[8] << 8)
    return sign * (raw / 10.0)


def parse_skale2_packet(data: bytes) -> Optional[float]:
    """Decode Atomax Skale 2 EF81 weight packet (signed 32-bit LE at [1:5] / 10)."""
    if len(data) < 5:
        return None
    raw = int.from_bytes(data[1:5], "little", signed=True)
    return raw / 10.0


def parse_hiroia_packet(data: bytes) -> Optional[float]:
    """Decode Hiroia Jimmy weight packet (24-bit signed BE at [4:7] / 10)."""
    if len(data) < 7:
        return None
    raw = (data[4] << 16) | (data[5] << 8) | data[6]
    if raw >= 0x800000:
        raw -= 0x1000000
    return raw / 10.0


class ScaleProtocol:
    """Detected BLE scale protocol descriptor."""

    def __init__(
        self,
        proto: str,
        wr_uuid: Optional[str],
        nt_uuid: str,
        handshake_pkts: List[bytes],
        heartbeat_pkt: Optional[bytes],
        heartbeat_s: float,
        tare_pkt: Optional[bytes],
        parser: Callable[[bytearray, bytes], Optional[float]],
    ):
        self.proto = proto
        self.wr_uuid = wr_uuid
        self.nt_uuid = nt_uuid
        self.handshake_pkts = handshake_pkts
        self.heartbeat_pkt = heartbeat_pkt
        self.heartbeat_s = heartbeat_s
        self.tare_pkt = tare_pkt
        self.parser = parser


def detect_scale_protocol(char_uuids: Set[str], dev_name: str = "") -> Optional[ScaleProtocol]:
    """Match discovered GATT characteristic UUIDs to a supported scale protocol."""
    uuids = {u.lower() for u in char_uuids}

    def _acaia_parse(buf: bytearray, data: bytes) -> Optional[float]:
        buf.extend(data)
        return parse_acaia_packets(buf)

    if ACAIA_PYXIS_WRITE in uuids and ACAIA_PYXIS_NOTIFY in uuids:
        return ScaleProtocol(
            "Lunar 2021", ACAIA_PYXIS_WRITE, ACAIA_PYXIS_NOTIFY,
            [acaia_ident(), acaia_notify_cfg()], acaia_heartbeat(), 2.5, acaia_tare(), _acaia_parse,
        )
    if ACAIA_OLD_CHAR in uuids:
        return ScaleProtocol(
            "Lunar Classic", ACAIA_OLD_CHAR, ACAIA_OLD_CHAR,
            [acaia_ident(), acaia_notify_cfg()], acaia_heartbeat(), 2.5, acaia_tare(), _acaia_parse,
        )
    if BOOKOO_NOTIFY in uuids:
        return ScaleProtocol(
            "Bookoo", BOOKOO_WRITE if BOOKOO_WRITE in uuids else None, BOOKOO_NOTIFY,
            [], None, 0.0, bytes([0x03, 0x0A, 0x01, 0x00, 0x00, 0x08]),
            lambda _b, d: parse_bookoo_packet(d),
        )
    if DECENT_NOTIFY in uuids and DECENT_WRITE in uuids:
        led_on = bytes([0x03, 0x0A, 0x01, 0x01, 0x00, 0x00, 0x09])
        return ScaleProtocol(
            "Decent", DECENT_WRITE, DECENT_NOTIFY,
            [led_on], led_on, 5.0, bytes([0x03, 0x0F, 0x00, 0x00, 0x00, 0x00, 0x0C]),
            lambda _b, d: parse_decent_packet(d),
        )
    if FELICITA_CHAR in uuids:
        return ScaleProtocol(
            "Felicita", FELICITA_CHAR, FELICITA_CHAR,
            [], None, 0.0, b"\x54",
            lambda _b, d: parse_felicita_packet(d),
        )
    if DIFLUID_CHAR in uuids:
        return ScaleProtocol(
            "DiFluid", DIFLUID_CHAR, DIFLUID_CHAR,
            [bytes([0xDF, 0xDF, 0x01, 0x00, 0x01, 0x01, 0xC1])], None, 0.0,
            bytes([0xDF, 0xDF, 0x03, 0x02, 0x01, 0x01, 0xC5]),
            lambda _b, d: parse_difluid_packet(d),
        )
    if SKALE_NOTIFY in uuids:
        return ScaleProtocol(
            "Skale 2", SKALE_WRITE if SKALE_WRITE in uuids else None, SKALE_NOTIFY,
            [bytes([0xED]), bytes([0x03])], None, 0.0, bytes([0x10]),
            lambda _b, d: parse_skale2_packet(d),
        )
    if HIROIA_NOTIFY in uuids:
        return ScaleProtocol(
            "Hiroia", HIROIA_WRITE if HIROIA_WRITE in uuids else None, HIROIA_NOTIFY,
            [], None, 0.0, bytes([0x07, 0x00]),
            lambda _b, d: parse_hiroia_packet(d),
        )
    if TIMEMORE_NOTIFY in uuids:
        return ScaleProtocol(
            "Timemore", TIMEMORE_WRITE if TIMEMORE_WRITE in uuids else None, TIMEMORE_NOTIFY,
            [], None, 0.0, bytes([0x00]),
            lambda _b, d: parse_timemore_packet(d),
        )
    if EUREKA_NOTIFY_2 in uuids:
        return ScaleProtocol(
            "Eureka", EUREKA_WRITE_2 if EUREKA_WRITE_2 in uuids else None, EUREKA_NOTIFY_2,
            [], None, 0.0, bytes([0xAA, 0x02, 0x31, 0x31]),
            lambda _b, d: parse_eureka_packet(d),
        )
    if EUREKA_NOTIFY_1 in uuids:
        return ScaleProtocol(
            "Eureka", EUREKA_WRITE_1 if EUREKA_WRITE_1 in uuids else None, EUREKA_NOTIFY_1,
            [], None, 0.0, bytes([0xAA, 0x02, 0x31, 0x31]),
            lambda _b, d: parse_eureka_packet(d),
        )
    return None


def encode_keytea_paged(weight_g: float) -> Tuple[int, int]:
    """Encode signed grams -> (page_val 201..240, fine_val 1..200)."""
    g10 = int(round(weight_g * 10.0))
    if g10 < 0:
        ag = min(1999, -g10)
        return 231 + (ag // 200), 1 + (ag % 200)
    g10 = min(5999, g10)
    return 201 + (g10 // 200), 1 + (g10 % 200)


def decode_keytea_paged(page_val: int, fine_val: int) -> float:
    pg = page_val - 201
    if pg >= 30:
        return -(((pg - 30) * 200 + (fine_val - 1)) / 10.0)
    return (pg * 200 + (fine_val - 1)) / 10.0


def stop_path_for_group(gs: int, sp: int = 0) -> str:
    if gs == 2:
        return "/api/action/p2/stop"
    if gs == 3:
        return "/api/action/p3/stop"
    if gs in (4, 6) or sp == 6:
        return "/api/action/man/stop"
    return "/api/action/p1/stop"


class YouHttpClient:
    """Clean single-packet HTTP/1.1 Connection: close helper for Sanremo YOU."""

    def __init__(self, host: str, port: int = 80, timeout: float = 2.0):
        self.host = host
        self.port = port
        self.timeout = timeout

    def get(self, path: str) -> Tuple[bool, bytes]:
        conn: Optional[http.client.HTTPConnection] = None
        try:
            conn = http.client.HTTPConnection(self.host, self.port, timeout=self.timeout)
            conn.request("GET", path, headers={"Connection": "close", "User-Agent": "YOUmod-ScaleRunner/1.0"})
            resp = conn.getresponse()
            body = resp.read()
            return (resp.status == 200), body
        except Exception:
            return False, b""
        finally:
            if conn is not None:
                try:
                    conn.close()
                except Exception:
                    pass

    def send_keytea(self, val: int) -> bool:
        ok, body = self.get(f"/api/doses/keyTea/{val}")
        return ok and (b"true" in body or len(body) > 0)


class ScaleRunner:
    """Instant-Stop BBW engine + idle keyTea heartbeat + SIAM JSON state."""

    def __init__(self, host: str, cfg_path: str, siam_url: str = "http://127.0.0.1:8765"):
        self.host = host
        self.cfg_path = cfg_path
        self.siam_url = siam_url.rstrip("/")
        self.http = YouHttpClient(host)
        self.lock = threading.Lock()
        self.stop_evt = threading.Event()
        self.tare_evt = threading.Event()
        self.scan_evt = threading.Event()
        self.reconnect_evt = threading.Event()

        # Persisted settings
        self.enabled = True
        self.override_g = 0.0
        self.lead_s = 0.7
        self.paired_mac = ""
        self.paired_name = ""
        self._load_cfg()

        # Live scale & YOU state
        self.connected = False
        self.has_weight = False
        self.scale_name = ""
        self.scale_mac = ""
        self.proto = ""
        self.scanning = False
        self.scan_results: List[dict] = []
        self.live_g = 0.0
        self.rel_g = 0.0
        self.flow_gps = 0.0
        self.you_online = False
        self.you_target_g = 0.0
        self.group_status = 0
        self.status_phase = 0
        self.shot_active = False
        self.shot_stopped = False
        self.stops = 0
        self.last_stop = "--"
        self.last_weight_ts = 0.0

        # Internal shot tracking
        self._shot_t0 = 0.0
        self._shot_w0 = 0.0
        self._shot_gs = 0
        self._shot_sp = 0
        self._hit_cnt = 0
        self._hist: Deque[Tuple[float, float]] = collections.deque(maxlen=12)

        self.thread = threading.Thread(target=self._run, daemon=True)

    def start(self):
        self.thread.start()

    def _load_cfg(self):
        try:
            with open(self.cfg_path, "r", encoding="utf-8") as f:
                c = json.load(f)
            self.enabled = bool(c.get("enabled", True))
            self.override_g = max(0.0, min(200.0, float(c.get("override_g", 0.0))))
            self.lead_s = max(0.0, min(3.0, float(c.get("lead_s", 0.7))))
            self.paired_mac = str(c.get("paired_mac", "") or "").strip()
            self.paired_name = str(c.get("paired_name", "") or "").strip()
        except Exception:
            pass

    def _save_cfg(self):
        try:
            d = os.path.dirname(os.path.abspath(self.cfg_path))
            if d:
                os.makedirs(d, exist_ok=True)
            tmp = self.cfg_path + ".tmp"
            with open(tmp, "w", encoding="utf-8") as f:
                json.dump(
                    {
                        "enabled": self.enabled,
                        "override_g": round(self.override_g, 1),
                        "lead_s": round(self.lead_s, 2),
                        "paired_mac": self.paired_mac,
                        "paired_name": self.paired_name,
                    },
                    f,
                    indent=2,
                )
            os.replace(tmp, self.cfg_path)
        except Exception as exc:
            print(f"[ScaleRunner] Failed saving config: {exc}", flush=True)

    def update_config(self, enabled: Optional[bool] = None, override_g: Optional[float] = None, lead_s: Optional[float] = None) -> dict:
        with self.lock:
            if enabled is not None:
                self.enabled = bool(enabled)
            if override_g is not None:
                self.override_g = max(0.0, min(200.0, float(override_g)))
            if lead_s is not None:
                self.lead_s = max(0.0, min(3.0, float(lead_s)))
            self._save_cfg()
        print(
            f"[{time.strftime('%H:%M:%S')}] Config saved: enabled={self.enabled} override={self.override_g:.1f}g lead={self.lead_s:.2f}s",
            flush=True,
        )
        return self.snapshot()

    def request_tare(self):
        self.tare_evt.set()

    def request_scan(self):
        with self.lock:
            self.scanning = True
        self.scan_evt.set()

    def set_scan_results(self, results: List[dict]):
        with self.lock:
            self.scan_results = results
            self.scanning = False

    def pair_scale(self, mac: str, name: str = "") -> dict:
        with self.lock:
            self.paired_mac = (mac or "").strip()
            self.paired_name = (name or "").strip()
            self._save_cfg()
        print(
            f"[{time.strftime('%H:%M:%S')}] Paired scale saved: {self.paired_name or '?'} ({self.paired_mac})",
            flush=True,
        )
        self.reconnect_evt.set()
        return self.snapshot()

    def unpair_scale(self) -> dict:
        with self.lock:
            self.paired_mac = ""
            self.paired_name = ""
            self._save_cfg()
        print(f"[{time.strftime('%H:%M:%S')}] Unpaired scale — auto-connect enabled", flush=True)
        self.reconnect_evt.set()
        return self.snapshot()

    def get_paired(self) -> Tuple[str, str]:
        with self.lock:
            return self.paired_mac, self.paired_name

    def set_scale_connected(self, on: bool, name: str = "", proto: str = "", mac: str = ""):
        with self.lock:
            self.connected = on
            if on:
                self.scale_name = name
                self.scale_mac = mac
                self.proto = proto
            else:
                self.has_weight = False
                self.scale_name = ""
                self.scale_mac = ""
                self.proto = ""
                self.flow_gps = 0.0

    def update_weight(self, w: float):
        now = time.monotonic()
        with self.lock:
            self.live_g = w
            self.has_weight = True
            self.last_weight_ts = now

    def snapshot(self) -> dict:
        with self.lock:
            eff_target = self.override_g if self.override_g >= 5.0 else self.you_target_g
            return {
                "you_online": self.you_online,
                "you_host": self.host,
                "connected": self.connected,
                "has_weight": self.has_weight,
                "scale_name": self.scale_name,
                "scale_mac": self.scale_mac,
                "proto": self.proto,
                "paired_mac": self.paired_mac,
                "paired_name": self.paired_name,
                "scanning": self.scanning,
                "scan_results": list(self.scan_results),
                "live_g": round(self.live_g, 1),
                "rel_g": round(self.rel_g, 1),
                "flow_gps": round(self.flow_gps, 1),
                "you_target_g": round(self.you_target_g, 1),
                "override_g": round(self.override_g, 1),
                "active_target_g": round(eff_target, 1),
                "target_source": "Override" if self.override_g >= 5.0 else "Synced from YOU",
                "lead_s": round(self.lead_s, 2),
                "enabled": self.enabled,
                "shot_active": self.shot_active,
                "shot_stopped": self.shot_stopped,
                "group_status": self.group_status,
                "status_phase": self.status_phase,
                "stops": self.stops,
                "last_stop": self.last_stop,
            }

    def _poll_you_state(self) -> Tuple[bool, bool, int, int, Optional[float]]:
        """Read YOU state from local SIAM first (zero extra load on YOU), fallback to direct YOU HTTP."""
        try:
            with urllib.request.urlopen(f"{self.siam_url}/api/state", timeout=0.6) as r:
                d = json.loads(r.read().decode("utf-8"))
            y = d.get("you") or {}
            online = bool(y.get("online", False))
            gs = int(y.get("groupStatus") or 0)
            ph = int(y.get("statusPhase") or 0)
            brewing = bool(y.get("brewing", False)) or (ph in (1, 2, 3, 4, 6)) or (gs in (1, 2, 3, 4, 6))
            pro = y.get("pro") or {}
            tg = pro.get("targetG")
            you_tg = float(tg) if (tg is not None and float(tg) >= 5.0) else None
            return online, brewing, gs, ph, you_tg
        except Exception:
            pass

        ok, body = self.http.get("/api/runtime")
        if not ok:
            return False, False, 0, 0, None
        try:
            d = json.loads(body.decode("utf-8"))
            gs = int(d.get("groupStatus") or 0)
            ph = int(d.get("statusPhase") or 0)
            brewing = (ph in (1, 2, 3, 4, 6)) or (gs in (1, 2, 3, 4, 6))
            return True, brewing, gs, ph, None
        except Exception:
            return False, False, 0, 0, None

    def step_bbw_sample(self, now: float, live_g: float) -> Optional[Tuple[str, float, float, float]]:
        """Pure shot-tracking step (callable from unit tests). Returns (stop_path, w_rel, w_pred, target) when firing."""
        with self.lock:
            if not self.shot_active:
                return None
            if (now - self._shot_t0) <= 3.0 and live_g < self._shot_w0:
                self._shot_w0 = live_g
            w_rel = max(0.0, live_g - self._shot_w0)
            self._hist.append((now, w_rel))
            flow = 0.0
            if len(self._hist) >= 2:
                t_old, w_old = self._hist[0]
                dt = now - t_old
                if dt >= 0.30:
                    flow = max(0.0, min(15.0, (w_rel - w_old) / dt))
            self.rel_g = w_rel
            self.flow_gps = flow
            target = self.override_g if self.override_g >= 5.0 else self.you_target_g
            w_pred = w_rel + flow * self.lead_s

            if self.enabled and not self.shot_stopped and target >= 5.0 and w_rel >= 1.5 and w_pred >= target:
                self._hit_cnt += 1
                if self._hit_cnt >= 2:
                    self.shot_stopped = True
                    self.stops += 1
                    sp = stop_path_for_group(self._shot_gs, self._shot_sp)
                    self.last_stop = f"{w_rel:.1f} g (pred {w_pred:.1f} / {target:.1f} g)"
                    return sp, w_rel, w_pred, target
            else:
                self._hit_cnt = 0
            return None

    def _run(self):
        last_state_poll = 0.0
        last_hb = 0.0
        last_sent_pg = -1
        was_scale_conn = False
        last_log = 0.0

        while not self.stop_evt.is_set():
            now = time.monotonic()
            with self.lock:
                sa = self.shot_active
            poll_dt = 0.25 if sa else 0.75
            if now - last_state_poll >= poll_dt:
                last_state_poll = now
                online, brewing, gs, ph, you_tg = self._poll_you_state()
                with self.lock:
                    self.you_online = online
                    self.group_status = gs
                    self.status_phase = ph
                    if you_tg is not None:
                        self.you_target_g = you_tg
                    if online and brewing and not self.shot_active:
                        self.shot_active = True
                        self.shot_stopped = False
                        self._shot_t0 = now
                        self._shot_w0 = self.live_g
                        self._shot_gs = gs
                        self._shot_sp = ph
                        self._hit_cnt = 0
                        self._hist.clear()
                        self.rel_g = 0.0
                        self.flow_gps = 0.0
                        print(
                            f"[{time.strftime('%H:%M:%S')}] Shot started (gs={gs} ph={ph}, w0={self._shot_w0:.1f}g, target={(self.override_g if self.override_g >= 5 else self.you_target_g):.1f}g)",
                            flush=True,
                        )
                    elif (not online or not brewing) and self.shot_active:
                        self.shot_active = False
                        self.flow_gps = 0.0
                        print(
                            f"[{time.strftime('%H:%M:%S')}] Shot ended (rel={self.rel_g:.1f}g, stopped={self.shot_stopped})",
                            flush=True,
                        )

            with self.lock:
                sc_conn = self.connected
                sc_has_w = self.has_weight
                sc_w = self.live_g
                you_up = self.you_online
                sa = self.shot_active

            # Gentle idle keyTea heartbeat (every 8 s) so YOU lights its green Scale icon
            if not sa and you_up:
                if not sc_conn and was_scale_conn:
                    was_scale_conn = False
                    last_sent_pg = -1
                    self.http.send_keytea(0)
                elif sc_conn and sc_has_w and (not was_scale_conn or (now - last_hb) >= 8.0):
                    was_scale_conn = True
                    last_hb = now
                    pv, fv = encode_keytea_paged(sc_w)
                    if pv != last_sent_pg:
                        if self.http.send_keytea(pv):
                            last_sent_pg = pv
                            self.stop_evt.wait(0.65)
                    ok = self.http.send_keytea(fv)
                    if now - last_log >= 30.0 or not ok:
                        last_log = now
                        print(
                            f"[{time.strftime('%H:%M:%S')}] Idle heartbeat: {sc_w:.1f} g -> YOU keyTea [{pv},{fv}] {'OK' if ok else 'ERR'}",
                            flush=True,
                        )

            # Active shot: 10 Hz instant-stop tracking
            if sa and sc_conn and sc_has_w:
                fire = self.step_bbw_sample(now, sc_w)
                if fire is not None:
                    sp, w_rel, w_pred, target = fire
                    ok1, _ = self.http.get(sp)
                    if self._shot_sp == 6 and sp != "/api/action/man/stop":
                        self.http.get("/api/action/man/stop")
                    print(
                        f"[{time.strftime('%H:%M:%S')}] AUTO-STOP FIRED -> {sp} ({'OK' if ok1 else 'ERR'}): {w_rel:.1f}g (pred {w_pred:.1f}/{target:.1f}g)",
                        flush=True,
                    )

            self.stop_evt.wait(0.10)

        if was_scale_conn:
            self.http.send_keytea(0)

    def close(self):
        self.stop_evt.set()
        if self.thread.is_alive():
            self.thread.join(timeout=2.0)


class _ThreadingHTTP(socketserver.ThreadingTCPServer):
    allow_reuse_address = True
    daemon_threads = True


def start_api_server(runner: ScaleRunner, port: int) -> _ThreadingHTTP:
    class Handler(http.server.BaseHTTPRequestHandler):
        def log_message(self, fmt, *args):
            return

        def _send_json(self, code: int, obj: dict):
            raw = json.dumps(obj).encode("utf-8")
            self.send_response(code)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(raw)))
            self.end_headers()
            self.wfile.write(raw)

        def do_GET(self):
            if self.path.split("?", 1)[0] == "/status":
                self._send_json(200, runner.snapshot())
            else:
                self._send_json(404, {"error": "not found"})

        def do_POST(self):
            p = self.path.split("?", 1)[0]
            n = int(self.headers.get("Content-Length", "0") or 0)
            body = self.rfile.read(n) if n > 0 else b"{}"
            if p == "/config":
                try:
                    req = json.loads(body.decode("utf-8") or "{}")
                    st = runner.update_config(
                        enabled=req.get("enabled"),
                        override_g=req.get("override_g"),
                        lead_s=req.get("lead_s"),
                    )
                    self._send_json(200, {"ok": True, "status": st})
                except Exception as exc:
                    self._send_json(400, {"ok": False, "error": str(exc)})
            elif p == "/tare":
                runner.request_tare()
                self._send_json(200, {"ok": True})
            elif p == "/scan":
                runner.request_scan()
                self._send_json(200, {"ok": True, "scanning": True})
            elif p == "/pair":
                try:
                    req = json.loads(body.decode("utf-8") or "{}")
                    mac = str(req.get("mac") or "").strip()
                    name = str(req.get("name") or "").strip()
                    if not mac and not name:
                        self._send_json(400, {"ok": False, "error": "mac or name required"})
                    else:
                        st = runner.pair_scale(mac, name)
                        self._send_json(200, {"ok": True, "status": st})
                except Exception as exc:
                    self._send_json(400, {"ok": False, "error": str(exc)})
            elif p == "/unpair":
                st = runner.unpair_scale()
                self._send_json(200, {"ok": True, "status": st})
            else:
                self._send_json(404, {"error": "not found"})

    srv = _ThreadingHTTP(("127.0.0.1", port), Handler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv


def run_self_test() -> int:
    for w in (-116.0, -2.5, 0.0, 0.1, 19.9, 20.0, 36.5, 99.8, 116.0, 250.4, 599.9):
        pv, fv = encode_keytea_paged(w)
        assert 201 <= pv <= 240 and 1 <= fv <= 200
        assert abs(decode_keytea_paged(pv, fv) - w) < 1e-6

    ev1 = bytes([5, 1160 & 0xFF, (1160 >> 8) & 0xFF, 0, 0, 1, 0])
    ev2 = bytes([5, 365 & 0xFF, (365 >> 8) & 0xFF, 0, 0, 1, 0])
    pkt1 = acaia_encode(12, bytes([len(ev1) + 1]) + ev1)
    pkt2 = acaia_encode(12, bytes([len(ev2) + 1]) + ev2)
    buf = bytearray(pkt1 + pkt2)
    assert abs((parse_acaia_packets(buf) or 0.0) - 36.5) < 1e-6 and len(buf) == 0

    # Felicita (Arc / Parallel / Incline): 18-byte ASCII packets (+g, -g, oz)
    fel_pos = bytes([0x01, 0x02, 0x2B]) + b"003650 g" + bytes(7)
    fel_neg = bytes([0x01, 0x02, 0x2D]) + b"000425 g" + bytes(7)
    fel_oz = bytes([0x01, 0x02, 0x2B]) + b"000100oz" + bytes(7)
    assert abs((parse_felicita_packet(fel_pos) or 0.0) - 36.50) < 1e-6
    assert abs((parse_felicita_packet(fel_neg) or 0.0) - (-4.25)) < 1e-6
    assert abs((parse_felicita_packet(fel_oz) or 0.0) - 28.349523125) < 1e-4

    # Bookoo (Themis / Mini): 20-byte packet + XOR checksum
    bk_raw = 3650  # 36.50 g
    bk_body = bytearray([0x03, 0x0B, 0, 0, 0, 0, 0x2B, (bk_raw >> 16) & 0xFF, (bk_raw >> 8) & 0xFF, bk_raw & 0xFF] + [0] * 9)
    bk_pkt = bytes(bk_body) + bytes([_xor_bytes(bk_body)])
    assert abs((parse_bookoo_packet(bk_pkt) or 0.0) - 36.50) < 1e-6
    assert parse_bookoo_packet(bk_pkt[:-1] + bytes([bk_pkt[-1] ^ 0xFF])) is None

    # Decent Scale: 7-byte packet + XOR checksum (positive & negative)
    dc_body = bytes([0x03, 0xCE]) + (365).to_bytes(2, "big", signed=True) + bytes([0, 0])
    dc_pkt = dc_body + bytes([_xor_bytes(dc_body)])
    assert abs((parse_decent_packet(dc_pkt) or 0.0) - 36.5) < 1e-6
    dc_neg_b = bytes([0x03, 0xCA]) + (-125).to_bytes(2, "big", signed=True) + bytes([0, 0])
    assert abs((parse_decent_packet(dc_neg_b + bytes([_xor_bytes(dc_neg_b)])) or 0.0) - (-12.5)) < 1e-6

    # Timemore Black Mirror: signed 16-bit LE / 10
    tm_pkt = bytes([0x00]) + (365).to_bytes(2, "little", signed=True) + bytes([0, 0])
    assert abs((parse_timemore_packet(tm_pkt) or 0.0) - 36.5) < 1e-6

    # DiFluid Microbalance: DF DF 03 00 <len> <int32 BE> <ck>
    df_pkt = bytes([0xDF, 0xDF, 0x03, 0x00, 0x04]) + (365).to_bytes(4, "big", signed=True) + bytes([0x00])
    assert abs((parse_difluid_packet(df_pkt) or 0.0) - 36.5) < 1e-6

    # Eureka Precisa / CFS-9002: sign at [6], uint16 LE at [7:9] / 10
    eu_pkt = bytes([0] * 6 + [0x00, 365 & 0xFF, (365 >> 8) & 0xFF, 0, 0])
    assert abs((parse_eureka_packet(eu_pkt) or 0.0) - 36.5) < 1e-6

    # Skale 2: signed 32-bit LE at [1:5] / 10
    sk_pkt = bytes([0x00]) + (365).to_bytes(4, "little", signed=True)
    assert abs((parse_skale2_packet(sk_pkt) or 0.0) - 36.5) < 1e-6

    # Hiroia Jimmy: 24-bit signed BE at [4:7] / 10
    hi_pos = bytes([0, 0, 0, 0, 0x00, (365 >> 8) & 0xFF, 365 & 0xFF])
    hi_neg_raw = 0x1000000 - 125
    hi_neg = bytes([0, 0, 0, 0, (hi_neg_raw >> 16) & 0xFF, (hi_neg_raw >> 8) & 0xFF, hi_neg_raw & 0xFF])
    assert abs((parse_hiroia_packet(hi_pos) or 0.0) - 36.5) < 1e-6
    assert abs((parse_hiroia_packet(hi_neg) or 0.0) - (-12.5)) < 1e-6

    # Protocol UUID auto-detection check
    assert detect_scale_protocol({FELICITA_CHAR}).proto == "Felicita"
    assert detect_scale_protocol({BOOKOO_NOTIFY, BOOKOO_WRITE}).proto == "Bookoo"
    assert detect_scale_protocol({DECENT_NOTIFY, DECENT_WRITE}).proto == "Decent"
    assert detect_scale_protocol({ACAIA_PYXIS_WRITE, ACAIA_PYXIS_NOTIFY}).proto == "Lunar 2021"
    assert guess_proto_from_name("FELICITA") == "Felicita"
    assert guess_proto_from_name("BOOKOO_SC 1234") == "Bookoo"

    # Instant-Stop BBW prediction unit test (target 36.0 g, lead 0.7 s, 2.0 g/s -> stops ~34.6 g)
    r = ScaleRunner("127.0.0.1", "/tmp/sr_selftest_cfg.json")
    r.enabled = True
    r.override_g = 36.0
    r.lead_s = 0.7
    r.shot_active = True
    r._shot_t0 = 0.0
    r._shot_w0 = 100.0
    r._shot_gs = 2
    fired = None
    for i in range(250):
        t = i * 0.1
        w = 100.0 + max(0.0, (t - 2.0) * 2.0)
        fired = r.step_bbw_sample(t, w)
        if fired is not None:
            break
    assert fired is not None, "Instant-Stop failed to trigger"
    sp, w_rel, w_pred, tg = fired
    assert sp == "/api/action/p2/stop" and 34.0 <= w_rel <= 35.5 and w_pred >= 36.0, f"unexpected {fired}"
    print(f"PASS acaia_bbw_bridge self-test (all 10 scale protocols + paged keyTea + Instant-Stop fired {sp} at {w_rel:.1f}g pred {w_pred:.1f}/{tg:.1f}g)")
    return 0


async def _discover_ble(BleakScanner, timeout: float = 4.0) -> List[Tuple[object, int]]:
    """Return list of (BLEDevice, rssi) compatible across bleak versions."""
    try:
        found = await BleakScanner.discover(timeout=timeout, return_adv=True)
        out = []
        for _addr, (dev, adv) in found.items():
            rssi = getattr(adv, "rssi", None)
            if rssi is None:
                rssi = getattr(dev, "rssi", -99)
            out.append((dev, int(rssi if rssi is not None else -99)))
        return out
    except TypeError:
        devs = await BleakScanner.discover(timeout=timeout)
        return [(d, int(getattr(d, "rssi", -99) or -99)) for d in devs]


def _format_scan_results(items: List[Tuple[object, int]]) -> List[dict]:
    rows = []
    seen = set()
    for dev, rssi in items:
        mac = str(getattr(dev, "address", "") or "").strip()
        name = str(getattr(dev, "name", "") or "").strip()
        if not mac or mac in seen:
            continue
        proto_hint = guess_proto_from_name(name)
        if not name and not proto_hint:
            continue
        seen.add(mac)
        rows.append({
            "name": name or mac,
            "mac": mac,
            "rssi": rssi,
            "proto_hint": proto_hint,
        })
    rows.sort(key=lambda r: (0 if r["proto_hint"] else 1, -r["rssi"]))
    return rows[:16]


async def run_ble(host: str, name_filter: Optional[str], cfg_path: str, api_port: int, siam_url: str) -> int:
    try:
        from bleak import BleakClient, BleakScanner
    except ImportError:
        print("ERROR: `bleak` is not installed.", file=sys.stderr)
        return 1

    runner = ScaleRunner(host, cfg_path=cfg_path, siam_url=siam_url)
    runner.start()
    srv = start_api_server(runner, api_port)
    buf = bytearray()

    print(
        f"YOUmod Instant-Stop Multi-Scale Runner started (YOU={host}, API=127.0.0.1:{api_port}, cfg={cfg_path})",
        flush=True,
    )
    try:
        while True:
            buf.clear()
            runner.reconnect_evt.clear()
            device = None
            while device is None:
                want_scan = runner.scan_evt.is_set()
                if want_scan:
                    runner.scan_evt.clear()
                try:
                    items = await _discover_ble(BleakScanner, timeout=4.5 if want_scan else 4.0)
                except Exception as exc:
                    if want_scan:
                        runner.set_scan_results([])
                    print(f"BLE scan error: {exc} (retrying in 5 s)", flush=True)
                    await asyncio.sleep(5.0)
                    continue

                if want_scan:
                    res = _format_scan_results(items)
                    runner.set_scan_results(res)
                    print(f"[{time.strftime('%H:%M:%S')}] BLE scan finished ({len(res)} devices)", flush=True)

                paired_mac, paired_name = runner.get_paired()
                paired_mac_u = paired_mac.upper()
                paired_name_u = paired_name.upper()

                # Sort candidates by RSSI so strongest matching scale wins
                items.sort(key=lambda pair: -pair[1])
                for d, _rssi in items:
                    nm = (getattr(d, "name", "") or "").strip()
                    nm_u = nm.upper()
                    mac_u = (getattr(d, "address", "") or "").strip().upper()
                    if paired_mac_u:
                        if mac_u == paired_mac_u:
                            device = d
                            break
                    elif paired_name_u:
                        if paired_name_u in nm_u:
                            device = d
                            break
                    elif name_filter:
                        if name_filter.upper() in nm_u:
                            device = d
                            break
                    elif guess_proto_from_name(nm):
                        device = d
                        break

                if device is None:
                    # Wait briefly, waking early if user hits Scan or Pair
                    for _ in range(15):
                        if runner.scan_evt.is_set() or runner.reconnect_evt.is_set():
                            runner.reconnect_evt.clear()
                            break
                        await asyncio.sleep(0.15)

            dev_name = (getattr(device, "name", "") or "").strip() or "Scale"
            dev_mac = (getattr(device, "address", "") or "").strip()
            print(f"[{time.strftime('%H:%M:%S')}] Found {dev_name} ({dev_mac}) — connecting...", flush=True)

            try:
                async with BleakClient(device) as client:
                    svcs = client.services
                    char_uuids = {c.uuid.lower() for s in svcs for c in s.characteristics}
                    sp = detect_scale_protocol(char_uuids, dev_name)
                    if sp is None:
                        print(
                            f"ERROR: No supported scale GATT characteristics on {dev_name} ({dev_mac})",
                            file=sys.stderr,
                            flush=True,
                        )
                        await asyncio.sleep(5.0)
                        continue

                    def on_notify(_handle, data: bytearray):
                        w = sp.parser(buf, bytes(data))
                        if w is not None:
                            runner.update_weight(w)

                    runner.set_scale_connected(True, dev_name, sp.proto, dev_mac)
                    await client.start_notify(sp.nt_uuid, on_notify)
                    if sp.wr_uuid and sp.handshake_pkts:
                        for idx, pkt in enumerate(sp.handshake_pkts):
                            await client.write_gatt_char(sp.wr_uuid, pkt, response=False)
                            if idx + 1 < len(sp.handshake_pkts):
                                await asyncio.sleep(0.15)
                    print(
                        f"[{time.strftime('%H:%M:%S')}] Connected {dev_name} [{sp.proto}] — Instant-Stop BBW active",
                        flush=True,
                    )

                    last_hb = time.monotonic()
                    while client.is_connected:
                        await asyncio.sleep(0.15)
                        if runner.reconnect_evt.is_set():
                            runner.reconnect_evt.clear()
                            print(f"[{time.strftime('%H:%M:%S')}] Reconnect requested — switching scale", flush=True)
                            break
                        if runner.scan_evt.is_set():
                            runner.scan_evt.clear()
                            try:
                                items = await _discover_ble(BleakScanner, timeout=4.5)
                                res = _format_scan_results(items)
                                runner.set_scan_results(res)
                                print(f"[{time.strftime('%H:%M:%S')}] Live BLE scan finished ({len(res)} devices)", flush=True)
                            except Exception as exc:
                                runner.set_scan_results([])
                                print(f"[{time.strftime('%H:%M:%S')}] Live BLE scan error: {exc}", flush=True)
                        if runner.tare_evt.is_set():
                            runner.tare_evt.clear()
                            if sp.wr_uuid and sp.tare_pkt:
                                try:
                                    await client.write_gatt_char(sp.wr_uuid, sp.tare_pkt, response=False)
                                    print(f"[{time.strftime('%H:%M:%S')}] Sent BLE tare to {dev_name} [{sp.proto}]", flush=True)
                                except Exception:
                                    pass
                        if sp.wr_uuid and sp.heartbeat_pkt and sp.heartbeat_s > 0 and (time.monotonic() - last_hb >= sp.heartbeat_s):
                            last_hb = time.monotonic()
                            try:
                                await client.write_gatt_char(sp.wr_uuid, sp.heartbeat_pkt, response=False)
                            except Exception:
                                break
            except Exception as exc:
                print(f"[{time.strftime('%H:%M:%S')}] Scale disconnected ({exc})", flush=True)
            finally:
                runner.set_scale_connected(False)
                print(f"[{time.strftime('%H:%M:%S')}] Scale offline — waiting for next power-on...", flush=True)
                await asyncio.sleep(2.0)
    except (KeyboardInterrupt, asyncio.CancelledError):
        pass
    finally:
        srv.shutdown()
        runner.close()
        print("ScaleRunner stopped.", flush=True)
    return 0


def main() -> int:
    default_cfg = "/meticulous-user/metmod/scalerunner_cfg.json" if os.path.isdir("/meticulous-user/metmod") else "./scalerunner_cfg.json"
    ap = argparse.ArgumentParser(description="YOUmod Instant-Stop BLE ScaleRunner (Acaia -> Sanremo YOU)")
    ap.add_argument("host", nargs="?", help="Sanremo YOU IP address (e.g. 192.168.1.162)")
    ap.add_argument("--hz", type=float, default=0.8, help="Legacy arg (kept for systemd compatibility)")
    ap.add_argument("--name", default=None, help="Optional BLE device name substring")
    ap.add_argument("--config", default=default_cfg, help="Path to persisted ScaleRunner JSON config")
    ap.add_argument("--api-port", type=int, default=8766, help="Localhost JSON control API port (default 8766)")
    ap.add_argument("--siam-url", default="http://127.0.0.1:8765", help="Local SIAM URL for YOU state")
    ap.add_argument("--self-test", action="store_true", help="Run offline unit tests")
    a = ap.parse_args()
    if a.self_test:
        return run_self_test()
    if not a.host:
        ap.error("specify Sanremo YOU IP address (or --self-test)")
    return asyncio.run(run_ble(a.host, a.name, a.config, a.api_port, a.siam_url))


if __name__ == "__main__":
    raise SystemExit(main())
