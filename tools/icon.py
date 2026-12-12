"""Zeichnet die App-Symbole (icons/icon-180/192/512.png): weißes Haus mit €-Zeichen auf Rot."""
import os, cairocffi as cairo
R = (0xe3/255, 0x12/255, 0x0b/255)
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'icons')
for S in (180, 192, 512):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, S, S); c = cairo.Context(s); k = S / 180
    c.set_source_rgb(*R); c.rectangle(0, 0, S, S); c.fill(); c.set_source_rgb(1, 1, 1)
    pts = [(36, 92), (90, 44), (144, 92), (132, 92), (132, 146), (48, 146), (48, 92)]
    c.move_to(pts[0][0] * k, pts[0][1] * k); [c.line_to(x * k, y * k) for x, y in pts[1:]]; c.close_path(); c.fill()
    c.set_source_rgb(*R); c.select_font_face('DejaVu Sans', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); c.set_font_size(58 * k)
    xb, yb, w, h, _, _ = c.text_extents('€'); c.move_to(90 * k - w / 2 - xb, 120 * k - h / 2 - yb); c.show_text('€')
    s.write_to_png(os.path.join(OUT, 'icon-%d.png' % S))
