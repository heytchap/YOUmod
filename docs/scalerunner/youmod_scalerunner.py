#!/usr/bin/env python3
# Copyright (c) 2026 Taylor Chapman (heytchap) — All Rights Reserved.
# Licensed solely for personal, non-commercial use by individual Sanremo YOU owners (see LICENSE).
"""YOUmod Instant-Stop Multi-Scale BLE ScaleRunner -> Sanremo YOU (v1.4.1h).

Supports 12 BLE espresso scale protocols: Acaia (Lunar Classic & 2021/Pyxis/Pearl/Cinco/
Cosmo/Onyx/Umbra), Felicita (Arc/Parallel/Incline), Bookoo (Themis/Mini/Ultra), Decent Scale,
Timemore Black Mirror, DiFluid Microbalance, Varia AKU, Eureka Precisa / CFS-9002, Skale 2,
and Hiroia Jimmy.

Runs on any Linux, Raspberry Pi, or macOS host on the same LAN as your Sanremo YOU:
  - Connects directly to any supported BLE espresso scale at 10 Hz (0 ms lag).
  - Reads Sanremo YOU state from an optional local companion bridge or directly via /api/runtime.
  - Sends a gentle 8 s idle `keyTea` heartbeat so the Sanremo YOU lights its green Scale icon.
  - During an active shot, tares locally, tracks 10 Hz weight + 1.0 s smoothed flow, and fires
    the YOU's instant stop endpoint (WebSocket :81 + `/api/action/{p1,p2,p3,man}/stop`, < 100 ms)
    when predicted weight (`w_rel + flow * lead_s`) hits target (Override g or YOU Pro Mode).
  - Exposes a local JSON control/status API on 127.0.0.1:8766:
      GET  /status  -> live scale + YOU + BBW + scan_results JSON
      POST /config  -> update {enabled, override_g, lead_s} (persisted to JSON)
      POST /tare    -> send BLE tare command to connected scale
      POST /scan    -> trigger 4.5 s BLE scan and populate scan_results
      POST /pair    -> pin {mac, name} and connect immediately
      POST /unpair  -> clear pinned scale and resume auto-connect

Usage:
  python3 -u youmod_scalerunner.py 192.168.1.50
  python3 -u youmod_scalerunner.py --self-test
"""
import argparse
import asyncio
import base64
import collections
import http.client
import http.server
import json
import math
import os
import socket
import socketserver
import struct
import sys
import threading
import time
import urllib.request
from typing import Callable, Deque, List, Optional, Set, Tuple

# Multi-Scale BLE GATT UUIDs (see SCALE_PROTOCOLS.md + Acaia Open Protocol v1.0 §2.2)
ACAIA_OLD_CHAR = "00002a80-0000-1000-8000-00805f9b34fb"
ACAIA_PYXIS_WRITE = "49535343-8841-43f4-a8d4-ecbe34729bb3"
ACAIA_PYXIS_NOTIFY = "49535343-1e4d-4bd9-ba61-23c647249616"
ACAIA_FE40_WRITE = "0000fe41-8e22-4541-9d4c-21edae82ed19"
ACAIA_FE40_NOTIFY = "0000fe42-8e22-4541-9d4c-21edae82ed19"
ACAIA_NAME_PREFIXES = ("LUNAR", "ACAIA", "PYXIS", "PROCH", "PEARL", "CINCO", "COSMO", "INFOS", "UMBRA")
GRAMS_PER_OUNCE = 28.349523125

# Official Acaia Open Protocol v1.0 §7 name prefixes (longest match wins, ASCII A-Z case-insensitive)
ACAIA_MODEL_PREFIXES: Tuple[Tuple[str, str], ...] = (
    ("ACAIAL", "lunar"),
    ("ACAIAM-O", "onyx"),
    ("ACAIAP", "pearl"),
    ("ACAIAS", "other"),
    ("ACAIAS-P", "pyxis_2"),
    ("CINCO", "cinco"),
    ("COSMO", "cosmo"),
    ("INFOS", "pearl_or_lunar"),
    ("LUNAR-", "lunar"),
    ("PEARL", "pearl"),
    ("PEARLS", "pearl_s"),
    ("PROCHBT", "pearl_or_lunar"),
    ("PYXIS", "pyxis"),
    ("UMBRA", "umbra"),
)

ACAIA_MODEL_DISPLAY = {
    "cinco": "Cinco",
    "cosmo": "Cosmo",
    "lunar": "Lunar",
    "onyx": "Onyx",
    "other": "Acaia",
    "pearl": "Pearl",
    "pearl_or_lunar": "Pearl/Lunar",
    "pearl_s": "Pearl S",
    "pyxis": "Pyxis",
    "pyxis_2": "Pyxis2",
    "umbra": "Umbra",
}


def _acaia_ascii_upper(s: str) -> str:
    return "".join(chr(ord(c) - 32) if "a" <= c <= "z" else c for c in s)


def acaia_model_from_name(name: str) -> Optional[str]:
    """Strict Acaia Open Protocol v1.0 §2.1 / §7 model identification."""
    if not name:
        return None
    up = _acaia_ascii_upper(name)
    best_model: Optional[str] = None
    best_len = 0
    for prefix, model in ACAIA_MODEL_PREFIXES:
        if up.startswith(prefix) and len(prefix) > best_len:
            best_model = model
            best_len = len(prefix)
    return best_model


def acaia_name_needs_heartbeat(name: str) -> bool:
    """Open Protocol §5.1: ONLY scales whose name begins with PROCHBT need 2.0 s heartbeat."""
    return bool(name) and _acaia_ascii_upper(name).startswith("PROCHBT")


def acaia_model_has_timer(model: Optional[str]) -> bool:
    return model is not None and model not in ("umbra", "other")


def acaia_model_timer_len(model: Optional[str]) -> int:
    return 4 if model == "onyx" else 3


def acaia_model_status_unit_offset(model: Optional[str]) -> Optional[int]:
    if model == "onyx":
        return None
    if model in ("cosmo", "other", "pyxis_2", "umbra"):
        return 4
    return 2


def acaia_model_decimals_from_status(model: Optional[str]) -> bool:
    return model in ("cinco", "pyxis")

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
    ("Varia AKU", ("VARIA", "AKU")),
    ("Eureka", ("CFS-9002", "EUREKA", "PRECISA", "LSJ-001")),
    ("Skale 2", ("SKALE",)),
    ("Hiroia", ("JIMMY", "HIROIA")),
]


def is_varia_aku_name(name: str) -> bool:
    upper = (name or "").upper()
    return ("VARIA" in upper) or ("AKU" in upper)


def guess_proto_from_name(name: str) -> str:
    upper = (name or "").strip().upper()
    if not upper:
        return ""
    for proto_hint, prefixes in KNOWN_SCALE_PREFIXES:
        if any(upper.startswith(p) for p in prefixes):
            return proto_hint
    if is_varia_aku_name(upper):
        return "Varia AKU"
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


def acaia_status_req() -> bytes:
    return acaia_encode(0x06, bytes([0x00]))


def acaia_timer_cmd(counter: int, action: int) -> bytes:
    return acaia_encode(0x0D, bytes([counter & 0xFF, action & 0xFF]))


def parse_weight_bytes(
    p: bytes,
    decimals_from_status: bool = False,
    status_is_oz: bool = False,
) -> Optional[float]:
    """Decode a 6-byte Acaia weight payload -> grams (Open Protocol v1.0 §6.2 & §6.7)."""
    if len(p) < 6:
        return None
    raw = p[0] | (p[1] << 8) | (p[2] << 16) | (p[3] << 24)
    dec = (4 if status_is_oz else 2) if decimals_from_status else p[4]
    if dec > 5:
        return None
    div = (1.0, 10.0, 100.0, 1000.0, 10000.0, 100000.0)[dec]
    val = raw / div
    is_oz = status_is_oz if decimals_from_status else (dec >= 3)
    if is_oz:
        val *= GRAMS_PER_OUNCE
    if (p[5] & 0x02) and raw != 0:
        val = -val
    return val


class AcaiaStreamState:
    """Stateful Acaia Open Protocol v1.0 stream decoder (battery, Cinco/Pyxis status unit, 0x0C/0x08/0x0D)."""

    def __init__(self, model: Optional[str] = None):
        self.model = model
        self.battery_pct: Optional[int] = None
        self.status_is_oz: bool = False
        self.has_valid_frame: bool = False
        self.weight_stable: bool = True

    def parse(self, buf: bytearray) -> Optional[float]:
        latest: Optional[float] = None
        tlen = acaia_model_timer_len(self.model)
        dec_from_status = acaia_model_decimals_from_status(self.model)
        uidx = acaia_model_status_unit_offset(self.model)
        while True:
            idx = buf.find(b"\xEF\xDD")
            if idx < 0:
                if len(buf) > 1:
                    if buf[-1] == 0xEF:
                        del buf[:-1]
                    else:
                        buf.clear()
                return latest
            if idx > 0:
                del buf[:idx]
            if len(buf) < 4:
                return latest
            mtype = buf[2]
            if mtype == 0x0C:
                plen = buf[3]
                if plen == 0:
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
                elif plen <= 64 and len(buf) >= total_exc:
                    c1e, c2e = acaia_cksum(bytes(buf[3 : 4 + plen]))
                    if buf[4 + plen] == c1e and buf[4 + plen + 1] == c2e:
                        ev = bytes(buf[4 : 4 + plen])
                        del buf[:total_exc]
                    else:
                        del buf[:2]
                        continue
                else:
                    del buf[:2]
                    continue
                self.has_valid_frame = True
                pos = 0
                while pos < len(ev):
                    sub = ev[pos]
                    if sub == 0x05:
                        if pos + 7 > len(ev):
                            break
                        w = parse_weight_bytes(ev[pos + 1 : pos + 7], dec_from_status, self.status_is_oz)
                        if w is None:
                            break
                        latest = w
                        self.weight_stable = (ev[pos + 6] & 0x01) == 0
                        pos += 7
                    elif sub == 0x06:
                        if pos + 2 > len(ev):
                            break
                        bat = ev[pos + 1]
                        if bat <= 100:
                            self.battery_pct = bat
                        pos += 2
                    elif sub == 0x07:
                        if pos + 1 + tlen > len(ev):
                            break
                        pos += 1 + tlen
                    elif sub == 0x08:  # Key item: 1 byte (§6.1)
                        if pos + 2 > len(ev):
                            break
                        pos += 2
                    elif sub == 0x0B:  # Acknowledgement item: 2 bytes (§6.1)
                        if pos + 3 > len(ev):
                            break
                        pos += 3
                    else:
                        break
            elif mtype == 0x08:  # Status message (§6.5)
                plen = buf[3]
                if plen == 0:
                    del buf[:2]
                    continue
                total = 3 + plen + 2
                if len(buf) < total:
                    return latest
                pl = bytes(buf[3 : 3 + plen])
                c1, c2 = acaia_cksum(pl)
                if buf[3 + plen] != c1 or buf[3 + plen + 1] != c2:
                    del buf[:2]
                    continue
                self.has_valid_frame = True
                if len(pl) >= 2:
                    bat = pl[1] & 0x7F
                    if bat <= 100:
                        self.battery_pct = bat
                if uidx is not None and len(pl) > uidx:
                    u = pl[uidx] & 0x7F
                    self.status_is_oz = u in (0x01, 0x05)
                del buf[:total]
            elif mtype == 0x0D:  # Timer message (§6.8): 2-byte payload, no length byte
                if len(buf) < 7:
                    return latest
                c1, c2 = acaia_cksum(bytes(buf[3:5]))
                if buf[5] != c1 or buf[6] != c2:
                    del buf[:2]
                    continue
                self.has_valid_frame = True
                del buf[:7]
            elif mtype == 0x05:  # Legacy direct weight frame
                if len(buf) < 11:
                    return latest
                c1, c2 = acaia_cksum(bytes(buf[3:9]))
                if buf[9] != c1 or buf[10] != c2:
                    del buf[:2]
                    continue
                self.has_valid_frame = True
                w = parse_weight_bytes(bytes(buf[3:9]), dec_from_status, self.status_is_oz)
                if w is not None:
                    latest = w
                del buf[:11]
            else:
                del buf[:2]
        return latest


def parse_acaia_packets(buf: bytearray, model: Optional[str] = None) -> Optional[float]:
    """Consume complete 0xEF 0xDD frames from buf and return the latest weight in grams."""
    return AcaiaStreamState(model=model).parse(buf)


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


def parse_varia_aku_packet(data: bytes) -> Optional[float]:
    """Decode Varia AKU (Pro/Micro/Mini/Plus) weight packet (d[1]==0x01, sign bit 0x10 in d[3], 20-bit BE / 100)."""
    if len(data) < 6 or data[1] != 0x01:
        return None
    sign = -1.0 if (data[3] & 0x10) else 1.0
    raw = ((data[3] & 0x0F) << 16) | (data[4] << 8) | data[5]
    return sign * (raw / 100.0)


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
        acaia_state: Optional[AcaiaStreamState] = None,
    ):
        self.proto = proto
        self.wr_uuid = wr_uuid
        self.nt_uuid = nt_uuid
        self.handshake_pkts = handshake_pkts
        self.heartbeat_pkt = heartbeat_pkt
        self.heartbeat_s = heartbeat_s
        self.tare_pkt = tare_pkt
        self.parser = parser
        self.acaia_state = acaia_state


def detect_scale_protocol(char_uuids: Set[str], dev_name: str = "") -> Optional[ScaleProtocol]:
    """Match discovered GATT characteristic UUIDs to a supported scale protocol."""
    uuids = {u.lower() for u in char_uuids}
    acaia_model = acaia_model_from_name(dev_name)
    needs_hb = acaia_name_needs_heartbeat(dev_name)

    def _make_acaia(proto_label: str, wr: str, nt: str) -> ScaleProtocol:
        st = AcaiaStreamState(model=acaia_model)

        def _parse(buf: bytearray, data: bytes) -> Optional[float]:
            buf.extend(data)
            return st.parse(buf)

        # Open Protocol §4: PROCHBT sends heartbeat first, then Identify -> 150ms -> Notify Req -> Status Req
        hs = ([acaia_heartbeat()] if needs_hb else []) + [acaia_ident(), acaia_notify_cfg(), acaia_status_req()]
        return ScaleProtocol(
            proto_label, wr, nt,
            hs,
            acaia_heartbeat() if needs_hb else None,
            2.0 if needs_hb else 0.0,
            acaia_tare(),
            _parse,
            acaia_state=st,
        )

    if ACAIA_PYXIS_WRITE in uuids and ACAIA_PYXIS_NOTIFY in uuids:
        return _make_acaia("Lunar 2021", ACAIA_PYXIS_WRITE, ACAIA_PYXIS_NOTIFY)
    if ACAIA_FE40_WRITE in uuids and ACAIA_FE40_NOTIFY in uuids:
        lbl = ACAIA_MODEL_DISPLAY.get(acaia_model or "", "Acaia")
        return _make_acaia(lbl, ACAIA_FE40_WRITE, ACAIA_FE40_NOTIFY)
    if ACAIA_OLD_CHAR in uuids:
        return _make_acaia("Lunar Classic", ACAIA_OLD_CHAR, ACAIA_OLD_CHAR)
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
            [led_on], led_on, 5.0, bytes([0x03, 0x0F, 0x01, 0x00, 0x00, 0x01, 0x0C]),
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
    if EUREKA_NOTIFY_1 in uuids and is_varia_aku_name(dev_name):
        return ScaleProtocol(
            "Varia AKU", EUREKA_WRITE_1 if EUREKA_WRITE_1 in uuids else None, EUREKA_NOTIFY_1,
            [], None, 0.0, bytes([0xFA, 0x82, 0x01, 0x01, 0x82]),
            lambda _b, d: parse_varia_aku_packet(d),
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
    if gs in (4, 6) or sp in (5, 6):
        return "/api/action/man/stop"
    return "/api/action/p1/stop"


class YouHttpClient:
    """Clean single-packet HTTP/1.1 Connection: close helper for Sanremo YOU."""

    def __init__(self, host: str, port: int = 80, timeout: float = 2.0):
        self.host = host
        self.port = port
        self.timeout = timeout

    def get(self, path: str, timeout: Optional[float] = None) -> Tuple[bool, bytes]:
        conn: Optional[http.client.HTTPConnection] = None
        try:
            conn = http.client.HTTPConnection(self.host, self.port, timeout=(self.timeout if timeout is None else timeout))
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

    def send_keytea(self, val: int, timeout: Optional[float] = None) -> Tuple[bool, str]:
        ok, body = self.get(f"/api/doses/keyTea/{val}", timeout=timeout)
        txt = body.decode("utf-8", errors="replace").strip()[:120]
        if not ok:
            return False, txt
        low = txt.replace(" ", "").lower()
        if '"result":false' in low:
            return False, txt
        return (('"result":true' in low) or (len(txt) > 0)), txt

    def send_ws_stop(self, group_id: int = 1, timeout: float = 0.8) -> Tuple[bool, str]:
        """Minimal RFC 6455 WebSocket stop over port 81 ({key:220,id:1,value:0} -> Modbus 21 universal stop on Power 12.36+)."""
        sock: Optional[socket.socket] = None
        try:
            sock = socket.create_connection((self.host, 81), timeout=timeout)
            sock.settimeout(timeout)
            key = base64.b64encode(os.urandom(16)).decode("ascii")
            req = (
                f"GET / HTTP/1.1\r\nHost: {self.host}\r\nUpgrade: websocket\r\nConnection: Upgrade\r\n"
                f"Sec-WebSocket-Key: {key}\r\nSec-WebSocket-Version: 13\r\n\r\n"
            )
            sock.sendall(req.encode("ascii"))
            resp = b""
            while b"\r\n\r\n" not in resp and len(resp) < 2048:
                chunk = sock.recv(512)
                if not chunk:
                    return False, "ws_eof"
                resp += chunk
            first = resp.split(b"\r\n", 1)[0].decode("ascii", errors="replace")
            if " 101 " not in first:
                return False, first[:80]
            gid = group_id if 1 <= group_id <= 4 else 1
            payload = f'{{"key":220,"id":{gid},"value":0}}'.encode("ascii")
            mask = os.urandom(4)
            hdr = bytes([0x81, 0x80 | len(payload)]) + mask
            masked = bytes(b ^ mask[i & 3] for i, b in enumerate(payload))
            sock.sendall(hdr + masked)
            # Hold open briefly (~140 ms) without premature SHUT_WR so Sanremo's ESP32 finishes
            # parsing key:220 and forwarding Modbus 21 -> Power v2_rkey_cb() before close().
            deadline = time.monotonic() + 0.14
            try:
                while time.monotonic() < deadline:
                    rem = max(0.01, deadline - time.monotonic())
                    sock.settimeout(min(0.05, rem))
                    try:
                        chunk = sock.recv(512)
                        if not chunk:
                            break
                    except socket.timeout:
                        continue
            except Exception:
                pass
            return True, f"ws101/id={gid}"
        except Exception as exc:
            return False, str(exc)[:80]
        finally:
            if sock is not None:
                try:
                    sock.close()
                except Exception:
                    pass


class ShotTargetSync:
    """Bounded mid-shot per-profile target-weight sync (Issue #62 fix, 1:1 parity with bbw_model.h)."""

    FIRST_RETRY_S = 1.5
    CONFIRM_S = 3.5
    RETRY_INTERVAL_S = 1.2
    MAX_WINDOW_S = 12.0

    def __init__(self):
        self.reset()

    def reset(self):
        self._active = False
        self._synced = True
        self._t0 = 0.0
        self._next_poll = 0.0
        self._initial_tg = 0.0
        self._t0_got_tg = False
        self._t0_tg = 0.0
        self.attempts = 0

    def start_shot(self, shot_t0: float, override_active: bool, pre_shot_tg: float):
        self._active = not override_active
        self._synced = override_active
        self._t0 = shot_t0
        self._next_poll = shot_t0 + self.FIRST_RETRY_S
        self._initial_tg = pre_shot_tg if pre_shot_tg >= 5.0 else 0.0
        self._t0_got_tg = False
        self._t0_tg = 0.0
        self.attempts = 0

    def note_start_poll(self, got_target: bool, target_g: float):
        if not self._active:
            return
        if got_target:
            self._t0_got_tg = True
            self._t0_tg = target_g if target_g >= 5.0 else 0.0

    @property
    def is_synced(self) -> bool:
        return self._synced

    def poll_due(self, now: float, override_active: bool, busy: bool = False) -> bool:
        if not self._active or self._synced or override_active or busy:
            return False
        if (now - self._t0) >= self.MAX_WINDOW_S:
            return False
        return now >= self._next_poll

    def on_poll_result(self, now: float, got_target: bool, target_g: float) -> bool:
        if not self._active or self._synced:
            return self._synced
        self.attempts += 1
        dt = now - self._t0
        if got_target:
            norm_tg = target_g if target_g >= 5.0 else 0.0
            changed_pre = abs(norm_tg - self._initial_tg) >= 0.05
            changed_t0 = (not self._t0_got_tg) or abs(norm_tg - self._t0_tg) >= 0.05
            if dt >= self.CONFIRM_S or (changed_pre and changed_t0):
                self._synced = True
                self._active = False
                return True
            self._next_poll = max(now + self.RETRY_INTERVAL_S, self._t0 + self.CONFIRM_S)
            return False
        if dt >= self.MAX_WINDOW_S:
            self._active = False
            return False
        self._next_poll = now + self.RETRY_INTERVAL_S
        return False


class IdleTargetSync:
    """Idle /api/doses target-sync scheduler (Issue #67 fix, 1:1 parity with bbw_model.h)."""

    STARTUP_WIN_S = 90.0
    FAST_SYNC_WIN_S = 80.0
    FAST_POLL_S = 0.75
    STEADY_POLL_S = 1.40
    PRE_HB_READ_MIN_S = 0.60

    def __init__(self):
        self.reset()

    def reset(self):
        self._has_basket = False
        self._last_basket_mm = -1
        self._has_dose = False
        self._last_dose_g = -1.0
        self._fast_until = 0.0
        self._last_target_rx = 0.0

    def fast_active(self, now: float) -> bool:
        return self._fast_until > 0.0 and now <= self._fast_until

    def arm_fast_sync(self, now: float, dur_s: float = FAST_SYNC_WIN_S):
        until = now + dur_s
        if until > self._fast_until:
            self._fast_until = until

    def reset_on_reconnect(self, now: float, override_active: bool):
        if not override_active:
            self.arm_fast_sync(now)

    def on_basket_mm(self, now: float, bm: int, override_active: bool) -> bool:
        changed = self._has_basket and (bm != self._last_basket_mm)
        self._has_basket = True
        self._last_basket_mm = bm
        if changed and not override_active:
            self.arm_fast_sync(now)
            return True
        return False

    def on_dose_g(self, now: float, dg: float, override_active: bool) -> bool:
        changed = self._has_dose and (abs(dg - self._last_dose_g) >= 0.25)
        self._has_dose = True
        self._last_dose_g = dg
        if changed and not override_active:
            self.arm_fast_sync(now)
            return True
        return False

    def on_target_received(self, now: float):
        self._last_target_rx = now
        self._fast_until = 0.0

    def on_shot_end(self, now: float, midshot_synced: bool, override_active: bool):
        if not midshot_synced and not override_active:
            self.arm_fast_sync(now)

    def poll_interval_s(self, now: float, need_startup_sync: bool) -> float:
        if self._fast_until > 0.0 and now > self._fast_until:
            self._fast_until = 0.0
        if need_startup_sync or self.fast_active(now):
            return self.FAST_POLL_S
        return self.STEADY_POLL_S

    def should_read_before_hb(self, now: float, last_doses_poll: float) -> bool:
        return last_doses_poll <= 0.0 or (now - last_doses_poll) >= self.PRE_HB_READ_MIN_S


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
        self.auto_tune_lead = False
        self.auto_tare = False
        self.first_drop_adv = False
        self.stage_weights = ""
        self.viz_en = False
        self.viz_user = ""
        self.viz_pass = ""
        self.viz_profile = ""
        self.mqtt_en = False
        self.mqtt_host = ""
        self.mqtt_port = 1883
        self.mqtt_user = ""
        self.mqtt_pass = ""
        self.mqtt_prefix = "youmod"
        self.paired_mac = ""
        self.paired_name = ""
        self.learned_loss_ml = 0.0
        self.learned_loss_sd_ml = 0.0
        self.hub_flow_gain = 1.0
        self._load_cfg()

        # Live scale & YOU state
        self.connected = False
        self.has_weight = False
        self.scale_name = ""
        self.scale_mac = ""
        self.proto = ""
        self.battery_pct: Optional[int] = None
        self.scanning = False
        self.scan_results: List[dict] = []
        self.live_g = 0.0
        self.rel_g = 0.0
        self.flow_gps = 0.0
        self.you_online = False
        self.you_target_g = 0.0
        self.you_dose_g = 0.0
        self.you_loss_ml = 0.0
        self.you_c_ml_per_bar = 0.8
        self.you_pwr_ver = 0
        self.you_disp_ver = 0
        self.basket_mm = 0
        self.group_status = 0
        self.status_phase = 0
        self.shot_active = False
        self.shot_stopped = False
        self.stop_verified = False
        self.stop_attempts = 0
        self.stop_path = ""
        self.stop_status = ""
        self.stops = 0
        self.tare_attempts = 0
        self.tare_ok = 0
        self.tare_fail = 0
        self._auto_tare_retries = 0
        self._auto_tare_t0 = 0.0
        self.last_stop = "--"
        self.last_settled_g: Optional[float] = None
        self.last_overshoot_g: Optional[float] = None
        self.suggested_lead_s: Optional[float] = None
        self.opv_warn = False
        self.last_loss_ml = 0.0
        self.opv_slope_mlps = 0.0
        self.first_drop_ms = 0
        self.stage_adv_fired = 0
        self.viz_last = "idle"
        self._fd_seen = False
        self._p_stab_seen = False
        self._p_stab_ref = 0.0
        self._p_stab_t0 = 0.0
        self._sat_seen = False
        self._sat_t0 = 0.0
        self._sat_loss0 = 0.0
        self._sat_w0 = 0.0
        self._drift_over_t0: Optional[float] = None
        self._drift_warn = False
        self.last_weight_ts = 0.0
        self.last_connected_ts = 0.0
        self.weight_mode = "offline"  # "live" | "predicted_anchor" | "predicted_prior" | "offline"
        self.model_active = False
        self.shot_used_model = False
        self.v_in_ml = 0.0
        self.p_bar = 0.0

        # Internal shot tracking + Virtual-Scale predictive continuity + 10 Hz trace + 3.5 s post-stop drip settle
        self._shot_id = 0
        self._shot_t0 = 0.0
        self._shot_end_ts = 0.0
        self._shot_w0 = 0.0
        self._shot_has_w0 = False
        self._shot_had_scale = False
        self._shot_gs = 0
        self._shot_sp = 0
        self._hit_cnt = 0
        self._hist: Deque[Tuple[float, float]] = collections.deque(maxlen=10)
        self._trace_cur: List[dict] = []
        self._last_trace: dict = {"shot_id": 0, "samples": []}
        self._settle_pending = False
        self._settle_bbw_stopped = False
        self._settle_seen = False
        self._settle_prev = 0.0
        self._settle_peak = 0.0
        self._stop_verifying = False
        self._stop_knock_sent = False
        self._stop_ws_sent = False
        self._stop_sweep_sent = False
        self._doses_loss_seen = False
        self._idle_tgt_sync = IdleTargetSync()
        self._stop_last_try = 0.0
        self._stop_http_ok = False
        self._stop_ts = 0.0
        self._stop_w_rel = 0.0
        self._stop_flow = 0.0
        self._stop_target = 0.0
        # Hardening & Virtual-Scale dead-reckoning state
        self._idle_confirm_cnt = 0
        self._last_online_ts = 0.0
        self._idle_last_vol_ml = 0.0
        self._rt_v_valid = False
        self._rt_has_p = False
        self._rt_ts = 0.0
        self._anchor_valid = False
        self._anchor_w_g = 0.0
        self._anchor_v_ml = 0.0
        self._anchor_p_bar = 0.0
        self._model_w_base = 0.0
        self._model_flow = 0.0
        self._model_prev_v = 0.0
        self._model_prev_ts = 0.0
        self._model_last_w = 0.0
        self._live_prev_rel = 0.0
        self._spike_cnt = 0
        self._reconnect_rejected = False
        self._shot_end_v_ml = 0.0

        self.thread = threading.Thread(target=self._run, daemon=True)

    def start(self):
        self.thread.start()

    def _load_cfg(self):
        try:
            with open(self.cfg_path, "r", encoding="utf-8") as f:
                c = json.load(f)
            self.enabled = bool(c.get("enabled", True))
            self.override_g = max(0.0, min(350.0, float(c.get("override_g", 0.0))))
            self.lead_s = max(0.0, min(3.0, float(c.get("lead_s", 0.7))))
            self.auto_tune_lead = bool(c.get("auto_tune_lead", False))
            self.auto_tare = bool(c.get("auto_tare", False))
            self.first_drop_adv = bool(c.get("first_drop_adv", False))
            self.stage_weights = str(c.get("stage_weights", "") or "").strip()[:63]
            self.viz_en = bool(c.get("viz_en", False))
            self.viz_user = str(c.get("viz_user", "") or "").strip()[:63]
            self.viz_pass = str(c.get("viz_pass", "") or "").strip()[:63]
            self.viz_profile = str(c.get("viz_profile", "") or "").strip()[:39]
            self.mqtt_en = bool(c.get("mqtt_en", False))
            self.mqtt_host = str(c.get("mqtt_host", "") or "").strip()[:63]
            self.mqtt_port = int(c.get("mqtt_port", 1883) or 1883)
            self.mqtt_user = str(c.get("mqtt_user", "") or "").strip()[:39]
            self.mqtt_pass = str(c.get("mqtt_pass", "") or "").strip()[:39]
            self.mqtt_prefix = str(c.get("mqtt_prefix", "youmod") or "youmod").strip()[:31]
            self.paired_mac = str(c.get("paired_mac", "") or "").strip()
            self.paired_name = str(c.get("paired_name", "") or "").strip()
            ll = float(c.get("learned_loss_ml", 0.0) or 0.0)
            self.learned_loss_ml = ll if 15.0 <= ll <= 120.0 else 0.0
            ll_sd = float(c.get("learned_loss_sd_ml", 0.0) or 0.0)
            self.learned_loss_sd_ml = ll_sd if 15.0 <= ll_sd <= 120.0 else 0.0
            fg = float(c.get("hub_flow_gain", 1.0) or 1.0)
            self.hub_flow_gain = fg if 0.70 <= fg <= 1.30 else 1.0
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
                        "auto_tune_lead": self.auto_tune_lead,
                        "auto_tare": self.auto_tare,
                        "first_drop_adv": self.first_drop_adv,
                        "stage_weights": self.stage_weights,
                        "viz_en": self.viz_en,
                        "viz_user": self.viz_user,
                        "viz_pass": self.viz_pass,
                        "viz_profile": self.viz_profile,
                        "mqtt_en": self.mqtt_en,
                        "mqtt_host": self.mqtt_host,
                        "mqtt_port": self.mqtt_port,
                        "mqtt_user": self.mqtt_user,
                        "mqtt_pass": self.mqtt_pass,
                        "mqtt_prefix": self.mqtt_prefix,
                        "paired_mac": self.paired_mac,
                        "paired_name": self.paired_name,
                        "learned_loss_ml": round(self.learned_loss_ml, 1),
                        "learned_loss_sd_ml": round(self.learned_loss_sd_ml, 1),
                        "hub_flow_gain": round(self.hub_flow_gain, 4),
                    },
                    f,
                    indent=2,
                )
            os.replace(tmp, self.cfg_path)
        except Exception as exc:
            print(f"[ScaleRunner] Failed saving config: {exc}", flush=True)

    def update_config(
        self,
        enabled: Optional[bool] = None,
        override_g: Optional[float] = None,
        lead_s: Optional[float] = None,
        auto_tune_lead: Optional[bool] = None,
        auto_tare: Optional[bool] = None,
        first_drop_adv: Optional[bool] = None,
        stage_weights: Optional[str] = None,
        viz_en: Optional[bool] = None,
        viz_user: Optional[bool] = None,
        viz_pass: Optional[bool] = None,
        viz_profile: Optional[str] = None,
        mqtt_en: Optional[bool] = None,
        mqtt_host: Optional[str] = None,
        mqtt_port: Optional[int] = None,
        mqtt_prefix: Optional[str] = None,
    ) -> dict:
        with self.lock:
            if enabled is not None:
                self.enabled = bool(enabled)
            if override_g is not None:
                self.override_g = max(0.0, min(350.0, float(override_g)))
            if lead_s is not None:
                self.lead_s = max(0.0, min(3.0, float(lead_s)))
            if auto_tune_lead is not None:
                self.auto_tune_lead = bool(auto_tune_lead)
            if auto_tare is not None:
                self.auto_tare = bool(auto_tare)
            if first_drop_adv is not None:
                self.first_drop_adv = bool(first_drop_adv)
            if stage_weights is not None:
                self.stage_weights = str(stage_weights).strip()[:63]
            if viz_en is not None:
                self.viz_en = bool(viz_en)
            if viz_user is not None:
                self.viz_user = str(viz_user).strip()[:63]
            if viz_pass is not None:
                self.viz_pass = str(viz_pass).strip()[:63]
            if viz_profile is not None:
                self.viz_profile = str(viz_profile).strip()[:39]
            if mqtt_en is not None:
                self.mqtt_en = bool(mqtt_en)
            if mqtt_host is not None:
                self.mqtt_host = str(mqtt_host).strip()[:63]
            if mqtt_port is not None:
                self.mqtt_port = max(1, min(65535, int(mqtt_port)))
            if mqtt_prefix is not None:
                self.mqtt_prefix = (str(mqtt_prefix).strip() or "youmod")[:31]
            self._save_cfg()
        print(
            f"[{time.strftime('%H:%M:%S')}] Config saved: enabled={self.enabled} override={self.override_g:.1f}g lead={self.lead_s:.2f}s auto_tune={self.auto_tune_lead} auto_tare={self.auto_tare}",
            flush=True,
        )
        return self.snapshot()

    def apply_tuned_lead(self) -> dict:
        with self.lock:
            if self.suggested_lead_s is not None:
                self.lead_s = max(0.10, min(2.50, round(float(self.suggested_lead_s), 2)))
                self._save_cfg()
                print(f"[{time.strftime('%H:%M:%S')}] Applied suggested drip lead -> {self.lead_s:.2f}s", flush=True)
        return self.snapshot()

    def last_shot_trace(self) -> dict:
        with self.lock:
            return dict(self._last_trace)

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
        now = time.monotonic()
        with self.lock:
            self.connected = on
            if on:
                self.scale_name = name
                self.scale_mac = mac
                self.proto = proto
                self.last_connected_ts = now
            else:
                self.has_weight = False
                self.scale_name = ""
                self.scale_mac = ""
                self.proto = ""
                self.battery_pct = None
                if not self.model_active:
                    self.flow_gps = 0.0

    def update_battery(self, pct: Optional[int]):
        if pct is None or not (0 <= pct <= 100):
            return
        with self.lock:
            self.battery_pct = int(pct)

    def update_weight(self, w: float, now: Optional[float] = None):
        if not (isinstance(w, (int, float)) and math.isfinite(w) and -5000.0 <= w <= 5000.0):
            return
        ts = time.monotonic() if now is None else now
        with self.lock:
            self.live_g = float(w)
            self.has_weight = True
            self.last_weight_ts = ts
            self.last_connected_ts = ts

    @staticmethod
    def _basket_hs_extra_ml(d: int) -> float:
        return float(((58 - d) * 3 + 2) // 4) if 41 <= d <= 57 else 0.0

    def _is_stepdown_locked(self) -> bool:
        return 41 <= self.basket_mm <= 57

    def _active_learned_loss_locked(self) -> float:
        return self.learned_loss_sd_ml if self._is_stepdown_locked() else self.learned_loss_ml

    def _effective_loss_prior_locked(self) -> float:
        ll = self._active_learned_loss_locked()
        if 15.0 <= ll <= 120.0:
            return ll
        if 15.0 <= self.you_loss_ml <= 120.0:
            return self.you_loss_ml
        hs = self._basket_hs_extra_ml(self.basket_mm)
        if self.you_dose_g >= 6.0:
            return max(15.0, min(120.0, self.you_dose_g * 2.0 + 8.0 + hs))
        return 44.0 + hs

    def _effective_c_locked(self) -> float:
        return self.you_c_ml_per_bar if 0.1 <= self.you_c_ml_per_bar <= 3.0 else 0.8

    def _scale_is_live_locked(self, now: float, stale_s: float = 1.5) -> bool:
        return bool(self.connected and self.has_weight and (now - self.last_weight_ts) <= stale_s)

    def snapshot(self) -> dict:
        with self.lock:
            eff_target = self.override_g if self.override_g >= 5.0 else self.you_target_g
            return {
                "version": "1.4.1d",
                "you_online": self.you_online,
                "you_host": self.host,
                "connected": self.connected,
                "has_weight": self.has_weight,
                "scale_name": self.scale_name,
                "scale_mac": self.scale_mac,
                "proto": self.proto,
                "battery_pct": -1 if self.battery_pct is None else self.battery_pct,
                "paired_mac": self.paired_mac,
                "paired_name": self.paired_name,
                "scanning": self.scanning,
                "scan_results": list(self.scan_results),
                "live_g": round(self.live_g, 1),
                "rel_g": round(self.rel_g, 1),
                "flow_gps": round(self.flow_gps, 1),
                "you_target_g": round(self.you_target_g, 1),
                "you_dose_g": round(self.you_dose_g, 1),
                "you_loss_ml": round(self.you_loss_ml, 1),
                "you_c_ml_per_bar": round(self.you_c_ml_per_bar, 2),
                "learned_loss_ml": round(self.learned_loss_ml, 1),
                "learned_loss_sd_ml": round(self.learned_loss_sd_ml, 1),
                "basket_mm": self.basket_mm,
                "hub_flow_gain": round(self.hub_flow_gain, 4),
                "opv_warn": self.opv_warn,
                "last_loss_ml": round(self.last_loss_ml, 1),
                "opv_slope_mlps": round(self.opv_slope_mlps, 2),
                "first_drop_ms": int(self.first_drop_ms),
                "first_drop_adv": self.first_drop_adv,
                "stage_weights": self.stage_weights,
                "stage_adv_fired": self.stage_adv_fired,
                "viz_en": self.viz_en,
                "viz_last": self.viz_last,
                "mqtt_en": self.mqtt_en,
                "mqtt_host": self.mqtt_host,
                "mqtt_prefix": self.mqtt_prefix,
                "you_pwr_ver": self.you_pwr_ver,
                "you_disp_ver": self.you_disp_ver,
                "weight_mode": self.weight_mode,
                "model_active": self.model_active,
                "shot_used_model": self.shot_used_model,
                "v_in_ml": round(self.v_in_ml, 1),
                "p_bar": round(self.p_bar, 1),
                "override_g": round(self.override_g, 1),
                "active_target_g": round(eff_target, 1),
                "target_source": "Override" if self.override_g >= 5.0 else "Synced from YOU",
                "lead_s": round(self.lead_s, 2),
                "auto_tune_lead": self.auto_tune_lead,
                "auto_tare": self.auto_tare,
                "tare_attempts": self.tare_attempts,
                "tare_ok": self.tare_ok,
                "tare_fail": self.tare_fail,
                "last_settled_g": self.last_settled_g,
                "last_overshoot_g": self.last_overshoot_g,
                "suggested_lead_s": self.suggested_lead_s,
                "enabled": self.enabled,
                "shot_active": self.shot_active,
                "shot_stopped": self.shot_stopped,
                "stop_verified": self.stop_verified,
                "stop_attempts": self.stop_attempts,
                "stop_path": self.stop_path,
                "stop_status": self.stop_status,
                "group_status": self.group_status,
                "status_phase": self.status_phase,
                "stops": self.stops,
                "last_stop": self.last_stop,
            }

    def apply_hub_calibration(self, flow_gain: Optional[float] = None, headspace_ml: Optional[float] = None) -> dict:
        """Idle-only bounded calibration sync from YOUmod Hub (never alters live BBW scale tracking)."""
        with self.lock:
            if self.shot_active:
                raise PermissionError("Refusing calibration update while shot is active")
            if flow_gain is not None:
                fg = float(flow_gain)
                if not (0.70 <= fg <= 1.30):
                    raise ValueError(f"flow_gain {fg} out of safe bounds [0.70, 1.30]")
                self.hub_flow_gain = round(fg, 4)
            if headspace_ml is not None:
                hs = float(headspace_ml)
                if not (5.0 <= hs <= 65.0):
                    raise ValueError(f"headspace_ml {hs} out of safe bounds [5.0, 65.0]")
                dose = self.you_dose_g if self.you_dose_g >= 7.0 else 18.0
                self.learned_loss_ml = round(max(15.0, min(120.0, 2.0 * dose + hs)), 1)
            self._save_cfg()
            return {"hub_flow_gain": self.hub_flow_gain, "learned_loss_ml": self.learned_loss_ml}

    def diagnostics_snapshot(self) -> dict:
        """Secret-scrubbed Discord/community diagnostics snapshot (zero passwords/tokens)."""
        snap = self.snapshot()
        tr = self.last_shot_trace()
        samps = tr.get("samples") or []
        return {
            "schema": "youmod_scalerunner_diag_v1",
            "version": "1.4.1d",
            "firmware": {"power": snap["you_pwr_ver"], "display": snap["you_disp_ver"]},
            "scale": {
                "connected": snap["connected"],
                "name": snap["scale_name"],
                "proto": snap["proto"],
                "battery_pct": snap["battery_pct"],
            },
            "bbw": {
                "enabled": snap["enabled"],
                "lead_s": snap["lead_s"],
                "auto_tune_lead": snap["auto_tune_lead"],
                "auto_tare": snap["auto_tare"],
                "tare_attempts": snap["tare_attempts"],
                "tare_ok": snap["tare_ok"],
                "tare_fail": snap["tare_fail"],
                "active_target_g": snap["active_target_g"],
                "weight_mode": snap["weight_mode"],
            },
            "calibration": {
                "learned_loss_ml": snap["learned_loss_ml"],
                "learned_loss_sd_ml": snap["learned_loss_sd_ml"],
                "basket_mm": snap["basket_mm"],
                "hub_flow_gain": snap["hub_flow_gain"],
                "you_dose_g": snap["you_dose_g"],
                "you_c_ml_per_bar": snap["you_c_ml_per_bar"],
                "opv_warn": snap["opv_warn"],
            },
            "last_shot": {
                "shot_id": tr.get("shot_id", 0),
                "target_g": tr.get("target_g", 0.0),
                "settled_g": tr.get("settled_g", 0.0),
                "overshoot_g": tr.get("overshoot_g", 0.0),
                "stop_path": tr.get("stop_path", ""),
                "stop_status": tr.get("stop_status", ""),
                "sample_count": len(samps),
                "has_vp": bool(samps and "v" in samps[-1] and "p" in samps[-1]),
            },
        }

    def _poll_you_state(self, want_hydraulics: bool = False) -> Tuple[bool, bool, int, int, Optional[float], Optional[float], Optional[float], Optional[float], Optional[float], Optional[float]]:
        """Read YOU state from local SIAM first (zero extra load on YOU), fallback to direct YOU HTTP.
        Returns (online, brewing, gs, ph, you_tg, you_dose_g, you_loss_ml, you_c, vol_ml, p_bar)."""
        try:
            with urllib.request.urlopen(f"{self.siam_url}/api/state", timeout=0.6) as r:
                d = json.loads(r.read().decode("utf-8"))
            y = d.get("you") or {}
            online = bool(y.get("online", False))
            gs = int(y.get("groupStatus") or 0)
            ph = int(y.get("statusPhase") or 0)
            brewing = bool(y.get("brewing", False)) or (ph in (1, 2, 3, 4, 5, 6)) or (gs in (1, 2, 3, 4, 6, 7))
            pro = y.get("pro") or {}
            tg = pro.get("targetG")
            you_tg = (float(tg) if float(tg) >= 5.0 else 0.0) if tg is not None else None
            dg = pro.get("doseG")
            you_dose = float(dg) if (dg is not None and float(dg) >= 5.0) else None
            lm = pro.get("lossMl")
            you_loss = float(lm) if (lm is not None and 15.0 <= float(lm) <= 120.0) else None
            cv = y.get("counterVol")
            vol_ml = (float(cv) / 10.0) if cv is not None else (float(y["volumeMl"]) if y.get("volumeMl") is not None else None)
            pp = y.get("pumpPress")
            p_bar = (float(pp) / 10.0) if pp is not None else (float(y["pressureBar"]) if y.get("pressureBar") is not None else None)
            c_val = y.get("cMlPerBar")
            you_c = float(c_val) if (c_val is not None and 0.1 <= float(c_val) <= 3.0) else None
            if online and (not want_hydraulics or vol_ml is not None):
                return online, brewing, gs, ph, you_tg, you_dose, you_loss, you_c, vol_ml, p_bar
        except Exception:
            pass

        ok, body = self.http.get("/api/runtime")
        if not ok:
            return False, False, 0, 0, None, None, None, None, None, None
        try:
            d = json.loads(body.decode("utf-8"))
            gs = int(d.get("groupStatus") or 0)
            ph = int(d.get("statusPhase") or 0)
            brewing = (ph in (1, 2, 3, 4, 5, 6)) or (gs in (1, 2, 3, 4, 6, 7))
            vol_ml = (float(d["counterVol"]) / 10.0) if d.get("counterVol") is not None else None
            p_bar = (float(d["pumpPress"]) / 10.0) if d.get("pumpPress") is not None else None
            return True, brewing, gs, ph, None, None, None, None, vol_ml, p_bar
        except Exception:
            return False, False, 0, 0, None, None, None, None, None, None

    def _poll_you_doses_meta(self) -> bool:
        """Sync target, dose, loss, compliance C, and firmware versions from /api/doses keyTea.
        Returns True if a 24000..25700 target packet was decoded."""
        ok, body = self.http.get("/api/doses")
        if not ok:
            return False
        try:
            d = json.loads(body.decode("utf-8"))
            kt = int(d.get("keyTea") or 0)
        except Exception:
            return False
        got_tgt = False
        now_rx = time.monotonic()
        with self.lock:
            ovr_act = self.override_g >= 5.0
            if 20000 <= kt <= 20120:
                dg = (kt - 20000) / 2.0
                self.you_dose_g = dg
                self._idle_tgt_sync.on_dose_g(now_rx, dg, ovr_act)
            elif 22000 <= kt <= 23199:
                d_idx = (kt - 22000) >> 6
                bm = (44 + d_idx) if 1 <= d_idx <= 13 else (27 + d_idx) if 14 <= d_idx <= 17 else 0
                self.basket_mm = bm
                self._idle_tgt_sync.on_basket_mm(now_rx, bm, ovr_act)
            elif 24000 <= kt <= 25500:
                tg = (kt - 24000) / 10.0
                self.you_target_g = tg if tg >= 5.0 else 0.0
                self._idle_tgt_sync.on_target_received(now_rx)
                got_tgt = True
            elif 25501 <= kt <= 25700:
                self.you_target_g = float(kt - 25350)
                self._idle_tgt_sync.on_target_received(now_rx)
                got_tgt = True
            elif 26000 <= kt <= 26120:
                self._doses_loss_seen = True
                ls = float(kt - 26000)
                if 15.0 <= ls <= 120.0:
                    self.you_loss_ml = ls
            elif 29000 <= kt <= 29050:
                c = (kt - 29000) / 10.0
                if 0.1 <= c <= 3.0:
                    self.you_c_ml_per_bar = c
            elif 32000 <= kt <= 32999:
                self.you_pwr_ver = kt - 32000
            elif 33000 <= kt <= 39999:
                self.you_disp_ver = kt - 33000
        return got_tgt

    def ingest_you_runtime(
        self,
        now: float,
        online: bool,
        brewing: bool,
        gs: int,
        ph: int,
        vol_ml: Optional[float] = None,
        p_bar: Optional[float] = None,
        you_tg: Optional[float] = None,
        you_dose: Optional[float] = None,
        you_loss: Optional[float] = None,
        you_c: Optional[float] = None,
    ) -> Optional[str]:
        """Pure state-machine step for YOU runtime telemetry (unit-testable).
        Returns 'started', 'ended', or None."""
        event: Optional[str] = None
        with self.lock:
            self.you_online = online
            if online:
                self._last_online_ts = now
                self.group_status = gs
                self.status_phase = ph
            if you_tg is not None:
                if you_tg >= 5.0 or not self.shot_active:
                    self.you_target_g = you_tg
            if you_dose is not None:
                self.you_dose_g = you_dose
            if you_loss is not None:
                self.you_loss_ml = you_loss
            if you_c is not None:
                self.you_c_ml_per_bar = you_c

            if online and not brewing and not self.shot_active and vol_ml is not None:
                self._idle_last_vol_ml = vol_ml

            if online and brewing and not self.shot_active:
                # v1.3.10: ignore brief (<2.5 s) post-shot statusPhase>=2 tail bounce (e.g., ESP32 ph=3 1s after stop)
                # so drip-settle & post-shot real weight sync are never aborted by a phantom second shot!
                if self._shot_end_ts > 0.0 and (now - self._shot_end_ts) < 2.5 and gs == 0 and ph >= 2:
                    return None
                # Flush any pending settling trace before wiping _trace_cur for a back-to-back shot
                if self._settle_pending and self._trace_cur:
                    eff_prev = self.override_g if self.override_g >= 5.0 else self.you_target_g
                    self._last_trace = {
                        "shot_id": self._shot_id,
                        "scale_name": self.scale_name,
                        "proto": self.proto,
                        "target_g": round(eff_prev, 1),
                        "settled_g": round(self.rel_g, 1),
                        "overshoot_g": self.last_overshoot_g,
                        "suggested_lead_s": self.suggested_lead_s,
                        "weight_mode": self.weight_mode,
                        "shot_used_model": self.shot_used_model,
                        "stop_verified": self.stop_verified,
                        "stop_attempts": self.stop_attempts,
                        "stop_path": self.stop_path,
                        "stop_status": self.stop_status,
                        "samples": list(self._trace_cur),
                    }
                self.shot_active = True
                self.shot_stopped = False
                self.stop_verified = False
                self.stop_attempts = 0
                self.stop_path = ""
                self.stop_status = ""
                self.opv_warn = False
                self.last_loss_ml = 0.0
                self.opv_slope_mlps = 0.0
                self.first_drop_ms = 0
                self._fd_seen = False
                self._p_stab_seen = False
                self._p_stab_ref = 0.0
                self._p_stab_t0 = 0.0
                self._sat_seen = False
                self._sat_t0 = 0.0
                self._sat_loss0 = 0.0
                self._sat_w0 = 0.0
                self._drift_over_t0 = None
                self._drift_warn = False
                self._settle_pending = False
                self._settle_bbw_stopped = False
                self._settle_seen = False
                self._settle_prev = 0.0
                self._settle_peak = 0.0
                self._stop_verifying = False
                self._stop_knock_sent = False
                self._stop_ws_sent = False
                self._stop_sweep_sent = False
                self._stop_http_ok = False
                self._idle_confirm_cnt = 0
                self._shot_id += 1
                self._shot_t0 = now
                scale_live = self._scale_is_live_locked(now, stale_s=4.0)
                scale_recent = scale_live or (self.last_connected_ts > 0.0 and (now - self.last_connected_ts) <= 60.0)
                self._shot_has_w0 = scale_live
                self._shot_had_scale = scale_recent
                self._shot_w0 = self.live_g if scale_live else 0.0
                self._shot_gs = gs
                self._shot_sp = ph
                self._hit_cnt = 0
                self._hist.clear()
                self._trace_cur = []
                self.rel_g = 0.0
                self.flow_gps = 0.0
                self.model_active = False
                self.shot_used_model = False
                self.weight_mode = "live" if scale_live else ("predicted_prior" if scale_recent else "offline")
                self.v_in_ml = 0.0
                self.p_bar = p_bar if p_bar is not None else 0.0
                self._rt_v_valid = False
                self._rt_has_p = p_bar is not None
                self._rt_ts = now
                self._anchor_valid = False
                self._anchor_w_g = 0.0
                self._anchor_v_ml = 0.0
                self._anchor_p_bar = 0.0
                self._model_w_base = 0.0
                self._model_flow = 0.0
                self._model_prev_v = 0.0
                self._model_prev_ts = 0.0
                self._model_last_w = 0.0
                self._live_prev_rel = 0.0
                self._spike_cnt = 0
                self._reconnect_rejected = False
                self._shot_end_v_ml = 0.0
                event = "started"
            elif self.shot_active:
                if online and brewing:
                    self._idle_confirm_cnt = 0
                elif online and not brewing:
                    self._idle_confirm_cnt += 1
                    need_idle = 2 if self._stop_verifying else 3
                    if self._idle_confirm_cnt >= need_idle:
                        self._finish_shot_locked(now)
                        event = "ended"
                elif not online:
                    # NEVER kill shot_active on a single HTTP poll blip! Only abort after 15 s offline.
                    if self._last_online_ts > 0.0 and (now - self._last_online_ts) >= 15.0:
                        self._finish_shot_locked(now, offline_abort=True)
                        event = "ended"

            # Update hydraulics (counterVol + pumpPress) & time-aligned saturated anchor while brewing
            if self.shot_active and online and brewing:
                if p_bar is not None:
                    self.p_bar = p_bar
                    self._rt_has_p = True
                if vol_ml is not None:
                    stale_prev = (
                        not self._rt_v_valid
                        and self._idle_last_vol_ml > 15.0
                        and abs(vol_ml - self._idle_last_vol_ml) < 1.0
                        and (now - self._shot_t0) <= 3.0
                    )
                    if not stale_prev:
                        if not self._rt_v_valid:
                            self._rt_v_valid = True
                            self.v_in_ml = vol_ml
                            self._model_prev_v = vol_ml
                            self._model_prev_ts = now
                        else:
                            # Catch a late counterVol reset to 0 in first 3 s, otherwise monotonic non-decreasing
                            if (now - self._shot_t0) <= 3.0 and vol_ml + 5.0 < self.v_in_ml:
                                self.v_in_ml = vol_ml
                                self._model_prev_v = vol_ml
                                self._model_prev_ts = now
                            elif vol_ml >= self.v_in_ml:
                                self.v_in_ml = vol_ml
                        self._rt_ts = now
                        if self._model_prev_ts > 0.0 and (now - self._model_prev_ts) >= 0.25:
                            dt_v = now - self._model_prev_ts
                            inst_q = max(0.0, min(15.0, (self.v_in_ml - self._model_prev_v) / dt_v))
                            self._model_flow = 0.5 * self._model_flow + 0.5 * inst_q if self._model_flow > 0.0 else inst_q
                            self._model_prev_v = self.v_in_ml
                            self._model_prev_ts = now
                        # Synchronous anchor update (zero timestamp skew between W_anchor and V_anchor; always enforce +12 g spike guard!)
                        if self._scale_is_live_locked(now, stale_s=(1.5 if self._anchor_valid else 4.0)) and self._shot_has_w0 and not self.model_active:
                            w_rel_now = max(0.0, self.live_g - self._shot_w0)
                            if (
                                w_rel_now >= 2.0
                                and w_rel_now <= self.v_in_ml
                                and w_rel_now <= self._live_prev_rel + 12.0
                                and self._spike_cnt == 0
                            ):
                                self._anchor_valid = True
                                self._anchor_w_g = w_rel_now
                                self._anchor_v_ml = self.v_in_ml
                                self._anchor_p_bar = self.p_bar if self._rt_has_p else 0.0
        return event

    def _finish_shot_locked(self, now: float, offline_abort: bool = False):
        self.shot_active = False
        self._shot_end_ts = now
        self.flow_gps = 0.0
        self._shot_end_v_ml = self.v_in_ml if self._rt_v_valid else 0.0
        if offline_abort:
            self._stop_verifying = False
            self._settle_pending = False
            self._settle_bbw_stopped = False
            self.stop_verified = False
            self.stop_status = "offline_abort"
        elif self._stop_verifying:
            self._stop_verifying = False
            self.stop_verified = True
            self.stop_status = "ok"
            self._stop_ts = now
            # Never auto-tune lead_s from a modeled/disconnected shot
            self._settle_pending = not self.shot_used_model
            self._settle_bbw_stopped = True
            self._settle_seen = False
            self._settle_prev = self._stop_w_rel
            self._settle_peak = self._stop_w_rel
        elif not self.shot_used_model and self._shot_has_w0 and self._scale_is_live_locked(now) and self.rel_g >= 5.0:
            # Manual/volumetric shot with live scale: settle 3.5 s for real weight sync + OPV/loss learning (no lead_s tune!)
            self._stop_ts = now
            self._settle_pending = True
            self._settle_bbw_stopped = False
            self._settle_seen = False
            self._settle_prev = self.rel_g
            self._settle_peak = self.rel_g
        if self._trace_cur and not self._settle_pending:
            eff_t = self.override_g if self.override_g >= 5.0 else self.you_target_g
            self._last_trace = {
                "shot_id": self._shot_id,
                "scale_name": self.scale_name,
                "proto": self.proto,
                "target_g": round(eff_t, 1),
                "settled_g": round(self.rel_g, 1),
                "overshoot_g": self.last_overshoot_g,
                "suggested_lead_s": self.suggested_lead_s,
                "weight_mode": self.weight_mode,
                "shot_used_model": self.shot_used_model,
                "stop_verified": self.stop_verified,
                "stop_attempts": self.stop_attempts,
                "stop_path": self.stop_path,
                "stop_status": self.stop_status,
                "samples": list(self._trace_cur),
            }

    def step_bbw_sample(
        self,
        now: float,
        live_g: Optional[float],
        scale_live: bool = True,
    ) -> Optional[Tuple[str, float, float, float]]:
        """Pure shot-tracking step with Virtual-Scale predictive continuity on BLE dropout/staleness.
        Returns (stop_path, w_rel, w_pred, target) when firing."""
        with self.lock:
            if not self.shot_active:
                return None

            dt_shot = now - self._shot_t0
            c_eff = self._effective_c_locked()
            loss_prior = self._effective_loss_prior_locked()

            # Compute virtual-scale mass-conservation prediction whenever hydraulics are valid
            has_model = False
            w_model = self._model_last_w
            model_kind = "offline"
            if self._rt_v_valid and (now - self._rt_ts) <= 3.0:
                if self._anchor_valid:
                    dv = max(0.0, self.v_in_ml - self._anchor_v_ml)
                    dp = (self.p_bar - self._anchor_p_bar) if self._rt_has_p else 0.0
                    raw_m = self._anchor_w_g + dv - c_eff * dp
                    w_model = max(self._anchor_w_g, self._model_last_w, raw_m)
                    has_model = True
                    model_kind = "predicted_anchor"
                elif self._shot_had_scale:
                    raw_m = self.v_in_ml - loss_prior - c_eff * (self.p_bar if self._rt_has_p else 0.0)
                    w_model = max(0.0, self._model_last_w, raw_m)
                    has_model = True
                    model_kind = "predicted_prior"

            # Decide whether to use live BLE scale or seamless Virtual-Scale model
            prev_mode = self.weight_mode
            use_live = False
            w_rel = self.rel_g
            if scale_live and live_g is not None and not self._reconnect_rejected:
                if not self._shot_has_w0:
                    # Late-connect guard: accept any tare in first 3 s before coffee can hit cup,
                    # OR an auto-tared ~0.0 g scale within 10 s while unanchored & < 25 ml (still rejects untared cup).
                    early_win = dt_shot <= 3.0 and (not self._rt_v_valid or self.v_in_ml < 15.0)
                    auto_tared_zero = (self.auto_tare and (not self._anchor_valid) and dt_shot <= 10.0
                                       and (not self._rt_v_valid or self.v_in_ml < 25.0) and abs(live_g) <= 1.5)
                    if early_win or auto_tared_zero:
                        self._shot_w0 = live_g
                        self._shot_has_w0 = True
                        self._shot_had_scale = True
                        if not self._anchor_valid:
                            self.model_active = False
                            self._model_last_w = 0.0
                            self._live_prev_rel = 0.0
                            self._hit_cnt = 0
                            self._spike_cnt = 0
                        use_live = True
                elif self.model_active:
                    # Reconnect sanity band (+/- 5.0 g) applies ONLY against an ANCHORED real-weight model!
                    # Never ban a real live BLE scale against an unanchored PredictedPrior (v_in - loss_prior) guess.
                    cand_rel = max(0.0, live_g - self._shot_w0)
                    if not has_model or not self._anchor_valid or abs(cand_rel - w_model) <= 5.0:
                        if not self._anchor_valid:
                            self._model_last_w = cand_rel
                            self._hit_cnt = 0
                        self.model_active = False
                        self._live_prev_rel = cand_rel
                        self._spike_cnt = 0
                        use_live = True
                    else:
                        self._reconnect_rejected = True
                else:
                    use_live = True

            if use_live and live_g is not None:
                if dt_shot <= 3.0:
                    if live_g < self._shot_w0 and (self._shot_w0 - live_g) <= 2.0:
                        self._shot_w0 = live_g
                    elif self.auto_tare and abs(live_g) <= 0.5 and self._live_prev_rel < 1.0 and (not self._rt_v_valid or self.v_in_ml < 25.0):
                        self._shot_w0 = live_g
                elif (self.auto_tare and dt_shot <= 5.0 and not self._anchor_valid and self._live_prev_rel < 1.0
                      and abs(live_g) <= 0.5 and abs(self._shot_w0) > 1.5 and (not self._rt_v_valid or self.v_in_ml < 25.0)):
                    self._shot_w0 = live_g
                if self._auto_tare_retries > 0:
                    dt_t = now - self._auto_tare_t0
                    if abs(live_g) < 0.5 or dt_shot > 1.8 or (self._rt_v_valid and self.v_in_ml >= 15.0):
                        self._auto_tare_retries = 0
                    elif dt_t >= 0.45:
                        self._auto_tare_retries -= 1
                        self._auto_tare_t0 = now
                        self.tare_evt.set()
                raw_rel = max(0.0, live_g - self._shot_w0)
                # Bump/nudge spike guard: always reject >+12 g 100 ms jump even before first drip!
                spike_up = raw_rel > self._live_prev_rel + 12.0
                spike_dn = self._live_prev_rel > 0.5 and raw_rel < self._live_prev_rel - 3.0
                if (spike_up or spike_dn) and self._spike_cnt < 15:
                    self._spike_cnt += 1
                    w_rel = self._live_prev_rel
                else:
                    self._spike_cnt = 0
                    self._live_prev_rel = raw_rel
                    w_rel = raw_rel
                self._model_last_w = max(self._model_last_w, w_rel)
                self.weight_mode = "live"
                self.model_active = False
                if (not self._fd_seen) and w_rel >= 0.3 and dt_shot >= 1.2:
                    self._fd_seen = True
                    self.first_drop_ms = int(round(dt_shot * 1000.0))
                # Compliance-adjusted post-saturation hydraulic drift / 3-way solenoid weep monitor (v1.4.1b)
                has_p = self.p_bar >= 0.5
                c_eff = max(0.5, min(1.5, float(self.you_c_ml_per_bar or 0.8)))
                if has_p:
                    if not self._p_stab_seen:
                        self._p_stab_seen = True
                        self._p_stab_ref = self.p_bar
                        self._p_stab_t0 = now
                    elif self.p_bar > self._p_stab_ref + 0.35 or self.p_bar < self._p_stab_ref - 0.50:
                        self._p_stab_ref = self.p_bar
                        self._p_stab_t0 = now
                if w_rel < 10.0 or not self._rt_v_valid or self.v_in_ml <= w_rel:
                    self._drift_over_t0 = None
                else:
                    comp_loss = (self.v_in_ml - w_rel) - (c_eff * self.p_bar if has_p else 0.0)
                    if not self._sat_seen:
                        if (not has_p) or (now - self._p_stab_t0) >= 1.5:
                            self._sat_seen = True
                            self._sat_t0 = now
                            self._sat_loss0 = comp_loss
                            self._sat_w0 = w_rel
                            self._drift_over_t0 = None
                    elif (now - self._sat_t0) >= 5.0:
                        dt_sat = now - self._sat_t0
                        slope = max(-1.0, min(5.0, (comp_loss - self._sat_loss0) / dt_sat))
                        self.opv_slope_mlps = slope
                        avg_cup_flow = max(0.0, (w_rel - self._sat_w0) / dt_sat)
                        warn_thr = 0.55 + 0.15 * avg_cup_flow
                        p_ok = (not has_p) or (self.p_bar >= 4.0)
                        if p_ok and slope > warn_thr:
                            if self._drift_over_t0 is None:
                                self._drift_over_t0 = now
                            elif (now - self._drift_over_t0) >= 2.0:
                                self._drift_warn = True
                                self.opv_warn = True
                        else:
                            self._drift_over_t0 = None
            elif has_model:
                # Smooth intra-poll extrapolation (capped +1.0 g, <= 0.5 s) between /api/runtime frames (only post-drip)
                dt_rt = min(0.5, max(0.0, now - self._rt_ts))
                w_est = (w_model + min(1.0, self._model_flow * dt_rt)) if w_model > 0.0 else 0.0
                w_rel = max(self._model_last_w, w_est)
                self._model_last_w = w_model
                self.weight_mode = model_kind
                self.model_active = True
                self.shot_used_model = True
            else:
                self.weight_mode = "offline"
                self.model_active = False
                return None

            if self.weight_mode != prev_mode:
                # Reset sliding flow window & debounce on mode transition (prevents synthetic 15 g/s spike on Live -> PredictedPrior!).
                self._hist.clear()
                self._hit_cnt = 0
            self._hist.append((now, w_rel))
            flow = 0.0
            if len(self._hist) >= 2:
                t_old, w_old = self._hist[0]
                dt = now - t_old
                if dt >= 0.30:
                    flow = max(0.0, min(15.0, (w_rel - w_old) / dt))
            if self.model_active and flow <= 0.01 and self._model_flow > 0.05:
                flow = self._model_flow

            self.rel_g = w_rel
            self.flow_gps = flow
            if len(self._trace_cur) < 1200:
                self._trace_cur.append({
                    "t": round(max(0.0, dt_shot), 2),
                    "w": round(w_rel, 2),
                    "f": round(flow, 2),
                    "v": round(self.v_in_ml, 2) if self._rt_v_valid else 0.0,
                    "p": round(self.p_bar, 2) if self._rt_has_p else 0.0,
                    "m": 1 if self.model_active else 0,
                })
            target = self.override_g if self.override_g >= 5.0 else self.you_target_g
            w_pred = w_rel + flow * self.lead_s

            if self.enabled and not self.shot_stopped and target >= 5.0 and w_rel >= 1.5 and w_pred >= target:
                self._hit_cnt += 1
                if self._hit_cnt >= 2:
                    self.shot_stopped = True
                    self.stops += 1
                    self._settle_pending = not self.shot_used_model
                    self._settle_bbw_stopped = True
                    self._settle_seen = False
                    self._settle_prev = w_rel
                    self._stop_ts = now
                    self._stop_w_rel = w_rel
                    self._settle_peak = w_rel
                    self._stop_flow = flow
                    self._stop_target = target
                    sp = stop_path_for_group(self._shot_gs, self._shot_sp)
                    if self.model_active:
                        tag = f"anchor {self._anchor_w_g:.1f}g" if self._anchor_valid else f"prior {loss_prior:.0f}ml"
                        self.last_stop = f"~{w_rel:.1f} g [MODEL] ({tag} / {target:.1f} g)"
                    else:
                        self.last_stop = f"{w_rel:.1f} g (pred {w_pred:.1f} / {target:.1f} g)"
                    return sp, w_rel, w_pred, target
            else:
                self._hit_cnt = 0
            return None

    def step_settle_sample(self, now: float, live_g: float) -> Optional[dict]:
        """Track 3.5 s post-stop drip settling to compute overshoot, damped lead_s, and learned_loss_ml."""
        with self.lock:
            if not self._settle_pending:
                return None
            # Never run drip-settle / auto-tune while machine is still actively brewing or after a modeled shot!
            if self.shot_active or self.shot_used_model:
                if self.shot_used_model:
                    self._settle_pending = False
                return None
            w_rel = max(0.0, live_g - self._shot_w0)
            if not self.shot_active and len(self._trace_cur) < 1200:
                self._trace_cur.append({
                    "t": round(max(0.0, now - self._shot_t0), 2),
                    "w": round(w_rel, 2),
                    "f": 0.0,
                    "v": round(self._shot_end_v_ml, 2),
                    "p": 0.0,
                    "m": 0,
                })
            # Cup lifted early OR bumped/object placed on scale — abort lead tuning without corrupting lead_s (parity with C++ bbw_model.h)
            step_bump = self._settle_seen and (w_rel > self._settle_prev + 8.0)
            stop_bump = self._settle_bbw_stopped and (w_rel > self._stop_w_rel + 15.0)
            self._settle_seen = True
            self._settle_prev = w_rel
            if w_rel > self._settle_peak:
                self._settle_peak = w_rel
            if w_rel < self._settle_peak - 3.0 or step_bump or stop_bump:
                self._settle_pending = False
                eff_c = self._stop_target if self._settle_bbw_stopped else (self.override_g if self.override_g >= 5.0 else self.you_target_g)
                if self._settle_bbw_stopped:
                    self.stop_status = "cup_bumped" if (step_bump or stop_bump) else "cup_lifted"
                self._last_trace = {
                    "shot_id": self._shot_id,
                    "scale_name": self.scale_name,
                    "proto": self.proto,
                    "target_g": round(eff_c, 1),
                    "settled_g": round(self.rel_g, 1),
                    "overshoot_g": self.last_overshoot_g,
                    "suggested_lead_s": self.suggested_lead_s,
                    "weight_mode": self.weight_mode,
                    "shot_used_model": self.shot_used_model,
                    "stop_verified": self.stop_verified,
                    "stop_attempts": self.stop_attempts,
                    "stop_path": self.stop_path,
                    "stop_status": self.stop_status,
                    "samples": list(self._trace_cur),
                }
                return None
            if (now - self._stop_ts) < 3.5:
                return None
            self._settle_pending = False
            bbw_stopped = self._settle_bbw_stopped
            settled_g = round(w_rel, 1)
            self.last_settled_g = settled_g
            cfg_dirty = False
            auto_applied = False
            overshoot_g = 0.0
            suggested = self.lead_s
            if bbw_stopped:
                overshoot_g = round(settled_g - self._stop_target, 2)
                delta_s = max(-0.30, min(0.30, 0.5 * overshoot_g / max(0.6, self._stop_flow)))
                suggested = round(max(0.10, min(2.50, self.lead_s + delta_s)), 2)
                self.last_overshoot_g = overshoot_g
                self.suggested_lead_s = suggested
                self.last_stop = f"{settled_g:.1f} g ({overshoot_g:+.1f} g vs {self._stop_target:.1f} g)"
                if self.auto_tune_lead and self._stop_flow >= 0.6 and abs(suggested - self.lead_s) >= 0.03:
                    self.lead_s = suggested
                    cfg_dirty = True
                    auto_applied = True
            # Auto-learn puck+headspace water retention from healthy settled shots (P=0 post-stop)
            # and flag anomalous high water loss (OPV weep / valve bypass) without poisoning learned_loss_ml.
            obs_loss = 0.0
            opv_warn = False
            if self._shot_end_v_ml >= 25.0 and settled_g >= 10.0 and self._shot_end_v_ml > settled_g:
                obs_loss = round(self._shot_end_v_ml - settled_g, 1)
                self.last_loss_ml = obs_loss
                is_sd = self._is_stepdown_locked()
                cur_loss = self.learned_loss_sd_ml if is_sd else self.learned_loss_ml
                dose_eff = self.you_dose_g if self.you_dose_g >= 7.0 else 18.0
                abs_hi = dose_eff * 2.5 + 45.0 + self._basket_hs_extra_ml(self.basket_mm)
                leak_thr = max(75.0, (cur_loss + 25.0) if cur_loss >= 15.0 else abs_hi)
                if self._shot_end_v_ml >= 40.0 and obs_loss >= leak_thr:
                    opv_warn = True
                    self.opv_warn = True
                elif settled_g >= 15.0 and 15.0 <= obs_loss <= 120.0:
                    opv_warn = self._drift_warn
                    self.opv_warn = self._drift_warn
                    new_l = round(obs_loss, 1) if cur_loss < 15.0 else round(0.7 * cur_loss + 0.3 * obs_loss, 1)
                    if is_sd:
                        self.learned_loss_sd_ml = new_l
                    else:
                        self.learned_loss_ml = new_l
                    cfg_dirty = True
            if cfg_dirty:
                self._save_cfg()
            eff_t = self._stop_target if bbw_stopped else (self.override_g if self.override_g >= 5.0 else self.you_target_g)
            self._last_trace = {
                "shot_id": self._shot_id,
                "scale_name": self.scale_name,
                "proto": self.proto,
                "target_g": round(eff_t, 1),
                "settled_g": settled_g,
                "overshoot_g": overshoot_g if bbw_stopped else None,
                "suggested_lead_s": suggested if bbw_stopped else self.suggested_lead_s,
                "opv_warn": opv_warn,
                "obs_loss_ml": obs_loss,
                "weight_mode": self.weight_mode,
                "shot_used_model": self.shot_used_model,
                "stop_verified": self.stop_verified,
                "stop_attempts": self.stop_attempts,
                "stop_path": self.stop_path,
                "stop_status": self.stop_status,
                "samples": list(self._trace_cur),
            }
            return {
                "bbw_stopped": bbw_stopped,
                "settled_g": settled_g,
                "overshoot_g": overshoot_g,
                "suggested_lead_s": suggested,
                "auto_applied": auto_applied,
                "learned_loss_ml": self.learned_loss_ml,
                "opv_warn": opv_warn,
                "obs_loss_ml": obs_loss,
            }

    @staticmethod
    def encode_post_shot_weight_seq(settled_g: float) -> Optional[Tuple[int, int, int, int, int, int]]:
        """Power 12.38+ non-zero cmd 13/14 encoding (hi+1 in 1..20, lo+1 in 1..100; never emits keyTea/0!)."""
        wt10 = int(round(settled_g * 10.0))
        if wt10 < 50 or wt10 > 1999:
            return None
        return (244, 13, (wt10 // 100) + 1, 244, 14, (wt10 % 100) + 1)

    def send_post_shot_weight(self, settled_g: float, step_delay_s: float = 0.55) -> Tuple[bool, str]:
        """Blocking helper (for unit tests); _run() drives the exact same sequence non-blockingly."""
        seq = self.encode_post_shot_weight_seq(settled_g)
        if seq is None:
            return False, f"out_of_range({settled_g:.1f})"
        for idx, val in enumerate(seq):
            if self.stop_evt.is_set():
                return False, "stopped"
            with self.lock:
                if self.shot_active:
                    return False, "new_shot"
            ok, txt = self.http.send_keytea(val, timeout=0.9)
            if not ok:
                return False, f"step{idx}({val}):{txt}"
            if idx < len(seq) - 1 and step_delay_s > 0.0:
                self.stop_evt.wait(step_delay_s)
        return True, f"seq={list(seq)}"

    def abort_settle_scale_lost(self):
        """Publish trace cleanly if BLE disconnects during the 3.5 s post-stop settle window."""
        with self.lock:
            if not self._settle_pending or self.shot_active:
                return
            self._settle_pending = False
            eff_l = self._stop_target if self._settle_bbw_stopped else (self.override_g if self.override_g >= 5.0 else self.you_target_g)
            if self._settle_bbw_stopped:
                self.stop_status = "scale_lost"
            if self._trace_cur:
                self._last_trace = {
                    "shot_id": self._shot_id,
                    "scale_name": self.scale_name,
                    "proto": self.proto,
                    "target_g": round(eff_l, 1),
                    "settled_g": round(self.rel_g, 1),
                    "overshoot_g": self.last_overshoot_g,
                    "suggested_lead_s": self.suggested_lead_s,
                    "weight_mode": self.weight_mode,
                    "shot_used_model": self.shot_used_model,
                    "stop_verified": self.stop_verified,
                    "stop_attempts": self.stop_attempts,
                    "stop_path": self.stop_path,
                    "stop_status": self.stop_status,
                    "samples": list(self._trace_cur),
                }

    def _run(self):
        last_state_poll = 0.0
        last_doses_poll = 0.0
        last_hb = 0.0
        last_hb_fail = 0.0
        last_disarm_try = 0.0
        online_since = 0.0
        last_sent_pg = -1
        was_scale_conn = False
        was_armed_246 = False
        tgt_sync = ShotTargetSync()
        prev_you_up = False
        last_log = 0.0
        pw_seq: Tuple[int, ...] = ()
        pw_idx = 6
        pw_next_ts = 0.0
        pw_g = 0.0

        while not self.stop_evt.is_set():
            now = time.monotonic()
            with self.lock:
                sa = self.shot_active
                mod_act = self.model_active
                verifying = self._stop_verifying
                at_fast = self.auto_tare and self._scale_is_live_locked(now)
            poll_dt = 0.25 if (sa or verifying) else (0.50 if at_fast else 0.75)
            if now - last_state_poll >= poll_dt:
                last_state_poll = now
                online, brewing, gs, ph, you_tg, you_dose, you_loss, you_c, vol_ml, p_bar = self._poll_you_state(
                    want_hydraulics=(sa or mod_act)
                )
                now = time.monotonic()
                if not prev_you_up and online:
                    last_sent_pg = -1  # YOU rebooted / came online: force page re-sync
                    was_armed_246 = False
                    online_since = now
                    with self.lock:
                        self._idle_tgt_sync.reset_on_reconnect(now, self.override_g >= 5.0)
                elif online and online_since == 0.0:
                    online_since = now
                prev_you_up = online
                ev = self.ingest_you_runtime(
                    now, online, brewing, gs, ph,
                    vol_ml=vol_ml, p_bar=p_bar,
                    you_tg=you_tg, you_dose=you_dose, you_loss=you_loss, you_c=you_c,
                )
                if ev == "started":
                    pw_idx = 6  # abort any in-flight post-shot weight sync immediately on new shot!
                    # Auto-tare at brew start if enabled and scale is live (parity with ESP32 ScaleRunner v1.3.13)
                    with self.lock:
                        do_auto_tare = self.auto_tare and self._scale_is_live_locked(now)
                        self._auto_tare_retries = 2 if do_auto_tare else 0
                        self._auto_tare_t0 = now
                    if do_auto_tare:
                        self.request_tare()
                        self.stop_evt.wait(0.06)
                    # Per-profile target sync at shot start (Power 12.37+ exposes running shot's 24000+eff on /api/doses)
                    with self.lock:
                        need_start_sync = self.override_g < 5.0
                        pre_shot_tg = self.you_target_g
                    t0_got_tg = False
                    if need_start_sync:
                        t0_got_tg = self._poll_you_doses_meta()
                    now_sync = time.monotonic()
                    with self.lock:
                        if self._auto_tare_retries > 0:
                            self._auto_tare_t0 = now_sync
                        t0_tg = self.you_target_g
                        tgt_sync.start_shot(self._shot_t0, not need_start_sync, pre_shot_tg)
                        tgt_sync.note_start_poll(t0_got_tg, t0_tg)
                        eff_t = self.override_g if self.override_g >= 5.0 else self.you_target_g
                        arm_start = (eff_t >= 5.0 and self.enabled and self._shot_has_w0 and
                                     self.you_pwr_ver >= 154 and not was_armed_246)
                        print(
                            f"[{time.strftime('%H:%M:%S')}] Shot started (gs={gs} ph={ph}, w0={self._shot_w0:.1f}g, live={self._shot_has_w0}, target={eff_t:.1f}g, pwr={self.you_pwr_ver}, disp={self.you_disp_ver})",
                            flush=True,
                        )
                    if arm_start:
                        ok246, _ = self.http.send_keytea(246)
                        if ok246:
                            was_armed_246 = True
                elif ev == "ended":
                    midshot_ok = tgt_sync.is_synced
                    tgt_sync.reset()
                    with self.lock:
                        self._idle_tgt_sync.on_shot_end(now, midshot_ok, self.override_g >= 5.0)
                        self._auto_tare_retries = 0
                        print(
                            f"[{time.strftime('%H:%M:%S')}] Shot ended (rel={self.rel_g:.1f}g, mode={self.weight_mode}, stopped={self.shot_stopped}, verified={self.stop_verified}, trace={len(self._trace_cur)} pts)",
                            flush=True,
                        )

            now = time.monotonic()
            with self.lock:
                sc_conn = self.connected
                sc_has_w = self.has_weight
                sc_w = self.live_g
                sc_live = self._scale_is_live_locked(now, stale_s=(4.0 if (self.shot_active and not self._anchor_valid) else 1.5))
                you_up = self.you_online
                sa = self.shot_active
                settle_pend = self._settle_pending
                pwr_ver = self.you_pwr_ver
                disp_ver = self.you_disp_ver
                bbw_en = self.enabled
                eff_tgt = self.override_g if self.override_g >= 5.0 else self.you_target_g
                in_startup_win = (online_since == 0.0 or (now - online_since) < IdleTargetSync.STARTUP_WIN_S)
                need_meta = in_startup_win and (pwr_ver == 0 or disp_ver == 0 or not self._doses_loss_seen or
                                                (self.override_g < 5.0 and self.you_target_g < 5.0))
                doses_dt = self._idle_tgt_sync.poll_interval_s(now, need_meta)
                shot_age = (now - self._shot_t0) if sa else 0.0

            # Idle metadata sync (/api/doses) & gentle 8 s keyTea heartbeat (skip while settling or syncing post-shot weight!)
            if not sa and not settle_pend and you_up:
                if pw_idx < len(pw_seq):
                    # Non-blocking 550 ms-paced Power 12.38+ post-shot real weight transfer (cmd 13/14, non-zero encoding).
                    # Defers idle keyTea heartbeat until complete + 8 s so Modbus reg 2003 can never collide with step 5!
                    if now >= pw_next_ts:
                        val_pw = pw_seq[pw_idx]
                        ok_pw, txt_pw = self.http.send_keytea(val_pw, timeout=0.9)
                        now = time.monotonic()
                        if not ok_pw:
                            print(
                                f"[{time.strftime('%H:%M:%S')}] Post-shot real weight sync -> YOU cmd 13/14: {pw_g:.1f}g (ERR step{pw_idx}={val_pw} {txt_pw!r})",
                                flush=True,
                            )
                            pw_idx = len(pw_seq)
                            last_hb = now
                            last_hb_fail = now
                            last_disarm_try = now
                        else:
                            pw_idx += 1
                            pw_next_ts = now + 0.55
                            if pw_idx >= len(pw_seq):
                                last_hb = now
                                last_hb_fail = now
                                last_disarm_try = now
                                print(
                                    f"[{time.strftime('%H:%M:%S')}] Post-shot real weight sync -> YOU cmd 13/14: {pw_g:.1f}g (OK seq={list(pw_seq)})",
                                    flush=True,
                                )
                else:
                    if now - last_doses_poll >= doses_dt:
                        last_doses_poll = now
                        self._poll_you_doses_meta()
                        now = time.monotonic()
                        with self.lock:
                            pwr_ver = self.you_pwr_ver
                            disp_ver = self.you_disp_ver
                            eff_tgt = self.override_g if self.override_g >= 5.0 else self.you_target_g
                    arm_bbw_ext = bbw_en and sc_live and eff_tgt >= 5.0
                    need_disarm = ((not sc_live or not bbw_en) and was_scale_conn) or (was_armed_246 and not arm_bbw_ext)
                    need_arm_now = sc_live and bbw_en and arm_bbw_ext and pwr_ver >= 154 and not was_armed_246
                    hb_due = sc_live and bbw_en and ((not was_scale_conn and (now - last_hb_fail) >= 2.0) or
                                                     (need_arm_now and (now - last_hb_fail) >= 2.0) or
                                                     (now - last_hb) >= 8.0)
                    if not need_disarm and hb_due and self._idle_tgt_sync.should_read_before_hb(now, last_doses_poll):
                        last_doses_poll = now
                        self._poll_you_doses_meta()
                        now = time.monotonic()
                        with self.lock:
                            pwr_ver = self.you_pwr_ver
                            disp_ver = self.you_disp_ver
                            eff_tgt = self.override_g if self.override_g >= 5.0 else self.you_target_g
                        arm_bbw_ext = bbw_en and sc_live and eff_tgt >= 5.0
                        need_disarm = ((not sc_live or not bbw_en) and was_scale_conn) or (was_armed_246 and not arm_bbw_ext)
                        need_arm_now = sc_live and bbw_en and arm_bbw_ext and pwr_ver >= 154 and not was_armed_246
                        hb_due = sc_live and bbw_en and ((not was_scale_conn and (now - last_hb_fail) >= 2.0) or
                                                         (need_arm_now and (now - last_hb_fail) >= 2.0) or
                                                         (now - last_hb) >= 8.0)
                    if need_disarm:
                        if (now - last_disarm_try) >= 2.0:
                            last_disarm_try = now
                            ok0, b0 = self.http.send_keytea(0)
                            if ok0:
                                was_scale_conn = False
                                was_armed_246 = False
                                last_sent_pg = -1
                            else:
                                print(f"[{time.strftime('%H:%M:%S')}] Disarm keyTea/0 ERR ({b0!r}) — retry in 2s", flush=True)
                    elif hb_due:
                        last_hb = now
                        # v1.3.8: send 0.0 g (page 201 once + fine 1) on idle heartbeat so the YOU lights its green
                        # Scale icon without leaking gross untared cup weight into V2_WT on Manual/Paddle shots.
                        pv, fv = 201, 1
                        if pv != last_sent_pg:
                            okp, _ = self.http.send_keytea(pv)
                            if okp:
                                last_sent_pg = pv
                                self.stop_evt.wait(0.65)
                        ok, bf = self.http.send_keytea(fv)
                        if ok:
                            was_scale_conn = True
                        else:
                            last_hb_fail = time.monotonic()
                        ok246 = False
                        # Power 12.34+ (rev >= 154): ONLY arm keyTea 246 when BBW is enabled, scale is live, AND target >= 5.0 g!
                        if ok and arm_bbw_ext and pwr_ver >= 154:
                            self.stop_evt.wait(0.35)
                            ok246, b246 = self.http.send_keytea(246)
                            if ok246:
                                was_armed_246 = True
                            else:
                                last_hb_fail = time.monotonic()
                                print(f"[{time.strftime('%H:%M:%S')}] Idle keyTea/246 ERR ({b246!r})", flush=True)
                        if now - last_log >= 30.0 or not ok:
                            last_log = now
                            print(
                                f"[{time.strftime('%H:%M:%S')}] Idle heartbeat: {sc_w:.1f} g -> YOU keyTea [{pv},{fv}{',246' if ok246 else ''}] {'OK' if ok else f'ERR({bf!r})'}",
                                flush=True,
                            )

            # Active shot: 10 Hz instant-stop tracking (live BLE or Virtual-Scale predictive continuity)
            if sa:
                now = time.monotonic()
                with self.lock:
                    ovr_act = self.override_g >= 5.0
                    tgt_busy = self._stop_verifying or self.shot_stopped
                # Bounded mid-shot per-profile target sync (Issue #62 fix): retries /api/doses every 1.2 s up to 12 s
                if tgt_sync.poll_due(now, ovr_act, tgt_busy):
                    got_r = self._poll_you_doses_meta()
                    now = time.monotonic()
                    with self.lock:
                        cur_you_tg = self.you_target_g
                        eff_r = self.override_g if self.override_g >= 5.0 else cur_you_tg
                        confirmed_r = tgt_sync.on_poll_result(now, got_r, cur_you_tg)
                        arm_r = (got_r and eff_r >= 5.0 and bbw_en and sc_live and pwr_ver >= 154 and not was_armed_246)
                        disarm_r = (got_r and confirmed_r and eff_r < 5.0 and was_armed_246)
                    if arm_r:
                        ok246, _ = self.http.send_keytea(246)
                        if ok246:
                            was_armed_246 = True
                    elif disarm_r:
                        ok0, _ = self.http.send_keytea(0)
                        if ok0:
                            was_armed_246 = False
                            was_scale_conn = False
                            last_sent_pg = -1
                    now = time.monotonic()
                # Mid-shot disable fail-safe: immediately clear keyTea/0 so Power 12.34+ drops sr_ext & restores Pro Volumetric!
                if not bbw_en and (was_scale_conn or was_armed_246) and (now - last_disarm_try) >= 2.0:
                    last_disarm_try = now
                    ok0, _ = self.http.send_keytea(0)
                    if ok0:
                        was_scale_conn = False
                        was_armed_246 = False
                        last_sent_pg = -1
                fire = self.step_bbw_sample(now, sc_w if sc_live else None, scale_live=sc_live)
                with self.lock:
                    cur_mode = self.weight_mode
                    cur_sp_code = self._shot_sp
                    cur_gs = self._shot_gs
                if cur_mode == "offline" and (was_scale_conn or was_armed_246) and (not sc_conn or shot_age >= 1.5) and (now - last_disarm_try) >= 2.0:
                    last_disarm_try = now
                    ok0, _ = self.http.send_keytea(0)  # fail-safe: hand volumetric dosing back to Power 12.35+
                    if ok0:
                        was_scale_conn = False
                        was_armed_246 = False
                        last_sent_pg = -1
                can_kt245 = (pwr_ver >= 153) or (pwr_ver == 0 and disp_ver > 0)
                ws_gid = cur_gs if 1 <= cur_gs <= 4 else (4 if cur_sp_code == 5 else 1)
                if fire is not None:
                    sp, w_rel, w_pred, target = fire
                    # Primary instant stop (v1.3.10, hardware-proven on Sanremo YOU 2026-12-08):
                    # Fire WS :81 {"key":220,"id":gid,"value":0} FIRST on Attempt #1 (~150-300 ms to solenoid close).
                    # Sanremo's ESP32 returns {"result":true} on /api/action/p1/stop & /api/doses/keyTea/245 WITHOUT
                    # stopping Display-started shots (gs=0); only fall back to HTTP on Attempt #1 if WS :81 failed!
                    act_sp = sp
                    ok_ws, b_ws = self.http.send_ws_stop(ws_gid, timeout=0.70)
                    ok_act, b_act = (False, "skip")
                    ok_u, b_u = (False, "skip")
                    if not ok_ws:
                        ok_act_raw, b_act_raw = self.http.get(act_sp, timeout=0.65)
                        b_act = b_act_raw.decode("utf-8", errors="replace").strip()[:80]
                        ok_act = ok_act_raw and ('"result":false' not in b_act.replace(" ", "").lower())
                        if not ok_act and pwr_ver >= 156 and act_sp != "/api/action/p1/stop":
                            ok2, b2_raw = self.http.get("/api/action/p1/stop", timeout=0.65)
                            b2 = b2_raw.decode("utf-8", errors="replace").strip()[:80]
                            if ok2 and ('"result":false' not in b2.replace(" ", "").lower()):
                                ok_act = True
                                b_act = b2
                        ok_u, b_u = self.http.send_keytea(245, timeout=0.65) if can_kt245 else (False, "skip")
                    used_path = (
                        "ws:81/key220" if ok_ws
                        else ("act+kt245" if (ok_act and ok_u)
                        else (act_sp if ok_act
                        else ("keyTea/245" if ok_u else "ws:81/key220")))
                    )
                    t_after = time.monotonic()
                    with self.lock:
                        self._stop_verifying = True
                        self._settle_pending = False
                        self._stop_knock_sent = False
                        self._stop_ws_sent = ok_ws
                        self._stop_sweep_sent = False
                        self._stop_last_try = t_after
                        self._stop_http_ok = bool(ok_u or ok_act or ok_ws)
                        self.stop_attempts = 1
                        self.stop_path = used_path
                        self.stop_status = "verifying"
                        mode_lbl = self.weight_mode
                    print(
                        f"[{time.strftime('%H:%M:%S')}] AUTO-STOP FIRED [{mode_lbl}] -> {used_path} (ws={ok_ws} {b_ws!r}, act={ok_act} {b_act!r}, kt245={ok_u} {b_u!r}): {w_rel:.1f}g (pred {w_pred:.1f}/{target:.1f}g)",
                        flush=True,
                    )
                now = time.monotonic()
                with self.lock:
                    verifying = self._stop_verifying
                    since_stop = now - self._stop_ts
                    since_try = now - self._stop_last_try
                    knock_sent = self._stop_knock_sent
                    ws_sent = self._stop_ws_sent
                    sweep_sent = self._stop_sweep_sent
                    attempts = self.stop_attempts
                    http_ok = self._stop_http_ok
                if verifying:
                    if since_stop >= 5.5:
                        with self.lock:
                            self._stop_verifying = False
                            self._settle_pending = False
                            self.stop_verified = False
                            self.stop_status = "unverified" if http_ok else "http_fail"
                            self.last_stop = f"STOP FAILED ({self.stop_status}, {attempts} tries)"
                        print(f"[{time.strftime('%H:%M:%S')}] {self.last_stop} — auto-tune inhibited", flush=True)
                    elif since_try >= 0.55 and attempts < 5:
                        if attempts == 1:
                            # Retry #2: re-fire WS :81 key:220 + exact HTTP action + keyTea/245
                            ok_w, bw = self.http.send_ws_stop(ws_gid, timeout=0.70)
                            act_sp = stop_path_for_group(cur_gs, cur_sp_code)
                            ok_a, ba = self.http.get(act_sp, timeout=0.65)
                            ok_a_valid = ok_a and ('"result":false' not in ba.decode("utf-8", errors="replace").replace(" ", "").lower())
                            ok_k2, bk2 = self.http.send_keytea(245, timeout=0.65) if can_kt245 else (False, "skip")
                            ok_r = ok_w or ok_a_valid or ok_k2
                            b_r = f"ws={ok_w}:{bw},act={ok_a_valid},kt245={ok_k2}:{bk2}"
                            r_path = "ws+act+kt245"
                            with self.lock:
                                self._stop_ws_sent = self._stop_ws_sent or ok_w
                        elif cur_gs == 0 and not sweep_sent:
                            # Retry #3 when groupStatus omitted: sweep action stops + alternate WS id
                            tried_sp = stop_path_for_group(cur_gs, cur_sp_code)
                            ok_r, r_path = False, "act_sweep"
                            logs = []
                            for cand in ("/api/action/p2/stop", "/api/action/p3/stop", "/api/action/man/stop", "/api/action/p1/stop"):
                                if cand == tried_sp:
                                    continue
                                ok_c, b_c_raw = self.http.get(cand, timeout=0.55)
                                b_c = b_c_raw.decode("utf-8", errors="replace").strip()[:60]
                                ok_cv = ok_c and ('"result":false' not in b_c.replace(" ", "").lower())
                                logs.append(f"{cand.split('/')[-2]}={ok_cv}:{b_c}")
                                if ok_cv:
                                    ok_r, r_path = True, cand
                                    break
                            alt_gid = 4 if ws_gid == 1 else 1
                            ok_w2, bw2 = self.http.send_ws_stop(alt_gid, timeout=0.65)
                            logs.append(f"ws_id{alt_gid}={ok_w2}:{bw2}")
                            ok_r = ok_r or ok_w2
                            b_r = ",".join(logs)
                            with self.lock:
                                self._stop_sweep_sent = True
                        elif not knock_sent:
                            # Universal Power 12.13+ fallback: keyTea 244 -> 3 -> 1 (0x4203)
                            ok_r, b_r = self.http.send_keytea(244, timeout=0.80)
                            if ok_r:
                                self.stop_evt.wait(0.55)
                                ok_r, b_r = self.http.send_keytea(3, timeout=0.80)
                            if ok_r:
                                self.stop_evt.wait(0.55)
                                ok_r, b_r = self.http.send_keytea(1, timeout=0.80)
                            r_path = "/api/doses/keyTea/244>3>1"
                            with self.lock:
                                self._stop_knock_sent = True
                        else:
                            ok_w, bw = self.http.send_ws_stop(ws_gid, timeout=0.65)
                            ok_k2, bk2 = self.http.send_keytea(245, timeout=0.65) if can_kt245 else (False, "skip")
                            ok_r = ok_w or ok_k2
                            b_r = f"ws={ok_w}:{bw},kt245={ok_k2}:{bk2}"
                            r_path = "ws+kt245"
                        print(f"[{time.strftime('%H:%M:%S')}] Stop retry #{attempts + 1} -> {r_path} (ok={ok_r}, resp={b_r!r})", flush=True)
                        with self.lock:
                            self._stop_last_try = time.monotonic()
                            self.stop_attempts += 1
                            self._stop_http_ok = self._stop_http_ok or ok_r
                            self.stop_path = r_path

            # Post-stop 3.5 s drip settling & damped lead_s + loss_ml auto-learning + Power 12.38 real weight sync!
            now_set = time.monotonic()
            with self.lock:
                sc_w_fresh = self.live_g
                sc_live_fresh = self._scale_is_live_locked(now_set)
                pwr_ver_set = self.you_pwr_ver
                sa_set = self.shot_active
            if sc_live_fresh:
                settled = self.step_settle_sample(now_set, sc_w_fresh)
                if settled is not None:
                    opv_tag = f" [OPV WARN loss={settled['obs_loss_ml']:.0f}ml!]" if settled["opv_warn"] else ""
                    if settled["bbw_stopped"]:
                        tag = "AUTO-APPLIED" if settled["auto_applied"] else "SUGGESTED"
                        print(
                            f"[{time.strftime('%H:%M:%S')}] Drip settled: {settled['settled_g']:.1f}g ({settled['overshoot_g']:+.2f}g) -> {tag} lead={settled['suggested_lead_s']:.2f}s (loss={settled['learned_loss_ml']:.1f}ml){opv_tag}",
                            flush=True,
                        )
                    else:
                        print(
                            f"[{time.strftime('%H:%M:%S')}] Manual shot settled: {settled['settled_g']:.1f}g (loss={settled['learned_loss_ml']:.1f}ml){opv_tag}",
                            flush=True,
                        )
                    if pwr_ver_set >= 158 and not sa_set and 5.0 <= settled["settled_g"] <= 199.9:
                        seq_p = self.encode_post_shot_weight_seq(settled["settled_g"])
                        if seq_p is not None:
                            pw_seq = seq_p
                            pw_idx = 0
                            pw_next_ts = time.monotonic()
                            pw_g = settled["settled_g"]
            else:
                self.abort_settle_scale_lost()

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

        def _send_cors(self) -> bool:
            org = (self.headers.get("Origin") or "").strip()
            ok = (
                org == "https://heytchap.github.io"
                or org == "http://localhost"
                or org.startswith("http://localhost:")
                or org == "http://127.0.0.1"
                or org.startswith("http://127.0.0.1:")
            )
            if ok:
                self.send_header("Access-Control-Allow-Origin", org)
                self.send_header("Vary", "Origin")
                self.send_header("Access-Control-Allow-Private-Network", "true")
            return ok

        def _send_json(self, code: int, obj: dict):
            raw = json.dumps(obj).encode("utf-8")
            self.send_response(code)
            self.send_header("Content-Type", "application/json")
            self._send_cors()
            self.send_header("Content-Length", str(len(raw)))
            self.end_headers()
            self.wfile.write(raw)

        def do_OPTIONS(self):
            org = (self.headers.get("Origin") or "").strip()
            ok = (
                org == "https://heytchap.github.io"
                or org == "http://localhost"
                or org.startswith("http://localhost:")
                or org == "http://127.0.0.1"
                or org.startswith("http://127.0.0.1:")
            )
            self.send_response(204 if ok else 403)
            if ok:
                self.send_header("Access-Control-Allow-Origin", org)
                self.send_header("Vary", "Origin")
                self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
                self.send_header("Access-Control-Allow-Headers", "Content-Type")
                self.send_header("Access-Control-Allow-Private-Network", "true")
            self.end_headers()

        def do_GET(self):
            p = self.path.split("?", 1)[0]
            if p == "/status":
                self._send_json(200, runner.snapshot())
            elif p == "/last_shot_trace":
                self._send_json(200, runner.last_shot_trace())
            elif p == "/api/diagnostics":
                self._send_json(200, runner.diagnostics_snapshot())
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
                        auto_tune_lead=req.get("auto_tune_lead"),
                        auto_tare=req.get("auto_tare"),
                        first_drop_adv=req.get("first_drop_adv"),
                        stage_weights=req.get("stage_weights"),
                        viz_en=req.get("viz_en"),
                        viz_user=req.get("viz_user"),
                        viz_pass=req.get("viz_pass"),
                        viz_profile=req.get("viz_profile"),
                        mqtt_en=req.get("mqtt_en"),
                        mqtt_host=req.get("mqtt_host"),
                        mqtt_port=req.get("mqtt_port"),
                        mqtt_prefix=req.get("mqtt_prefix"),
                    )
                    self._send_json(200, {"ok": True, "status": st})
                except Exception as exc:
                    self._send_json(400, {"ok": False, "error": str(exc)})
            elif p in ("/apply_tuned_lead", "/tune"):
                st = runner.apply_tuned_lead()
                self._send_json(200, {"ok": True, "status": st})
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
            elif p == "/api/calibration":
                try:
                    req = json.loads(body.decode("utf-8") or "{}")
                    res = runner.apply_hub_calibration(
                        flow_gain=req.get("flow_gain"),
                        headspace_ml=req.get("headspace_ml"),
                    )
                    self._send_json(200, {"ok": True, **res})
                except PermissionError as exc:
                    self._send_json(409, {"ok": False, "error": str(exc)})
                except Exception as exc:
                    self._send_json(400, {"ok": False, "error": str(exc)})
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

    # Varia AKU (Pro/Micro/Mini/Plus): d[1]==0x01, sign bit 0x10 in d[3], 20-bit BE / 100
    ak_pos = bytes([0xFA, 0x01, 0x00, 0x00, 0x0E, 0x42])  # +36.50 g
    ak_neg = bytes([0xFA, 0x01, 0x00, 0x10, 0x00, 0x7D])  # -1.25 g
    assert abs((parse_varia_aku_packet(ak_pos) or 0.0) - 36.50) < 1e-6
    assert abs((parse_varia_aku_packet(ak_neg) or 0.0) - (-1.25)) < 1e-6
    assert parse_varia_aku_packet(bytes([0xFA, 0x02, 0x00, 0x00, 0x0E, 0x42])) is None

    # Protocol UUID auto-detection check + Acaia Open Protocol v1.0 vectors
    assert detect_scale_protocol({FELICITA_CHAR}).proto == "Felicita"
    assert detect_scale_protocol({BOOKOO_NOTIFY, BOOKOO_WRITE}).proto == "Bookoo"
    assert detect_scale_protocol({DECENT_NOTIFY, DECENT_WRITE}).proto == "Decent"
    sp_l21 = detect_scale_protocol({ACAIA_PYXIS_WRITE, ACAIA_PYXIS_NOTIFY}, "LUNAR-1A2B")
    assert sp_l21.proto == "Lunar 2021" and sp_l21.heartbeat_s == 0.0 and sp_l21.heartbeat_pkt is None
    sp_pro = detect_scale_protocol({ACAIA_OLD_CHAR}, "PROCHBT001")
    assert sp_pro.proto == "Lunar Classic" and sp_pro.heartbeat_s == 2.0 and sp_pro.heartbeat_pkt == acaia_heartbeat()
    sp_umb = detect_scale_protocol({ACAIA_FE40_WRITE, ACAIA_FE40_NOTIFY}, "UMBRA-1A2B")
    assert sp_umb.proto == "Umbra" and sp_umb.heartbeat_s == 0.0 and not acaia_model_has_timer("umbra")
    sp_onx = detect_scale_protocol({ACAIA_FE40_WRITE, ACAIA_FE40_NOTIFY}, "ACAIAM-O1A2B")
    assert sp_onx.proto == "Onyx" and acaia_model_timer_len("onyx") == 4
    assert detect_scale_protocol({EUREKA_NOTIFY_1, EUREKA_WRITE_1}, "AKU MINI").proto == "Varia AKU"
    assert detect_scale_protocol({EUREKA_NOTIFY_1, EUREKA_WRITE_1}, "Varia AKU Pro").proto == "Varia AKU"
    assert detect_scale_protocol({EUREKA_NOTIFY_1, EUREKA_WRITE_1}, "CFS-9002").proto == "Eureka"
    assert guess_proto_from_name("UMBRA-1A2B") == "Acaia"
    assert guess_proto_from_name("COSMO-1A2B") == "Acaia"
    assert guess_proto_from_name("INFOS1A2B") == "Acaia"
    assert guess_proto_from_name("FELICITA") == "Felicita"
    assert guess_proto_from_name("BOOKOO_SC 1234") == "Bookoo"
    assert guess_proto_from_name("AKU MINI") == "Varia AKU"
    assert guess_proto_from_name("Varia AKU") == "Varia AKU"

    # Official Acaia Open Protocol v1.0 parser checks (Onyx, Key 1B, Battery, Oz->g, Cinco/Pyxis status unit, 0x0D)
    st_onx = AcaiaStreamState("onyx")
    b_onx = bytearray()
    assert abs((st_onx.parse(b_onx) or 0.0)) < 1e-9
    b_onx.extend(bytes.fromhex("EF DD 0C 0D 05 1A 00 00 00 01 0C 07 00 00 00 00 2F 11"))
    assert abs((st_onx.parse(b_onx) or 0.0) - 2.6) < 1e-4 and st_onx.has_valid_frame
    b_onx.extend(bytes.fromhex("EF DD 08 17 64 01 04 01 01 00 00 01 00 05 01 01 01 01 01 01 01 01 01 00 03 01 24 71"))
    assert st_onx.parse(b_onx) is None and st_onx.battery_pct == 100
    st_lun = AcaiaStreamState("lunar")
    b_lun = bytearray(acaia_encode(0x0C, bytes.fromhex("0E 08 0A 07 00 08 05 05 1A 00 00 00 01 00")))
    assert abs((st_lun.parse(b_lun) or 0.0) - 2.6) < 1e-4
    b_oz = bytearray(acaia_encode(0x0C, bytes.fromhex("08 05 D2 04 00 00 03 00")))
    assert abs((st_lun.parse(b_oz) or 0.0) - 1.234 * GRAMS_PER_OUNCE) < 0.02
    st_pyx = AcaiaStreamState("pyxis")
    b_px = bytearray(acaia_encode(0x0C, bytes.fromhex("08 05 D2 04 00 00 01 00")))
    assert abs((st_pyx.parse(b_px) or 0.0) - 12.34) < 1e-4
    b_px.extend(acaia_encode(0x08, bytes.fromhex("03 5A 85")))
    st_pyx.parse(b_px)
    assert st_pyx.battery_pct == 90 and st_pyx.status_is_oz
    b_px.extend(acaia_encode(0x0C, bytes.fromhex("08 05 D2 04 00 00 01 00")))
    assert abs((st_pyx.parse(b_px) or 0.0) - 0.1234 * GRAMS_PER_OUNCE) < 0.02
    assert acaia_status_req() == bytes.fromhex("EF DD 06 00 00 00")
    assert acaia_timer_cmd(0x05, 0x02) == bytes.fromhex("EF DD 0D 05 02 05 02")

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
    assert len(r._trace_cur) >= 100, f"expected 10Hz trace samples, got {len(r._trace_cur)}"

    # Post-stop 3.5 s drip settling & damped lead auto-tuning test (overshoots by +1.0 g at 2.0 g/s -> +0.25 s)
    r.shot_active = False
    r.auto_tune_lead = True
    settled = None
    t_stop = r._stop_ts
    for k in range(1, 40):
        tk = t_stop + k * 0.1
        settled = r.step_settle_sample(tk, 100.0 + 37.0)
        if settled is not None:
            break
    assert settled is not None, "Post-stop settle did not fire"
    assert abs(settled["settled_g"] - 37.0) < 1e-6 and abs(settled["overshoot_g"] - 1.0) < 1e-6
    assert 0.85 <= settled["suggested_lead_s"] <= 1.00 and settled["auto_applied"] is True
    assert abs(r.lead_s - settled["suggested_lead_s"]) < 1e-6
    assert len(r.last_shot_trace()["samples"]) > len(r._trace_cur) - 5

    # Cup-lift guard: lifting cup during settle must abort without changing lead_s
    prev_lead = r.lead_s
    r._settle_pending = True
    r._stop_ts = 50.0
    r._stop_w_rel = 35.0
    assert r.step_settle_sample(51.0, 100.0 + 0.0) is None
    assert r._settle_pending is False and r.lead_s == prev_lead

    # Unverified-stop guard: if machine is still brewing (shot_active=True), settle/auto-tune MUST NOT run
    r.shot_active = True
    r._settle_pending = True
    r._stop_ts = 60.0
    r._stop_w_rel = 35.0
    assert r.step_settle_sample(65.0, 100.0 + 50.0) is None
    assert r.lead_s == prev_lead

    # --- v1.3.3 Hardening & Virtual-Scale Predictive Continuity Tests ---
    cfg_v133 = "/tmp/sr_selftest_v133_cfg.json"
    if os.path.exists(cfg_v133):
        os.remove(cfg_v133)

    # Test A: HTTP poll blip mid-shot MUST NOT end shot or re-tare _shot_w0
    r2 = ScaleRunner("127.0.0.1", cfg_v133)
    r2.enabled = True
    r2.override_g = 36.0
    r2.lead_s = 0.5
    r2.you_c_ml_per_bar = 0.7
    r2.set_scale_connected(True, "ACAIAL163DA", "Lunar Classic", "AA:BB:CC:DD:EE:FF")
    r2.update_weight(120.0, now=10.0)
    # Idle frame carrying previous shot's stale 92.0 ml counterVol
    r2.ingest_you_runtime(10.0, True, False, 0, 0, vol_ml=92.0, p_bar=0.0)
    assert r2.ingest_you_runtime(11.0, True, True, 1, 1, vol_ml=92.0, p_bar=1.0) == "started"
    assert r2._shot_w0 == 120.0 and r2._rt_v_valid is False, "stale previous-shot counterVol must be ignored"
    # Counter resets to 2.0 ml at t=11.5 s
    r2.ingest_you_runtime(11.5, True, True, 1, 1, vol_ml=2.0, p_bar=2.0)
    assert r2._rt_v_valid is True and abs(r2.v_in_ml - 2.0) < 1e-6
    # Espresso ramps smoothly to 15.0 g in cup (live_g = 135.0)
    r2.step_bbw_sample(15.0, 128.0, scale_live=True)
    r2.step_bbw_sample(19.9, 135.0, scale_live=True)
    r2.update_weight(135.0, now=20.0)
    r2.ingest_you_runtime(20.0, True, True, 1, 3, vol_ml=60.0, p_bar=9.0)
    # Single HTTP timeout blip (online=False) must NOT kill shot_active or re-tare!
    assert r2.ingest_you_runtime(20.5, False, False, 0, 0) is None
    assert r2.shot_active is True and r2._shot_w0 == 120.0
    # Next healthy poll must keep _shot_w0 == 120.0 (NOT 135.0!)
    assert r2.ingest_you_runtime(21.0, True, True, 1, 3, vol_ml=61.0, p_bar=9.0) is None
    assert r2.shot_active is True and r2._shot_w0 == 120.0

    # Test B: Case A (BLE disconnect AFTER first drip + pressure decline 9 -> 4 bar with C = 0.7 ml/bar)
    # Anchor at t=21.0 s: w_rel=16.0 g, V_in=61.0 ml, P=9.0 bar.
    r2.update_weight(136.0, now=21.0)
    r2.ingest_you_runtime(21.0, True, True, 1, 3, vol_ml=61.0, p_bar=9.0)
    assert r2._anchor_valid is True and abs(r2._anchor_w_g - 16.0) < 1e-6
    # Scale drops BLE at t=21.2 s!
    r2.set_scale_connected(False)
    fired_m = None
    # Simulate pressure declining 9.0 -> 4.0 bar (-5.0 bar -> +3.5 ml expansion) + 1.5 ml/s inlet water
    for step in range(1, 150):
        t = 21.0 + step * 0.1
        p_now = max(4.0, 9.0 - (t - 21.0) * 0.5)
        v_now = 61.0 + (t - 21.0) * 1.5
        if step % 2 == 0:
            r2.ingest_you_runtime(t, True, True, 1, 3, vol_ml=v_now, p_bar=p_now)
        fired_m = r2.step_bbw_sample(t, None, scale_live=False)
        if fired_m is not None:
            break
    assert fired_m is not None, "Case A Virtual-Scale model failed to fire stop!"
    assert r2.weight_mode == "predicted_anchor" and r2.shot_used_model is True
    # True cup weight at t: 16.0 + (v_now - 61.0) - 0.7*(p_now - 9.0); should trigger cleanly around 34..36.5 g
    true_cup = 16.0 + (v_now - 61.0) - 0.7 * (p_now - 9.0)
    assert 34.0 <= true_cup <= 37.0, f"Case A model stopped off-target: true_cup={true_cup:.2f}g, fired={fired_m}"
    # Auto-tune & loss learning MUST be inhibited after modeled shot!
    r2.auto_tune_lead = True
    lead_before = r2.lead_s
    r2._stop_verifying = True
    # Confirm 2 idle polls end shot
    assert r2.ingest_you_runtime(t + 0.3, True, False, 0, 0) is None
    assert r2.ingest_you_runtime(t + 0.6, True, False, 0, 0) == "ended"
    assert r2._settle_pending is False and r2.lead_s == lead_before and r2.learned_loss_ml == 0.0

    # Test C: Mid-shot auto-tared reconnect rejection (scale drops at 15g, wakes at 0.0g -> MUST reject!)
    r3 = ScaleRunner("127.0.0.1", cfg_v133)
    r3.enabled = True
    r3.override_g = 36.0
    r3.lead_s = 0.0
    r3.you_c_ml_per_bar = 0.7
    r3.set_scale_connected(True, "ACAIAL163DA", "Lunar Classic", "AA:BB:CC:DD:EE:FF")
    r3.update_weight(0.0, now=100.0)
    r3.ingest_you_runtime(100.0, True, True, 1, 3, vol_ml=0.0, p_bar=9.0)
    r3.step_bbw_sample(105.0, 8.0, scale_live=True)
    r3.step_bbw_sample(109.9, 15.0, scale_live=True)
    r3.update_weight(15.0, now=110.0)
    r3.ingest_you_runtime(110.0, True, True, 1, 3, vol_ml=58.0, p_bar=9.0)
    r3.step_bbw_sample(110.0, 15.0, scale_live=True)
    # Stale-weight watchdog (> 1.5 s since last_weight_ts while connected=True!)
    r3.ingest_you_runtime(113.0, True, True, 1, 3, vol_ml=64.0, p_bar=9.0)
    assert r3._scale_is_live_locked(113.0) is False, "stale-weight watchdog failed"
    r3.step_bbw_sample(113.0, None, scale_live=False)
    assert r3.model_active is True and abs(r3.rel_g - 21.0) <= 1.2
    # Scale reconnects having auto-tared to 0.0 g (vs 21.0 g model) -> MUST be rejected!
    r3.update_weight(0.0, now=113.5)
    r3.step_bbw_sample(113.5, 0.0, scale_live=True)
    assert r3._reconnect_rejected is True and r3.model_active is True and r3.rel_g >= 20.0

    # Test C2: Clean reconnect after +14 g of modeled progress MUST resume live immediately (no false spike hold!)
    r3b = ScaleRunner("127.0.0.1", cfg_v133)
    r3b.enabled = True
    r3b.override_g = 40.0
    r3b.lead_s = 0.0
    r3b.you_c_ml_per_bar = 0.7
    r3b.set_scale_connected(True, "ACAIAL163DA", "Lunar Classic", "AA:BB:CC:DD:EE:FF")
    r3b.update_weight(0.0, now=100.0)
    r3b.ingest_you_runtime(100.0, True, True, 1, 3, vol_ml=0.0, p_bar=9.0)
    r3b.step_bbw_sample(105.0, 8.0, scale_live=True)
    r3b.step_bbw_sample(109.9, 15.0, scale_live=True)
    r3b.update_weight(15.0, now=110.0)
    r3b.ingest_you_runtime(110.0, True, True, 1, 3, vol_ml=58.0, p_bar=9.0)
    r3b.step_bbw_sample(110.0, 15.0, scale_live=True)
    r3b.set_scale_connected(False)
    r3b.ingest_you_runtime(118.0, True, True, 1, 3, vol_ml=72.0, p_bar=9.0)  # +14 ml -> model = 29.0 g
    r3b.step_bbw_sample(118.0, None, scale_live=False)
    assert r3b.model_active is True and abs(r3b.rel_g - 29.0) <= 1.2
    r3b.set_scale_connected(True, "ACAIAL163DA", "Lunar Classic", "AA:BB:CC:DD:EE:FF")
    r3b.update_weight(29.2, now=118.2)
    r3b.step_bbw_sample(118.2, 29.2, scale_live=True)
    assert r3b.model_active is False and r3b.weight_mode == "live" and abs(r3b.rel_g - 29.2) < 1e-6

    # Test D: Case B (BLE drops BEFORE first drip, using learned_loss_ml=44.0 & C=0.7)
    r4 = ScaleRunner("127.0.0.1", cfg_v133)
    r4.enabled = True
    r4.override_g = 36.0
    r4.lead_s = 0.5
    r4.learned_loss_ml = 44.0
    r4.you_c_ml_per_bar = 0.7
    r4.set_scale_connected(True, "ACAIAL163DA", "Lunar Classic", "AA:BB:CC:DD:EE:FF")
    r4.update_weight(10.0, now=200.0)
    r4.ingest_you_runtime(200.0, True, True, 1, 1, vol_ml=0.0, p_bar=2.0)
    r4.set_scale_connected(False)  # Drops immediately during pre-infusion!
    fired_b = None
    for step in range(1, 200):
        t = 200.0 + step * 0.25
        v_now = step * 0.6  # reaches 84 ml at step 140
        p_now = 6.0 if step > 20 else 2.0
        r4.ingest_you_runtime(t, True, True, 1, 3, vol_ml=v_now, p_bar=p_now)
        fired_b = r4.step_bbw_sample(t, None, scale_live=False)
        if fired_b is not None:
            break
    assert fired_b is not None and r4.weight_mode == "predicted_prior", f"Case B prior fallback failed: {fired_b} {r4.weight_mode}"
    # Expected stop around V_in ~ 44 + 0.7*6 + 36 = 84.2 ml (minus lead)
    assert 79.0 <= r4.v_in_ml <= 87.0, f"Case B stopped at unexpected V_in={r4.v_in_ml}"

    # Test E: Late-connect 150 g cup guard & scale-less shot non-interference
    r5 = ScaleRunner("127.0.0.1", cfg_v133)
    r5.enabled = True
    r5.override_g = 36.0
    r5.ingest_you_runtime(300.0, True, True, 1, 1, vol_ml=0.0, p_bar=2.0)  # No scale connected!
    assert r5.weight_mode == "offline"
    # Scale connects 5 s into shot with 150 g cup -> MUST NOT false-stop!
    r5.set_scale_connected(True, "ACAIAL163DA", "Lunar Classic", "AA:BB:CC:DD:EE:FF")
    r5.update_weight(150.0, now=305.0)
    assert r5.step_bbw_sample(305.0, 150.0, scale_live=True) is None
    assert r5.shot_stopped is False

    # Test F: Healthy settled shot auto-learns learned_loss_ml = V_in - settled_g
    r6 = ScaleRunner("127.0.0.1", cfg_v133)
    r6.enabled = True
    r6.override_g = 36.0
    r6.lead_s = 0.5
    r6.set_scale_connected(True, "ACAIAL163DA", "Lunar Classic", "AA:BB:CC:DD:EE:FF")
    r6.update_weight(0.0, now=400.0)
    r6.ingest_you_runtime(400.0, True, True, 1, 1, vol_ml=0.0, p_bar=2.0)
    for step in range(1, 260):
        t = 400.0 + step * 0.1
        w = max(0.0, (t - 405.0) * 2.0)
        v = min(82.0, (t - 400.0) * 3.5) if t < 410 else 35.0 + (t - 410.0) * 2.0 + 10.0
        r6.update_weight(w, now=t)
        if step % 3 == 0:
            r6.ingest_you_runtime(t, True, True, 1, 3, vol_ml=v, p_bar=8.0)
        if r6.step_bbw_sample(t, w, scale_live=True) is not None:
            r6._stop_verifying = True
            r6.ingest_you_runtime(t + 0.1, True, True, 1, 3, vol_ml=80.0, p_bar=8.0)
            break
    r6.ingest_you_runtime(t + 0.3, True, False, 0, 0)
    r6.ingest_you_runtime(t + 0.6, True, False, 0, 0)
    settled6 = r6.step_settle_sample(t + 4.5, 36.5)
    assert settled6 is not None and abs(r6.learned_loss_ml - 43.5) < 0.2, f"learned_loss_ml failed: {r6.learned_loss_ml}"

    # Test G: Pre-first-drip +40 g & +15 g (<= v_in_ml) cup bumps MUST NOT trigger false stop or poison anchor (v1.3.5)
    r7 = ScaleRunner("127.0.0.1", cfg_v133)
    r7.enabled = True
    r7.override_g = 36.0
    r7.lead_s = 0.5
    r7.set_scale_connected(True, "ACAIAL163DA", "Lunar Classic", "AA:BB:CC:DD:EE:FF")
    r7.update_weight(120.0, now=100.0)
    r7.ingest_you_runtime(100.0, True, True, 1, 1, vol_ml=2.0, p_bar=2.0)
    assert r7.step_bbw_sample(100.1, 120.0, scale_live=True) is None
    assert r7.step_bbw_sample(100.2, 160.0, scale_live=True) is None  # +40 g cup bump!
    assert r7.rel_g < 2.0
    assert r7.step_bbw_sample(100.3, 120.0, scale_live=True) is None  # bump ends
    assert r7.rel_g < 1.0
    # +15 g bump while v_in_ml=20.0 ml MUST NOT poison anchor!
    r7.update_weight(135.0, now=100.35)
    r7.ingest_you_runtime(100.35, True, True, 1, 1, vol_ml=20.0, p_bar=4.0)
    assert r7._anchor_valid is False, "pre-drip +15g bump <= v_in_ml poisoned anchor!"

    # Test H: YouHttpClient.send_keytea() MUST reject {"result":false} even on HTTP 200 (v1.3.5)
    c_mock = YouHttpClient("127.0.0.1")
    c_mock.get = lambda _p, timeout=None: (True, b'{"result":false}')  # type: ignore
    ok_f, txt_f = c_mock.send_keytea(245)
    assert ok_f is False and "false" in txt_f
    c_mock.get = lambda _p, timeout=None: (True, b'{"result":true}')  # type: ignore
    ok_t, _ = c_mock.send_keytea(245)
    assert ok_t is True

    # Test I: Post-stop BLE disconnect during settle window publishes trace cleanly with stop_status='scale_lost' (BBW only; manual preserves stop_status!)
    r7.shot_active = False
    r7._settle_pending = True
    r7._settle_bbw_stopped = True
    r7._trace_cur = [{"t": 1.0, "w": 1.0, "f": 0.5, "m": 0}]
    r7.abort_settle_scale_lost()
    assert r7._settle_pending is False and r7.last_shot_trace().get("stop_status") == "scale_lost"
    r7._settle_pending = True
    r7._settle_bbw_stopped = False
    r7.stop_status = "manual_end"
    r7.abort_settle_scale_lost()
    assert r7._settle_pending is False and r7.stop_status == "manual_end"

    # Test J (Round-2): Manual statusPhase==5 maps to /api/action/man/stop + C++/Python settle parity (0.70 -> 1.00s) + back-to-back trace flush
    assert stop_path_for_group(0, 5) == "/api/action/man/stop"
    assert stop_path_for_group(0, 6) == "/api/action/man/stop"
    assert stop_path_for_group(4, 0) == "/api/action/man/stop"
    rp = ScaleRunner("127.0.0.1", cfg_v133)
    rp.enabled = True
    rp.override_g = 36.0
    rp.lead_s = 0.70
    rp.auto_tune_lead = True
    rp.set_scale_connected(True, "ACAIAL163DA", "Lunar Classic", "AA:BB:CC:DD:EE:FF")
    rp.update_weight(0.0, now=10.0)
    rp.ingest_you_runtime(10.0, True, True, 0, 5, vol_ml=0.0, p_bar=9.0)  # Manual statusPhase==5!
    t_st = 0.0
    for k in range(1, 200):
        t = 10.0 + k * 0.1
        w = k * 0.2
        rp.update_weight(w, now=t)
        f_out = rp.step_bbw_sample(t, w, scale_live=True)
        if f_out is not None:
            assert f_out[0] == "/api/action/man/stop", f"Manual sp==5 used wrong path: {f_out[0]}"
            rp._stop_verifying = True
            t_st = t
            break
    assert t_st > 0.0
    rp.ingest_you_runtime(t_st + 0.2, True, False, 0, 0)
    rp.ingest_you_runtime(t_st + 0.4, True, False, 0, 0)
    set_p = rp.step_settle_sample(t_st + 4.2, 38.0)  # +2.0 g overshoot @ 2.0 g/s -> +0.30 s clamp -> 1.00 s (matches C++!)
    assert set_p is not None and abs(set_p["suggested_lead_s"] - 1.00) < 1e-4, f"Settle parity mismatch: {set_p}"

    # Test K (Round-3): 15 s offline abort while _stop_verifying MUST set offline_abort (NEVER stop_verified=True or _settle_pending!)
    ro = ScaleRunner("127.0.0.1", cfg_v133)
    ro.enabled = True
    ro.override_g = 36.0
    ro.lead_s = 0.70
    ro.auto_tune_lead = True
    ro.set_scale_connected(True, "ACAIAL163DA", "Lunar Classic", "AA:BB:CC:DD:EE:FF")
    ro.update_weight(0.0, now=100.0)
    ro.ingest_you_runtime(100.0, True, True, 1, 3, vol_ml=0.0, p_bar=9.0)
    ro.ingest_you_runtime(105.0, True, True, 1, 3, vol_ml=30.0, p_bar=9.0)
    ro._stop_verifying = True
    ro.shot_stopped = True
    ev_off = ro.ingest_you_runtime(120.5, False, False, 0, 0)  # > 15 s offline!
    assert ev_off == "ended", f"expected offline abort ended, got {ev_off}"
    assert ro.stop_verified is False and ro._settle_pending is False and ro.stop_status == "offline_abort", (
        f"R3 P1-1 FAILED: offline abort falsely verified stop: {ro.stop_verified}, {ro._settle_pending}, {ro.stop_status}"
    )

    # Test L (v1.3.7): Healthy 20 g basket 67.2 ml learning + OPV-weep alert outlier guard + post-shot cmd 13/14 encoding
    cfg_v137 = "/tmp/sr_selftest_v137_cfg.json"
    if os.path.exists(cfg_v137):
        os.remove(cfg_v137)
    rl = ScaleRunner("127.0.0.1", cfg_v137)
    rl.enabled = True
    rl.lead_s = 0.70
    rl.auto_tune_lead = True
    rl.you_dose_g = 20.0
    rl.set_scale_connected(True, "ACAIAL163DA", "Lunar Classic", "AA:BB:CC:DD:EE:FF")
    rl.update_weight(0.0, now=500.0)
    rl.ingest_you_runtime(500.0, True, True, 1, 3, vol_ml=0.0, p_bar=8.6)
    for w_st, t_st in ((10.0, 505.0), (20.0, 510.0), (30.0, 514.0), (40.0, 517.0), (49.0, 520.0)):
        rl.update_weight(w_st, now=t_st)
        rl.step_bbw_sample(t_st, w_st, scale_live=True)
    rl.update_weight(49.0, now=520.1)
    rl.ingest_you_runtime(520.1, True, True, 1, 3, vol_ml=118.0, p_bar=6.0)
    # Manual end (not BBW stopped) -> 3 idle polls end shot & arm post-shot settle without altering lead_s!
    rl.ingest_you_runtime(520.5, True, False, 0, 0)
    rl.ingest_you_runtime(521.0, True, False, 0, 0)
    assert rl.ingest_you_runtime(521.5, True, False, 0, 0) == "ended"
    rl.update_weight(50.8, now=525.5)
    s_l1 = rl.step_settle_sample(525.5, 50.8)
    assert s_l1 is not None and s_l1["bbw_stopped"] is False and s_l1["opv_warn"] is False
    assert abs(rl.learned_loss_ml - 67.2) < 0.2 and abs(rl.lead_s - 0.70) < 1e-6
    # Verify send_post_shot_weight emits non-zero [244, 13, 6, 244, 14, 9] for 50.8 g and [244, 13, 6, 244, 14, 1] for 50.0 g (NEVER keyTea/0!)
    sent_kt: List[int] = []
    rl.http.send_keytea = lambda v, timeout=None: (sent_kt.append(v) or True, '{"result":true}')  # type: ignore
    ok_pw, _ = rl.send_post_shot_weight(50.8, step_delay_s=0.0)
    assert ok_pw and sent_kt == [244, 13, 6, 244, 14, 9], f"bad cmd 13/14 seq for 50.8g: {sent_kt}"
    sent_kt.clear()
    ok_pw0, _ = rl.send_post_shot_weight(50.0, step_delay_s=0.0)
    assert ok_pw0 and sent_kt == [244, 13, 6, 244, 14, 1] and 0 not in sent_kt, f"bad cmd 13/14 seq for 50.0g: {sent_kt}"
    # OPV weep outlier (145 ml in, 45.0 g out -> 100.0 ml >= 67.2 + 25 = 92.2 ml) -> opv_warn=True & learned_loss_ml protected!
    rl.update_weight(0.0, now=600.0)
    rl.ingest_you_runtime(600.0, True, True, 1, 3, vol_ml=0.0, p_bar=9.0)
    for w_st, t_st in ((10.0, 604.0), (20.0, 608.0), (30.0, 611.0), (40.0, 614.0), (44.5, 615.0)):
        rl.update_weight(w_st, now=t_st)
        rl.step_bbw_sample(t_st, w_st, scale_live=True)
    rl.update_weight(44.5, now=615.1)
    rl.ingest_you_runtime(615.1, True, True, 1, 3, vol_ml=145.0, p_bar=9.0)
    rl.ingest_you_runtime(615.5, True, False, 0, 0)
    rl.ingest_you_runtime(616.0, True, False, 0, 0)
    assert rl.ingest_you_runtime(616.5, True, False, 0, 0) == "ended"
    rl.update_weight(45.0, now=620.5)
    s_l2 = rl.step_settle_sample(620.5, 45.0)
    assert s_l2 is not None and s_l2["opv_warn"] is True and rl.opv_warn is True
    assert abs(rl.learned_loss_ml - 67.2) < 0.2, f"OPV outlier poisoned learned_loss_ml: {rl.learned_loss_ml}"

    # Test L (v1.3.9): Bounded Hub calibration sync + active-shot 409 lock + diagnostics JSON
    exp_ll = 2.0 * (rl.you_dose_g if rl.you_dose_g >= 7.0 else 18.0) + 22.0
    cal_r = rl.apply_hub_calibration(flow_gain=0.96, headspace_ml=22.0)
    assert abs(cal_r["hub_flow_gain"] - 0.96) < 1e-4 and abs(cal_r["learned_loss_ml"] - exp_ll) < 0.2
    try:
        rl.apply_hub_calibration(flow_gain=1.50)
        raise AssertionError("expected ValueError for out-of-bounds flow_gain")
    except ValueError:
        pass
    rl.shot_active = True
    try:
        rl.apply_hub_calibration(flow_gain=1.0)
        raise AssertionError("expected PermissionError during active shot")
    except PermissionError:
        pass
    rl.shot_active = False
    diag = rl.diagnostics_snapshot()
    assert diag["version"] == "1.4.1d" and diag["calibration"]["hub_flow_gain"] == 0.96

    # Test N (v1.3.13): auto_tare config + 2x pre-drip retry + negative-drift recovery
    r_at = ScaleRunner("127.0.0.1", "/tmp/_test_bbw_at.json")
    r_at.update_config(auto_tare=True)
    assert r_at.snapshot()["auto_tare"] is True
    r_at.set_scale_connected(True, "LUNAR-TEST", "Lunar 2021")
    r_at.update_weight(-2.5, now=100.0)
    r_at.ingest_you_runtime(100.0, True, True, 1, 1)
    r_at._auto_tare_retries = 2
    r_at._auto_tare_t0 = 100.0
    r_at.step_bbw_sample(100.5, -2.5, scale_live=True)
    assert r_at.tare_evt.is_set() and r_at._auto_tare_retries == 1, "auto_tare 1st 450ms pre-drip retry did not fire!"
    r_at.tare_evt.clear()
    r_at.step_bbw_sample(101.0, -2.5, scale_live=True)
    assert r_at.tare_evt.is_set() and r_at._auto_tare_retries == 0, "auto_tare 2nd 450ms pre-drip retry did not fire!"
    r_at.tare_evt.clear()
    r_at.step_bbw_sample(101.2, 0.0, scale_live=True)
    assert abs(r_at._shot_w0) < 0.1, f"auto_tare negative-drift recovery failed: w0={r_at._shot_w0}"

    # Test M (v1.3.10, Rule-10 hardware reproducer): 2.5 s post-shot ph=3 tail bounce MUST NOT restart phantom shot
    # (15:16:31 log), while genuine ph=1 back-to-back shot STILL starts immediately!
    rl.update_weight(0.0, now=700.0)
    assert rl.ingest_you_runtime(700.0, True, True, 0, 1, vol_ml=0.0, you_tg=50.0) == "started"
    assert rl.ingest_you_runtime(710.0, True, False, 0, 0) is None
    assert rl.ingest_you_runtime(710.3, True, False, 0, 0) is None
    assert rl.ingest_you_runtime(710.6, True, False, 0, 0) == "ended"
    assert rl.ingest_you_runtime(711.6, True, True, 0, 3) is None and not rl.shot_active, "1s post-shot ph=3 bounce started phantom shot!"
    assert rl.ingest_you_runtime(711.8, True, True, 0, 1) == "started" and rl.shot_active, "genuine ph=1 back-to-back shot blocked!"

    # Test O (v1.3.15, Discussion #25 @CremaChris Bloomy Double reproducer):
    # Real live BLE scale (20.2 g at V_in=79 ml, 58.8 ml real retention vs 42 ml prior) MUST NOT be banned
    # by reconnect_rejected against unanchored PredictedPrior, nor locked out after shot-start Auto-Tare!
    rb = ScaleRunner("127.0.0.1", "/tmp/_test_bbw_bloomy.json")
    rb.enabled = True
    rb.auto_tare = True
    rb.you_target_g = 36.0
    rb.lead_s = 0.7
    rb.learned_loss_ml = 42.0
    rb.you_c_ml_per_bar = 0.8
    rb.set_scale_connected(True, "ACAIA-CHRIS", "Lunar 2021")
    rb.update_weight(0.0, now=10.0)
    assert rb.ingest_you_runtime(10.0, True, True, 1, 1, vol_ml=0.0, p_bar=1.8) == "started"
    rb.ingest_you_runtime(45.0, True, True, 1, 3, vol_ml=58.0, p_bar=3.2)
    rb.update_weight(1.8, now=45.0)
    rb.step_bbw_sample(45.0, 1.8, scale_live=True)
    assert rb._anchor_valid is False
    rb.step_bbw_sample(46.6, None, scale_live=False)
    assert rb.model_active is True and rb.weight_mode == "predicted_prior"
    rb.step_bbw_sample(46.8, 3.0, scale_live=True)
    assert rb._reconnect_rejected is False and rb.model_active is False and rb.weight_mode == "live"
    assert abs(rb.rel_g - 3.0) < 0.01
    rb.step_bbw_sample(53.0, 11.5, scale_live=True)
    rb.ingest_you_runtime(60.0, True, True, 1, 3, vol_ml=78.6, p_bar=3.2)
    rb.step_bbw_sample(60.0, 20.0, scale_live=True)
    rb.ingest_you_runtime(60.2, True, True, 1, 3, vol_ml=79.0, p_bar=3.2)
    assert rb.step_bbw_sample(60.3, 20.1, scale_live=True) is None
    assert rb.step_bbw_sample(60.4, 20.2, scale_live=True) is None
    assert rb.shot_stopped is False and rb.weight_mode == "live" and abs(rb.rel_g - 20.2) < 0.01
    # Test O2: Auto-tare BLE pause across shot-start HTTP RTT -> resumes at 0.0 g at t=4.2 s (V_in=22 ml)
    rb2 = ScaleRunner("127.0.0.1", "/tmp/_test_bbw_bloomy2.json")
    rb2.enabled = True
    rb2.auto_tare = True
    rb2.you_target_g = 36.0
    rb2.lead_s = 0.7
    rb2.learned_loss_ml = 42.0
    rb2.you_c_ml_per_bar = 0.8
    rb2.set_scale_connected(True, "ACAIA-CHRIS", "Lunar 2021")
    rb2.last_connected_ts = 100.0
    rb2.has_weight = False
    assert rb2.ingest_you_runtime(100.0, True, True, 1, 1, vol_ml=0.0, p_bar=1.8) == "started"
    assert rb2._shot_has_w0 is False and rb2.weight_mode == "predicted_prior"
    rb2.ingest_you_runtime(104.0, True, True, 1, 1, vol_ml=22.0, p_bar=1.8)
    rb2.step_bbw_sample(104.0, None, scale_live=False)
    rb2.step_bbw_sample(104.2, 0.0, scale_live=True)
    assert rb2._shot_has_w0 is True and rb2.model_active is False and rb2.weight_mode == "live"
    rb2.step_bbw_sample(135.0, 10.0, scale_live=True)
    rb2.step_bbw_sample(150.0, 20.0, scale_live=True)
    rb2.ingest_you_runtime(150.4, True, True, 1, 3, vol_ml=79.0, p_bar=3.2)
    assert rb2.step_bbw_sample(150.4, 20.2, scale_live=True) is None and rb2.shot_stopped is False and abs(rb2.rel_g - 20.2) < 0.01
    # Test O3: Pre-drip 4.0 s grace keeps still-connected quiet scale live at 2.5 s
    rb2.update_weight(0.0, now=200.0)
    assert rb2._scale_is_live_locked(202.5, stale_s=4.0) is True
    assert rb2._scale_is_live_locked(204.5, stale_s=4.0) is False

    # Test P: Stepdown Basket Mode (v1.3.17) isolates learned_loss_sd_ml from 58 mm learned_loss_ml & adds +12 ml void at 49 mm
    cfg_sd = "/tmp/_test_bbw_stepdown.json"
    if os.path.exists(cfg_sd):
        os.remove(cfg_sd)
    rsd = ScaleRunner("127.0.0.1", cfg_sd)
    rsd.you_dose_g = 18.0
    rsd.learned_loss_ml = 44.0
    rsd.basket_mm = 49
    assert abs(rsd._effective_loss_prior_locked() - 51.0) < 0.1, f"49mm default prior expected 51.0, got {rsd._effective_loss_prior_locked()}"
    rsd.set_scale_connected(True, "ACAIAL163DA", "Lunar Classic", "AA:BB:CC:DD:EE:FF")
    rsd.update_weight(0.0, now=600.0)
    rsd.ingest_you_runtime(600.0, True, True, 1, 3, vol_ml=0.0, p_bar=8.6)
    for w_st, t_st in ((10.0, 608.0), (20.0, 614.0), (30.0, 620.0), (40.0, 624.0), (45.0, 628.0)):
        rsd.update_weight(w_st, now=t_st)
        rsd.step_bbw_sample(t_st, w_st, scale_live=True)
    rsd.ingest_you_runtime(628.1, True, True, 1, 3, vol_ml=102.0, p_bar=6.0)
    rsd.update_weight(45.0, now=629.2)
    rsd.ingest_you_runtime(628.5, True, False, 0, 0)
    rsd.ingest_you_runtime(629.0, True, False, 0, 0)
    assert rsd.ingest_you_runtime(629.5, True, False, 0, 0) == "ended"
    rsd.update_weight(45.0, now=633.5)
    s_sd = rsd.step_settle_sample(633.5, 45.0)
    assert s_sd is not None and s_sd["opv_warn"] is False
    assert abs(rsd.learned_loss_sd_ml - 57.0) < 0.2 and abs(rsd.learned_loss_ml - 44.0) < 0.1, "Stepdown leaked into 58mm EMA!"
    rsd.basket_mm = 0
    assert abs(rsd._effective_loss_prior_locked() - 44.0) < 0.1
    # 41 mm LM1 single (6.0g..7.5g): +23 ml void prior & d_idx=14..17 decode
    for kt_val, exp_mm in ((22324, 49), (22900, 41), (23092, 44), (22004, 0)):
        di = (kt_val - 22000) >> 6
        bm = (44 + di) if 1 <= di <= 13 else (27 + di) if 14 <= di <= 17 else 0
        assert bm == exp_mm, f"keyTea {kt_val}: expected {exp_mm}, got {bm}"
    rsd.basket_mm = 41
    rsd.learned_loss_sd_ml = 0.0
    rsd.you_dose_g = 7.5
    assert abs(rsd._effective_loss_prior_locked() - (7.5 * 2.0 + 8.0 + 13.0)) < 0.1

    # Test P (v1.4.1b): First-Drop detection (>= 0.3g) & compliance-adjusted Hydraulic Drift monitor
    r_v14 = ScaleRunner("127.0.0.1", "/tmp/_test_bbw_v14.json")
    r_v14.update_config(first_drop_adv=True)
    assert r_v14.snapshot()["first_drop_adv"] is True
    r_v14.set_scale_connected(True, "LUNAR-V14", "Lunar 2021")
    r_v14.update_weight(0.0, now=100.0)
    r_v14.ingest_you_runtime(100.0, True, True, 1, 1, vol_ml=0.0, p_bar=3.0, you_tg=40.0)
    r_v14.step_bbw_sample(104.0, 0.5, scale_live=True)
    assert r_v14.first_drop_ms == 4000, f"expected 4000ms first drop, got {r_v14.first_drop_ms}"
    # P1: Healthy 3->9 bar ramp with C=0.8 compliance (+4.8 ml) MUST NOT false-alarm!
    w_p, v_p, p_p = 5.0, 45.0, 3.0
    for st in range(160):
        ts = 112.0 + st * 0.1
        if st < 40:
            p_p = 3.0 + (st + 1) * (6.0 / 40.0)
            v_p += 0.2 + 0.8 * (6.0 / 40.0)
        else:
            p_p = 9.0
            v_p += 0.2
        w_p += 0.2
        if st % 2 == 0:
            r_v14.ingest_you_runtime(ts, True, True, 1, 3, vol_ml=v_p, p_bar=p_p, you_tg=40.0)
        r_v14.step_bbw_sample(ts, w_p, scale_live=True)
    assert not r_v14.opv_warn and abs(r_v14.opv_slope_mlps) < 0.10, f"Healthy ramp false-alarmed: {r_v14.opv_slope_mlps}"
    # P2: Healthy fast 3.0 g/s shot with benign +16% flowmeter K-factor MUST NOT false-alarm!
    r_kf = ScaleRunner("127.0.0.1", "/tmp/_test_bbw_kf.json")
    r_kf.set_scale_connected(True, "LUNAR-KF", "Lunar 2021")
    r_kf.update_weight(0.0, now=200.0)
    r_kf.ingest_you_runtime(200.0, True, True, 1, 3, vol_ml=0.0, p_bar=9.0, you_tg=48.0)
    w_p, v_p = 6.0, 46.0
    for st in range(120):
        ts = 210.0 + st * 0.1
        w_p += 0.30; v_p += 0.348
        if st % 2 == 0:
            r_kf.ingest_you_runtime(ts, True, True, 1, 3, vol_ml=v_p, p_bar=9.0, you_tg=48.0)
        r_kf.step_bbw_sample(ts, w_p, scale_live=True)
    assert not r_kf.opv_warn, f"Benign +16% K-factor false-alarmed: {r_kf.opv_slope_mlps}"
    # P3: Real sustained 0.75 ml/s 3-way weep at steady 9 bar on slow 0.6 g/s choked shot MUST WARN!
    r_wk = ScaleRunner("127.0.0.1", "/tmp/_test_bbw_wk.json")
    r_wk.set_scale_connected(True, "LUNAR-WK", "Lunar 2021")
    r_wk.update_weight(0.0, now=300.0)
    r_wk.ingest_you_runtime(300.0, True, True, 1, 3, vol_ml=0.0, p_bar=9.0, you_tg=40.0)
    w_p, v_p = 10.0, 54.0
    for st in range(120):
        ts = 310.0 + st * 0.1
        w_p += 0.06; v_p += 0.06 + 0.075
        if st % 2 == 0:
            r_wk.ingest_you_runtime(ts, True, True, 1, 3, vol_ml=v_p, p_bar=9.0, you_tg=40.0)
        r_wk.step_bbw_sample(ts, w_p, scale_live=True)
    assert r_wk.opv_warn and 0.70 < r_wk.opv_slope_mlps < 0.80, f"Real 0.75 ml/s 3-way weep missed: {r_wk.opv_slope_mlps}"

    # Test Q (v1.4.1b): Config persistence + P0-6 mode-switch spike guard + P1-10 weight bounds
    r_v15 = ScaleRunner("127.0.0.1", "/tmp/_test_bbw_v141.json")
    r_v15.update_config(stage_weights="1:0.3,2:18.0,3:28.0", viz_en=True, viz_user="u@ex.com", mqtt_en=True, mqtt_host="192.168.1.10", mqtt_prefix="youmod")
    s15 = r_v15.snapshot()
    assert s15["version"] == "1.4.1d" and s15["stage_weights"] == "1:0.3,2:18.0,3:28.0" and s15["viz_en"] is True and s15["mqtt_en"] is True
    r_v15b = ScaleRunner("127.0.0.1", "/tmp/_test_bbw_v141.json")
    assert r_v15b.stage_weights == "1:0.3,2:18.0,3:28.0" and r_v15b.mqtt_host == "192.168.1.10"
    # P1-10: out-of-bounds / NaN weight rejected
    r_v15.update_weight(12.3, now=50.0)
    r_v15.update_weight(99999.0, now=51.0)
    r_v15.update_weight(float("nan"), now=52.0)
    assert abs(r_v15.live_g - 12.3) < 1e-4
    # P0-6: Live -> PredictedPrior transition resets flow window (no synthetic 15 g/s premature auto-stop!)
    r_p6 = ScaleRunner("127.0.0.1", "/tmp/_test_bbw_p06.json")
    r_p6.enabled = True; r_p6.you_target_g = 36.0; r_p6.lead_s = 1.0; r_p6.learned_loss_ml = 35.0; r_p6.you_c_ml_per_bar = 0.8
    r_p6.set_scale_connected(True, "LUNAR-P06", "Lunar 2021")
    r_p6.update_weight(0.0, now=10.0)
    r_p6.ingest_you_runtime(10.0, True, True, 1, 1, vol_ml=60.0, p_bar=3.0)
    for k in range(10):
        r_p6.step_bbw_sample(10.0 + k * 0.1, 0.0, scale_live=True)
    r_p6.ingest_you_runtime(11.0, True, True, 1, 1, vol_ml=62.0, p_bar=3.0)
    assert r_p6.step_bbw_sample(11.1, None, scale_live=False) is None
    assert r_p6.step_bbw_sample(11.2, None, scale_live=False) is None
    assert r_p6.weight_mode == "predicted_prior" and r_p6.flow_gps < 5.0

    # Test R (v1.4.1d / Issue #62): ShotTargetSync bounded retry past stale 41.0 g ESP32 cache -> 20.0 g
    ts_py = ShotTargetSync()
    ts_py.start_shot(100.0, False, 41.0)
    ts_py.note_start_poll(False, 0.0)
    assert not ts_py.poll_due(101.0, False, False)
    assert ts_py.poll_due(101.5, False, False)
    assert not ts_py.on_poll_result(101.5, False, 0.0) and not ts_py.is_synced
    assert ts_py.poll_due(102.7, False, False)
    assert ts_py.on_poll_result(102.7, True, 20.0) and ts_py.is_synced
    ts_py2 = ShotTargetSync()
    ts_py2.start_shot(200.0, False, 41.0)
    ts_py2.note_start_poll(True, 41.0)
    assert not ts_py2.on_poll_result(201.5, True, 41.0) and not ts_py2.is_synced
    assert not ts_py2.poll_due(203.0, False, False) and ts_py2.poll_due(203.5, False, False)
    assert ts_py2.on_poll_result(203.5, True, 20.0) and ts_py2.is_synced

    # Test S (v1.4.1h / Issue #67): IdleTargetSync 1.4s steady 4s-burst capture, 0.75s/80s fast-sync on basket/dose/post-shot, pre-HB guard
    its = IdleTargetSync()
    assert abs(its.poll_interval_s(100.0, False) - 1.40) < 1e-6
    assert not its.on_basket_mm(100.0, 0, False) and not its.fast_active(100.0)
    assert its.on_basket_mm(105.0, 41, False) and its.fast_active(105.0)
    assert abs(its.poll_interval_s(105.0, False) - 0.75) < 1e-6
    assert abs(its.poll_interval_s(184.5, False) - 0.75) < 1e-6
    its.on_target_received(140.0)
    assert not its.fast_active(140.0) and abs(its.poll_interval_s(140.0, False) - 1.40) < 1e-6
    assert not its.on_dose_g(200.0, 18.0, False)
    assert its.on_dose_g(202.0, 9.0, False) and its.fast_active(202.0)
    its.on_target_received(205.0)
    its.on_shot_end(250.0, False, False)
    assert its.fast_active(250.0)
    assert not its.should_read_before_hb(10.5, 10.0) and its.should_read_before_hb(10.65, 10.0)

    print(f"PASS youmod_scalerunner v1.4.1h self-test (all 12 scale protocols + Issue #62/67 TargetSync + P0-6/P1-3/P1-10 hardening + First-Drop & Hydraulic Drift + Stepdown + loss learning {r6.learned_loss_ml:.1f}ml / {rl.learned_loss_ml:.1f}ml / sd={rsd.learned_loss_sd_ml:.1f}ml)")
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
                        if sp.acaia_state is not None and sp.acaia_state.battery_pct is not None:
                            runner.update_battery(sp.acaia_state.battery_pct)
                        if w is not None:
                            runner.update_weight(w)

                    runner.set_scale_connected(True, dev_name, sp.proto, dev_mac)
                    await client.start_notify(sp.nt_uuid, on_notify)
                    if sp.wr_uuid and sp.handshake_pkts:
                        for idx, pkt in enumerate(sp.handshake_pkts):
                            await client.write_gatt_char(sp.wr_uuid, pkt, response=False)
                            if idx + 1 < len(sp.handshake_pkts):
                                await asyncio.sleep(0.15 if pkt == acaia_ident() else 0.05)
                    print(
                        f"[{time.strftime('%H:%M:%S')}] Connected {dev_name} [{sp.proto}] — Instant-Stop BBW active",
                        flush=True,
                    )

                    last_hb = time.monotonic()
                    last_ident = last_hb
                    conn_t0 = last_hb
                    hb_fails = 0
                    tare_seq = 0
                    while client.is_connected:
                        await asyncio.sleep(0.05)
                        # Silent-stream watchdog: if connected > 15 s without weight updates, reconnect & re-handshake cleanly
                        now_ble = time.monotonic()
                        with runner.lock:
                            ref_ts = runner.last_weight_ts if runner.has_weight else conn_t0
                        if (now_ble - ref_ts) > 15.0:
                            print(f"[{time.strftime('%H:%M:%S')}] BLE silent-stream watchdog (>15s without weight) — reconnecting", flush=True)
                            break
                        # Acaia Open Protocol v1.0 §4 step 5: retry Identify -> 150ms -> Notify Req every 1 s until first valid frame
                        if (
                            sp.acaia_state is not None
                            and not sp.acaia_state.has_valid_frame
                            and sp.wr_uuid
                            and (now_ble - last_ident) >= 1.0
                        ):
                            last_ident = now_ble
                            try:
                                await client.write_gatt_char(sp.wr_uuid, acaia_ident(), response=False)
                                await asyncio.sleep(0.15)
                                await client.write_gatt_char(sp.wr_uuid, acaia_notify_cfg(), response=False)
                            except Exception:
                                pass
                        if runner.reconnect_evt.is_set():
                            runner.reconnect_evt.clear()
                            print(f"[{time.strftime('%H:%M:%S')}] Reconnect requested — switching scale", flush=True)
                            break
                        if runner.scan_evt.is_set():
                            # Defer live BLE scans while brewing so we never starve Acaia's 2.5 s heartbeat mid-shot
                            with runner.lock:
                                busy_shot = runner.shot_active
                            if not busy_shot:
                                runner.scan_evt.clear()
                                # Refresh Acaia heartbeat right before live scan and cap scan at 2.2 s (< 2.5 s Acaia timeout)
                                if sp.wr_uuid and sp.heartbeat_pkt and sp.heartbeat_s > 0:
                                    try:
                                        await client.write_gatt_char(sp.wr_uuid, sp.heartbeat_pkt, response=False)
                                        last_hb = time.monotonic()
                                    except Exception:
                                        pass
                                try:
                                    items = await _discover_ble(BleakScanner, timeout=2.2)
                                    res = _format_scan_results(items)
                                    runner.set_scan_results(res)
                                    print(f"[{time.strftime('%H:%M:%S')}] Live BLE scan finished ({len(res)} devices)", flush=True)
                                except Exception as exc:
                                    runner.set_scan_results([])
                                    print(f"[{time.strftime('%H:%M:%S')}] Live BLE scan error: {exc}", flush=True)
                        if runner.tare_evt.is_set():
                            runner.tare_evt.clear()
                            if sp.wr_uuid and sp.tare_pkt:
                                pkt = sp.tare_pkt
                                if sp.proto == "Decent":
                                    tare_seq = (tare_seq % 255) + 1
                                    pkt = bytes([0x03, 0x0F, tare_seq, 0x00, 0x00, 0x01, 0x03 ^ 0x0F ^ tare_seq ^ 0x01])
                                ok_t = False
                                try:
                                    await client.write_gatt_char(sp.wr_uuid, pkt, response=False)
                                    ok_t = True
                                except Exception:
                                    try:
                                        await client.write_gatt_char(sp.wr_uuid, pkt, response=True)
                                        ok_t = True
                                    except Exception:
                                        ok_t = False
                                with runner.lock:
                                    runner.tare_attempts += 1
                                    if ok_t:
                                        runner.tare_ok += 1
                                    else:
                                        runner.tare_fail += 1
                                if ok_t:
                                    print(f"[{time.strftime('%H:%M:%S')}] Sent BLE tare to {dev_name} [{sp.proto}]", flush=True)
                                else:
                                    print(f"[{time.strftime('%H:%M:%S')}] BLE tare FAILED for {dev_name} [{sp.proto}]", flush=True)
                        hb_iv = 0.5 if hb_fails > 0 else sp.heartbeat_s
                        if sp.wr_uuid and sp.heartbeat_pkt and sp.heartbeat_s > 0 and (time.monotonic() - last_hb >= hb_iv):
                            last_hb = time.monotonic()
                            try:
                                await client.write_gatt_char(sp.wr_uuid, sp.heartbeat_pkt, response=False)
                                hb_fails = 0
                            except Exception:
                                hb_fails += 1
                                if hb_fails >= 3:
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
    ap.add_argument("host", nargs="?", help="Sanremo YOU IP address (e.g. 192.168.1.50)")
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
