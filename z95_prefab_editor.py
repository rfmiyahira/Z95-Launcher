import os, json, glob, tempfile
from collections import Counter
import tkinter as tk
import customtkinter as ctk
from tkinter import messagebox
from PIL import Image, ImageTk
import z95_map_core as mc
from z95_map_core import ZodMap, render_map_pil

PREFAB_JSON = "prefabs_terrain.json"
CATEGORIAS = ["Falesia Pequena", "Falesia / Cordilheira", "Lago Completo", "Rio", "Rio com Ponte", "Detalhe / Ruina"]
PLANETAS = ["0 - Desert", "1 - Volcanic", "2 - Arctic", "3 - Jungle", "4 - City"]

def carregar_prefabs(game_dir):
    fp = os.path.join(game_dir, PREFAB_JSON)
    if os.path.exists(fp):
        try: return json.load(open(fp, "r", encoding="utf-8"))
        except Exception: pass
    return []

def salvar_prefabs(game_dir, lista):
    fp = os.path.join(game_dir, PREFAB_JSON)
    json.dump(lista, open(fp, "w", encoding="utf-8"), indent=2, ensure_ascii=False)

def abrir_editor_carimbos(parent, game_dir):
    top = ctk.CTkToplevel(parent); top.title("Z95 - Editor Visual de Carimbos (Prefabs de Terreno)"); top.geometry("1260x680"); top.configure(fg_color="#0b111a"); top.lift(); top.focus_force(); top.grab_set()
    frm_l = ctk.CTkFrame(top, fg_color="#181c23", width=315); frm_l.pack(side="left", fill="y", padx=(12, 6), pady=12); frm_l.pack_propagate(False)
    frm_m = ctk.CTkFrame(top, fg_color="#141820"); frm_m.pack(side="left", fill="both", expand=True, padx=6, pady=12)
    frm_r = ctk.CTkFrame(top, fg_color="#181c23", width=270); frm_r.pack(side="right", fill="y", padx=(6, 12), pady=12); frm_r.pack_propagate(False)
    mapas = sorted([os.path.basename(p) for p in glob.glob(os.path.join(game_dir, "maps", "*.map")) if not os.path.basename(p).startswith("skirmish_")])
    st = {"zm": None, "pil_full": None, "pil_clean": None, "tk": None, "zoom": 1.0, "pan_x": 0.0, "pan_y": 0.0, "pdrag": None, "sel": None, "drag": False}
    ctk.CTkLabel(frm_l, text="1. MAPA OFICIAL FONTE", font=("Bahnschrift", 12, "bold"), text_color="#5dade2").pack(pady=(10, 4))
    cb_mapa = ctk.CTkOptionMenu(frm_l, values=mapas or ["p02_bb_orig01.map"], width=285); cb_mapa.pack(padx=12, pady=4)
    lbl_info = ctk.CTkLabel(frm_l, text="Planeta: - | Tamanho: -", font=("Consolas", 11), text_color="#bcdc32"); lbl_info.pack(pady=4)
    chk_objs = ctk.CTkCheckBox(frm_l, text="Exibir Estruturas e Unidades no Mapa", font=("Bahnschrift", 11, "bold"), text_color="#f7dc6f"); chk_objs.pack(anchor="w", padx=14, pady=4)
    ctk.CTkLabel(frm_l, text="2. DADOS DO CARIMBO", font=("Bahnschrift", 12, "bold"), text_color="#f5b041").pack(pady=(10, 4))
    cb_cat = ctk.CTkOptionMenu(frm_l, values=CATEGORIAS, width=285); cb_cat.pack(padx=12, pady=4)
    ent_nome = ctk.CTkEntry(frm_l, width=285, placeholder_text="Nome (ex: Falesia Centro 01)"); ent_nome.pack(padx=12, pady=4)
    chk_transp = ctk.CTkCheckBox(frm_l, text="Ignorar chao base (recorte organico)", font=("Bahnschrift", 11, "bold")); chk_transp.select(); chk_transp.pack(anchor="w", padx=14, pady=5)
    lbl_sel = ctk.CTkLabel(frm_l, text="Selecao: Arraste Esq. | Mover: Dir.\nTeclado: Setas=Move | Shift+Setas=Tamanho", font=("Consolas", 10), text_color="#85c1e9", justify="left"); lbl_sel.pack(pady=6)
    hdr = ctk.CTkFrame(frm_m, fg_color="transparent"); hdr.pack(fill="x", padx=10, pady=(8, 2))
    ctk.CTkLabel(hdr, text="ESQ: SELECIONAR | DIR/RODA: ARRASTAR MAPA | SHIFT+SETAS: AJUSTE 1 TILE", font=("Bahnschrift", 10, "bold"), text_color="#5dade2").pack(side="left")
    cnv = tk.Canvas(frm_m, bg="#0b0d11", highlightthickness=1, highlightbackground="#2c3e50", cursor="crosshair"); cnv.pack(fill="both", expand=True, padx=10, pady=(0, 10))
    def _atualizar_lbl_sel():
        if not st["sel"]: return
        x0, y0, x1, y1 = st["sel"]
        lbl_sel.configure(text=f"Pos: ({x0},{y0}) -> ({x1},{y1}) | {x1-x0+1}x{y1-y0+1} tiles\nSetas: Move | Shift+Setas: Redimensiona")
    def _redesenhar():
        img = st["pil_full"] if chk_objs.get() else st["pil_clean"]
        if img is None: return
        nw, nh = max(32, int(img.width * st["zoom"])), max(32, int(img.height * st["zoom"]))
        st["tk"] = ImageTk.PhotoImage(img.resize((nw, nh), Image.NEAREST))
        ox, oy = int(st["pan_x"]), int(st["pan_y"])
        cnv.delete("all"); cnv.create_image(ox, oy, image=st["tk"], anchor="nw")
        if st["sel"]:
            x0, y0, x1, y1 = st["sel"]; ts = 16 * st["zoom"]
            cnv.create_rectangle(ox + x0 * ts, oy + y0 * ts, ox + (x1 + 1) * ts, oy + (y1 + 1) * ts, outline="#ff3b30", width=2)
            cnv.create_rectangle(ox + x0 * ts + 1, oy + y0 * ts + 1, ox + (x1 + 1) * ts - 1, oy + (y1 + 1) * ts - 1, outline="#f7dc6f", width=1)
    chk_objs.configure(command=_redesenhar)
    def _set_zoom(fator, reset=False):
        if not st["zm"]: return
        if reset:
            cw, ch = max(480, cnv.winfo_width()), max(420, cnv.winfo_height())
            st["zoom"] = min(cw / (st["zm"].width * 16), ch / (st["zm"].height * 16), 1.5); st["pan_x"], st["pan_y"] = 0.0, 0.0
        else:
            st["zoom"] = max(0.35, min(4.0, st["zoom"] * fator))
        _redesenhar()
    for txt_z, cmd_z in [("100%", lambda: _set_zoom(1.0, True)), ("Zoom -", lambda: _set_zoom(0.8)), ("Zoom +", lambda: _set_zoom(1.25))]:
        ctk.CTkButton(hdr, text=txt_z, width=62, height=22, fg_color="#283747", hover_color="#34495e", font=("Bahnschrift", 10, "bold"), command=cmd_z).pack(side="right", padx=2)
    def _abrir_mapa(nm):
        fp = os.path.join(game_dir, "maps", nm)
        if not os.path.isfile(fp): return
        zm = ZodMap.load(fp); st["zm"] = zm; st["pil_full"] = render_map_pil(game_dir, fp)
        zm_clean = ZodMap.load(fp); zm_clean.objects = []
        tmp_f = os.path.join(tempfile.gettempdir(), "_z95_clean_prev.map"); zm_clean.save(tmp_f)
        st["pil_clean"] = render_map_pil(game_dir, tmp_f); st["sel"] = None
        top.update_idletasks(); _set_zoom(1.0, True)
        lbl_info.configure(text=f"Planeta: {PLANETAS[zm.planet_id]} | {zm.width}x{zm.height}")
    cb_mapa.configure(command=_abrir_mapa)
    def _px_to_tile(ex, ey):
        zm = st["zm"]; ts = 16 * st["zoom"]
        return max(0, min(zm.width - 1, int((ex - st["pan_x"]) // ts))), max(0, min(zm.height - 1, int((ey - st["pan_y"]) // ts)))
    cnv.bind("<ButtonPress-1>", lambda e: (st.update({"sel": [*_px_to_tile(e.x, e.y), *_px_to_tile(e.x, e.y)], "drag": True}) if st["zm"] else None, _redesenhar()))
    def _on_move1(e):
        if not st["drag"] or not st["zm"]: return
        tx, ty = _px_to_tile(e.x, e.y); st["sel"][2], st["sel"][3] = tx, ty; _atualizar_lbl_sel(); _redesenhar()
    def _on_up1(e):
        if not st["drag"]: return
        st["drag"] = False; x0, x1 = sorted((st["sel"][0], st["sel"][2])); y0, y1 = sorted((st["sel"][1], st["sel"][3])); st["sel"] = [x0, y0, x1, y1]; _atualizar_lbl_sel(); _redesenhar()
    cnv.bind("<B1-Motion>", _on_move1); cnv.bind("<ButtonRelease-1>", _on_up1)
    cnv.bind("<ButtonPress-3>", lambda e: st.update({"pdrag": (e.x, e.y)})); cnv.bind("<ButtonPress-2>", lambda e: st.update({"pdrag": (e.x, e.y)}))
    def _on_pan(e):
        if not st["pdrag"]: return
        st["pan_x"] += e.x - st["pdrag"][0]; st["pan_y"] += e.y - st["pdrag"][1]; st["pdrag"] = (e.x, e.y); _redesenhar()
    cnv.bind("<B3-Motion>", _on_pan); cnv.bind("<B2-Motion>", _on_pan)
    cnv.bind("<MouseWheel>", lambda e: _set_zoom(1.18 if e.delta > 0 else 0.85))
    def _on_key(e):
        if not st["sel"] or not st["zm"] or isinstance(top.focus_get(), (tk.Entry, ctk.CTkEntry)): return
        W, H = st["zm"].width, st["zm"].height; x0, y0, x1, y1 = st["sel"]; sh = bool(e.state & 0x0001)
        if e.keysym == "Right":
            if sh: x1 = min(W - 1, x1 + 1)
            elif x1 + 1 < W: x0 += 1; x1 += 1
        elif e.keysym == "Left":
            if sh: x1 = max(x0, x1 - 1)
            elif x0 - 1 >= 0: x0 -= 1; x1 -= 1
        elif e.keysym == "Down":
            if sh: y1 = min(H - 1, y1 + 1)
            elif y1 + 1 < H: y0 += 1; y1 += 1
        elif e.keysym == "Up":
            if sh: y1 = max(y0, y1 - 1)
            elif y0 - 1 >= 0: y0 -= 1; y1 -= 1
        else: return
        st["sel"] = [x0, y0, x1, y1]; _atualizar_lbl_sel(); _redesenhar()
    top.bind("<KeyPress>", _on_key)
    ctk.CTkLabel(frm_r, text="CARIMBOS SALVOS", font=("Bahnschrift", 12, "bold"), text_color="#f5b041").pack(pady=(10, 4))
    scr = ctk.CTkScrollableFrame(frm_r, fg_color="#10141c", width=240, height=500); scr.pack(fill="both", expand=True, padx=10, pady=4)
    def _atualizar_lista():
        for w in scr.winfo_children(): w.destroy()
        for idx_p, pf in enumerate(carregar_prefabs(game_dir)):
            rf = ctk.CTkFrame(scr, fg_color="#1d2430"); rf.pack(fill="x", pady=2)
            ctk.CTkLabel(rf, text=f"[P{pf['planet_id']}] {pf['nome']} ({pf['w']}x{pf['h']})", font=("Consolas", 10), anchor="w").pack(side="left", padx=6, fill="x", expand=True)
            ctk.CTkButton(rf, text="X", width=24, height=22, fg_color="#922b21", hover_color="#c0392b", command=lambda i=idx_p: _excluir_pf(i)).pack(side="right", padx=3, pady=2)
    def _excluir_pf(i):
        lst = carregar_prefabs(game_dir)
        if 0 <= i < len(lst): lst.pop(i); salvar_prefabs(game_dir, lst); _atualizar_lista()
    def _salvar_carimbo():
        zm = st["zm"]
        if not zm or not st["sel"]: messagebox.showwarning("Aviso", "Selecione os tiles no mapa primeiro.", parent=top); return
        x0, y0, x1, y1 = st["sel"]; w, h = x1 - x0 + 1, y1 - y0 + 1
        bg_common = Counter(zm.tiles).most_common(1)[0][0]
        cells = [[dx, dy, int(zm.tiles[(y0 + dy) * zm.width + (x0 + dx)])] for dy in range(h) for dx in range(w) if not (chk_transp.get() and int(zm.tiles[(y0 + dy) * zm.width + (x0 + dx)]) == bg_common)]
        lst = carregar_prefabs(game_dir); nome = ent_nome.get().strip() or f"{cb_cat.get()} {len(lst)+1}"
        lst.append({"nome": nome, "categoria": cb_cat.get(), "planet_id": int(zm.planet_id), "origem": cb_mapa.get(), "w": w, "h": h, "cells": cells, "objs": []})
        salvar_prefabs(game_dir, lst); ent_nome.delete(0, "end"); _atualizar_lista()
        messagebox.showinfo("Salvo", f"Carimbo '{nome}' ({w}x{h}) salvo em {PREFAB_JSON}!", parent=top)
    ctk.CTkButton(frm_l, text="Salvar Selecao como Carimbo", fg_color="#1e8449", hover_color="#27ae60", font=("Bahnschrift", 12, "bold"), command=_salvar_carimbo).pack(fill="x", padx=12, pady=12)
    _atualizar_lista(); top.after(150, lambda: _abrir_mapa(cb_mapa.get()))
