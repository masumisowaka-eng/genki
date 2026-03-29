#!/usr/bin/env python3
"""Generate PWA icons using only stdlib (no Pillow needed)."""
import struct, zlib, math

def write_png(filename, size):
    # Draw a gradient square with a flower emoji-style circle
    img = []
    for y in range(size):
        row = []
        for x in range(size):
            # Background gradient: pink -> orange
            t = x / size
            r = int(247 * (1 - t) + 249 * t)
            g = int(125 * (1 - t) + 169 * t)
            b = int(196 * (1 - t) + 78 * t)

            # Soft circular mask for rounded look
            cx, cy = size / 2, size / 2
            dist = math.sqrt((x - cx)**2 + (y - cy)**2)
            radius = size * 0.45
            if dist > radius + 2:
                r, g, b = 245, 167, 199  # outside: light pink bg
            elif dist > radius:
                alpha = (dist - radius) / 2
                r = int(r * (1 - alpha) + 245 * alpha)
                g = int(g * (1 - alpha) + 167 * alpha)
                b = int(b * (1 - alpha) + 199 * alpha)

            row.extend([r, g, b])
        img.append(bytes([0] + row))  # filter byte

    def make_chunk(chunk_type, data):
        c = chunk_type + data
        return struct.pack('>I', len(data)) + c + struct.pack('>I', zlib.crc32(c) & 0xffffffff)

    sig = b'\x89PNG\r\n\x1a\n'
    ihdr_data = struct.pack('>IIBBBBB', size, size, 8, 2, 0, 0, 0)
    ihdr = make_chunk(b'IHDR', ihdr_data)
    raw = b''.join(img)
    idat = make_chunk(b'IDAT', zlib.compress(raw, 9))
    iend = make_chunk(b'IEND', b'')

    with open(filename, 'wb') as f:
        f.write(sig + ihdr + idat + iend)
    print(f'Created {filename} ({size}x{size})')

write_png('icon-192.png', 192)
write_png('icon-512.png', 512)
