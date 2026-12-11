# -*- coding: utf-8 -*-
import tkinter as tk
from PIL import Image, ImageTk, ImageEnhance, ImageDraw

class CanvasTransparentLabel:
    def __init__(self, canvas, x, y, text="", font=("Bahnschrift", 11, "bold"), fill="#F4D03F", anchor="nw", width=340):
        self.c = canvas
        self.x, self.y, self.anchor, self.width = x, y, anchor, width
        self.sh = canvas.create_text(x + 1, y + 1, text=text, font=font, fill="#080A0C", anchor=anchor, width=width)
        self.id = canvas.create_text(x, y, text=text, font=font, fill=fill, anchor=anchor, width=width)

    def configure(self, **kw):
        if "text" in kw:
            self.c.itemconfigure(self.sh, text=kw["text"])
            self.c.itemconfigure(self.id, text=kw["text"])
        if "text_color" in kw:
            self.c.itemconfigure(self.id, fill=kw["text_color"])
        if "width" in kw:
            self.width = int(kw["width"])
            self.c.itemconfigure(self.sh, width=self.width)
            self.c.itemconfigure(self.id, width=self.width)

    def place(self, x=None, y=None, **kw):
        if x is not None: self.x = x
        if y is not None: self.y = y
        self.c.coords(self.sh, self.x + 1, self.y + 1)
        self.c.coords(self.id, self.x, self.y)
        if "width" in kw:
            self.width = int(kw["width"])
            self.c.itemconfigure(self.sh, width=self.width)
            self.c.itemconfigure(self.id, width=self.width)

class CanvasTransparentButton:
    """Botao 100% transparente que recorta a textura exata do fundo e ilumina ao passar o mouse."""
    def __init__(self, canvas, bg_pil, x, y, w, h, text="", font=("Bahnschrift", 13, "bold"),
                 fg="#F8F9F9", hover_border="#F4D03F", command=None, offset_x=0):
        self.c = canvas
        self.bg_pil = bg_pil
        self.x, self.y, self.w, self.h = x, y, w, h
        self.fg = fg
        self.hover_border = hover_border
        self.command = command
        self.offset_x = offset_x
        self.enabled = True
        self.tag = f"cbtn_{id(self)}"

        self._construir(text, font)

    def _construir(self, text, font):
        self.c.delete(self.tag)
        if getattr(self, "_is_metal", False):
            im_n, im_h = Image.new("RGB", (self.w, self.h), (34, 38, 45)), Image.new("RGB", (self.w, self.h), (56, 48, 30))
            for im_cur, hi, lo, mid in [(im_n, (124, 134, 148), (10, 12, 16), (42, 48, 56)), (im_h, (244, 208, 63), (18, 16, 12), (72, 60, 34))]:
                dr = ImageDraw.Draw(im_cur)
                dr.rectangle([2, 2, self.w - 3, self.h // 2], fill=mid)
                dr.rectangle([0, 0, self.w - 1, self.h - 1], outline=lo, width=1)
                dr.line([(1, 1), (self.w - 2, 1), (1, 1), (1, self.h - 2)], fill=hi, width=1)
                dr.line([(self.w - 2, 1), (self.w - 2, self.h - 2), (1, self.h - 2)], fill=lo, width=1)
                for rx, ry in [(3, 3), (self.w - 4, 3), (3, self.h - 4), (self.w - 4, self.h - 4)]: dr.point((rx, ry), fill=hi)
            self.img_norm, self.img_hov = ImageTk.PhotoImage(im_n), ImageTk.PhotoImage(im_h)
            self.img_id = self.c.create_image(self.x, self.y, anchor="nw", image=self.img_norm, tags=(self.tag,))
        elif self.bg_pil:
            crop = self.bg_pil.crop((self.x, self.y, self.x + self.w, self.y + self.h))
            crop_hov = ImageEnhance.Brightness(crop).enhance(1.32)
            self.img_norm = ImageTk.PhotoImage(crop)
            self.img_hov  = ImageTk.PhotoImage(crop_hov)
            self.img_id = self.c.create_image(self.x, self.y, anchor="nw", image=self.img_norm, tags=(self.tag,))
        else:
            self.img_id = self.c.create_rectangle(self.x, self.y, self.x + self.w, self.y + self.h, fill="#23272D", outline="", tags=(self.tag,))

        self.rect_id = self.c.create_rectangle(self.x + 1, self.y + 1, self.x + self.w - 1, self.y + self.h - 1, outline="", width=2, tags=(self.tag,))
        tx = self.x + (self.w // 2) + self.offset_x
        ty = self.y + (self.h // 2)
        self.sh_id = self.c.create_text(tx + 1, ty + 1, text=text, font=font, fill="#090B0E", anchor="center", tags=(self.tag,))
        self.tx_id = self.c.create_text(tx, ty, text=text, font=font, fill=self.fg, anchor="center", tags=(self.tag,))

        self.c.tag_bind(self.tag, "<Enter>", self._on_enter, add="+")
        self.c.tag_bind(self.tag, "<Leave>", self._on_leave, add="+")
        self.c.tag_bind(self.tag, "<Button-1>", self._on_click)

    def _on_enter(self, e):
        if not self.enabled: return
        self.c.config(cursor="hand2")
        if hasattr(self, "img_hov"): self.c.itemconfigure(self.img_id, image=self.img_hov)
        self.c.itemconfigure(self.rect_id, outline=self.hover_border)
        self.c.itemconfigure(self.tx_id, fill="#FFF3B0")

    def _on_leave(self, e):
        self.c.config(cursor="")
        if hasattr(self, "img_norm"): self.c.itemconfigure(self.img_id, image=self.img_norm)
        self.c.itemconfigure(self.rect_id, outline="")
        self.c.itemconfigure(self.tx_id, fill=self.fg if self.enabled else "#7F8C8D")

    def _on_click(self, e):
        if self.enabled and self.command:
            self.command()

    def configure(self, **kw):
        if "text" in kw:
            self.c.itemconfigure(self.sh_id, text=kw["text"])
            self.c.itemconfigure(self.tx_id, text=kw["text"])
        if "state" in kw:
            self.enabled = (kw["state"] != "disabled")
            self.c.itemconfigure(self.tx_id, fill=self.fg if self.enabled else "#7F8C8D")

    def bind(self, seq, func, add=None):
        self.c.tag_bind(self.tag, seq, func, add=add)

    def place(self, x=None, y=None, **kw):
        if x is not None: self.x = x
        if y is not None: self.y = y
        if "width" in kw: self.w = kw["width"]
        if "height" in kw: self.h = kw["height"]
        txt = self.c.itemcget(self.tx_id, "text")
        fnt = self.c.itemcget(self.tx_id, "font")
        self._construir(txt, fnt)
