# -*- coding: utf-8 -*-
"""Minimal PE / CLI metadata reader for Assembly-CSharp.dll.

Only what we need: locate the #US (user string) heap and enumerate
the UTF-16 string literals stored there in place.

Format notes (ECMA-335):
  #US heap: repeated [compressed uint byteLength][UTF-16 chars][1 flag byte]
  The byteLength counts everything AFTER the length field (chars + flag).
"""
import struct
import sys
from pathlib import Path


def read_compressed_uint(buf, pos):
    b0 = buf[pos]
    if b0 & 0x80 == 0:
        return b0, pos + 1
    if b0 & 0xC0 == 0x80:
        return ((b0 & 0x3F) << 8) | buf[pos + 1], pos + 2
    return ((b0 & 0x1F) << 24) | (buf[pos + 1] << 16) | (buf[pos + 2] << 8) | buf[pos + 3], pos + 4


class PE:
    def __init__(self, path):
        self.path = Path(path)
        self.buf = self.path.read_bytes()

    def u16(self, off):
        return struct.unpack_from("<H", self.buf, off)[0]

    def u32(self, off):
        return struct.unpack_from("<I", self.buf, off)[0]

    def u64(self, off):
        return struct.unpack_from("<Q", self.buf, off)[0]

    def parse(self):
        b = self.buf
        e_lfanew = self.u32(0x3C)
        assert b[e_lfanew:e_lfanew + 4] == b"PE\0\0", "not a PE"
        coff = e_lfanew + 4
        nsections = self.u16(coff + 2)
        optsize = self.u16(coff + 16)
        opt = coff + 20
        magic = self.u16(opt)
        self.pe32plus = magic == 0x20B
        # DataDirectory starts at opt+96 (PE32) or opt+112 (PE32+)
        dd = opt + (112 if self.pe32plus else 96)
        cli_rva, cli_size = self.u32(dd + 14 * 8), self.u32(dd + 14 * 8 + 4)
        sections = []
        sec = opt + optsize
        for i in range(nsections):
            s = sec + i * 40
            name = b[s:s + 8].rstrip(b"\0").decode("ascii", "replace")
            vsize = self.u32(s + 8)
            vaddr = self.u32(s + 12)
            rawsize = self.u32(s + 16)
            rawptr = self.u32(s + 20)
            sections.append((name, vaddr, vsize, rawptr, rawsize))
        self.sections = sections
        self.cli_off = self.rva2off(cli_rva)
        self.metadata_off = self.rva2off(self.u32(self.cli_off + 8))
        self.metadata_size = self.u32(self.cli_off + 12)
        return self

    def rva2off(self, rva):
        for name, vaddr, vsize, rawptr, rawsize in self.sections:
            if vaddr <= rva < vaddr + max(vsize, rawsize):
                return rawptr + (rva - vaddr)
        raise ValueError("RVA not mapped: %#x" % rva)

    def streams(self):
        b = self.buf
        m = self.metadata_off
        assert b[m:m + 4] == b"BSJB", "bad metadata signature"
        verlen = self.u32(m + 12)
        p = m + 16 + verlen + 2          # +2: Flags field before Streams count
        nstreams = self.u16(p)
        p += 2
        out = {}
        for _ in range(nstreams):
            off = self.u32(p)
            size = self.u32(p + 4)
            p += 8
            end = b.index(b"\0", p)
            name = b[p:end].decode("ascii")
            p = (end + 1 + 3) & ~3
            out[name] = (m + off, size)
        return out

    def us_strings(self):
        """Yield (heap_offset, str) for every entry in #US."""
        base, size = self.streams()["#US"]
        b = self.buf
        p = base
        end = base + size
        while p < end:
            try:
                length, q = read_compressed_uint(b, p)
            except IndexError:
                break
            if length == 0:          # heap starts with a lone 0 byte (empty string)
                p = q
                continue
            raw = b[q:q + length]
            data = raw[:-1]  # drop trailing flag byte
            if len(data) >= 2 and len(data) % 2 == 0:
                try:
                    s = data.decode("utf-16le")
                except UnicodeDecodeError:
                    s = data.decode("utf-16le", "replace")
            else:
                s = data.decode("utf-16le", "replace") if data else ""
            yield p - base, s
            p = q + length


if __name__ == "__main__":
    dll = sys.argv[1] if len(sys.argv) > 1 else r"D:\YandereSimLauncher\YandereSimulator\YandereSimulator_Data\Managed\Assembly-CSharp.dll"
    pe = PE(dll).parse()
    st = pe.streams()
    print("sections:", pe.sections)
    print("streams:")
    for k, v in st.items():
        print("   %-10s off=%#x size=%d" % (k, v[0], v[1]))
    items = list(pe.us_strings())
    print("US entries:", len(items))
    total_chars = sum(len(s) for _, s in items)
    print("total chars:", total_chars)
    from collections import Counter
    c = Counter(s for _, s in items)
    print("unique:", len(c))
    # show some samples
    for off, s in items[:15]:
        print("%#08x %r" % (off, s[:80]))
