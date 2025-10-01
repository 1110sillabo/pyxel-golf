"""Generate simple placeholder PNG images without external deps.

Creates:
- placeholder_ball_16.png : 16x16 white ball with dark outline on transparent
- placeholder_tileset_64.png : 64x64 tileset with color-coded quadrants
"""
import zlib


def _png_chunk(chunk_type: bytes, data: bytes) -> bytes:
    chunk = chunk_type + data
    return (len(data).to_bytes(4, 'big') + chunk + zlib.crc32(chunk).to_bytes(4, 'big'))


def write_png(path: str, w: int, h: int, rgba_pixels: bytes) -> None:
    # rgba_pixels expected as w*h*4 bytes
    header = b"\x89PNG\r\n\x1a\n"
    ihdr = (w.to_bytes(4, 'big') + h.to_bytes(4, 'big') + b"\x08\x06\x00\x00\x00")
    data = b''
    # raw scanlines (filter 0 per scanline)
    stride = w * 4
    for y in range(h):
        offset = y * stride
        data += b'\x00' + rgba_pixels[offset:offset+stride]
    compressed = zlib.compress(data)
    with open(path, 'wb') as f:
        f.write(header)
        f.write(_png_chunk(b'IHDR', ihdr))
        f.write(_png_chunk(b'IDAT', compressed))
        f.write(_png_chunk(b'IEND', b''))


def make_ball_16() -> bytes:
    w = 16
    h = 16
    pixels = bytearray(w * h * 4)
    cx = w // 2
    cy = h // 2
    for y in range(h):
        for x in range(w):
            dx = x - cx
            dy = y - cy
            d2 = dx*dx + dy*dy
            idx = (y*w + x) * 4
            if d2 <= 6*6:
                # white ball with slight gray shading
                pixels[idx:idx+4] = bytes([250, 250, 250, 255])
            else:
                # transparent
                pixels[idx:idx+4] = bytes([0, 0, 0, 0])
    return bytes(pixels)


def make_tileset_64() -> bytes:
    w = 64
    h = 64
    pixels = bytearray(w * h * 4)
    # Quadrants: green fairway, darker rough, sand, water
    for y in range(h):
        for x in range(w):
            idx = (y*w + x) * 4
            if x < w//2 and y < h//2:
                # top-left: fairway green
                pixels[idx:idx+4] = bytes([34, 139, 34, 255])
            elif x >= w//2 and y < h//2:
                # top-right: rough (darker green)
                pixels[idx:idx+4] = bytes([20, 90, 20, 255])
            elif x < w//2 and y >= h//2:
                # bottom-left: sand
                pixels[idx:idx+4] = bytes([210, 180, 140, 255])
            else:
                # bottom-right: water
                pixels[idx:idx+4] = bytes([28, 107, 160, 255])
    return bytes(pixels)


def generate(out_sprite_path: str, out_tileset_path: str) -> None:
    ball = make_ball_16()
    tiles = make_tileset_64()
    write_png(out_sprite_path, 16, 16, ball)
    write_png(out_tileset_path, 64, 64, tiles)
