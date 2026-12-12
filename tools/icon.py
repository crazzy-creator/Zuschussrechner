import cairocffi as cairo, math
S=180
s=cairo.ImageSurface(cairo.FORMAT_ARGB32,S,S); c=cairo.Context(s)
c.set_source_rgb(0xe3/255,0x12/255,0x0b/255); c.rectangle(0,0,S,S); c.fill()  # Hintergrund (iOS rundet selbst ab)
c.set_source_rgb(1,1,1)
# Haus
c.move_to(36,92); c.line_to(90,44); c.line_to(144,92); c.line_to(132,92); c.line_to(132,146); c.line_to(48,146); c.line_to(48,92); c.close_path(); c.fill()
# Euro-Zeichen im Haus
c.set_source_rgb(0xe3/255,0x12/255,0x0b/255)
c.select_font_face('DejaVu Sans', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); c.set_font_size(58)
xb,yb,w,h,_,_=c.text_extents('€'); c.move_to(90-w/2-xb, 120-h/2-yb); c.show_text('€')
s.write_to_png('/home/claude/out/icon180.png')
