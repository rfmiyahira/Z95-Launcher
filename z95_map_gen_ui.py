import os, glob, random, sys, subprocess
import tkinter as tk
import customtkinter as ctk
from tkinter import messagebox
from PIL import Image, ImageTk, ImageDraw
from z95_prefab_editor import abrir_editor_carimbos
from z95_map_gen import gerar_mapa_skirmish_avancado, listar_mapas_gerados, excluir_mapas_gerados
import z95_map_core as mc
from z95_map_core import ZodMap, render_map_pil

def abrir_modal_gerador(app):
    top = ctk.CTkToplevel(app); top.title("Z95 - Gerador, Preview Tatico & Mapas"); top.geometry("1180x630"); top.minsize(1000, 550); top.resizable(True, True); top.configure(fg_color="#0b111a"); top.lift(); top.focus_force(); top.grab_set()
    frm = ctk.CTkFrame(top, fg_color="#181c23", width=355); frm.pack(side="left", fill="y", padx=(12, 6), pady=12); frm.pack_propagate(False)
    frm_mid = ctk.CTkFrame(top, fg_color="#141820"); frm_mid.pack(side="left", fill="both", expand=True, padx=6, pady=12)
    frm_r = ctk.CTkFrame(top, fg_color="#181c23", width=258); frm_r.pack(side="right", fill="y", padx=(6, 12), pady=12); frm_r.pack_propagate(False)
    flora_labels = {0: "Incluir Cactos e Cabanas", 1: "Incluir Cristais e Cabanas", 2: "Incluir Pinheiros e Cabanas", 3: "Incluir Palmeiras e Cabanas", 4: "Incluir Postes e Ruinas"}
    def _ao_mudar_planeta(val):
        pid = int(val.split("-")[0]); chk_flora.configure(text=flora_labels.get(pid, "Incluir Vegetacao"))
    cb_pl = ctk.CTkOptionMenu(frm, values=["0 - Desert", "1 - Volcanic", "2 - Arctic", "3 - Jungle", "4 - City"], width=180, command=_ao_mudar_planeta)
    cb_en = ctk.CTkOptionMenu(frm, values=["1 Inimigo", "2 Inimigos", "3 Inimigos"], width=180)
    cb_sz = ctk.CTkOptionMenu(frm, values=["64x64", "80x100", "100x120", "128x128", "160x160", "200x200"], width=180); cb_sz.set("80x100")
    cb_tc = ctk.CTkOptionMenu(frm, values=["0", "1", "2", "3", "4", "5"], width=180); cb_tc.set("3")
    cb_vh = ctk.CTkOptionMenu(frm, values=["Auto", "0", "2", "4", "6", "8"], width=180); cb_vh.set("Auto")
    cb_gr = ctk.CTkOptionMenu(frm, values=["Auto", "0", "3", "6", "10"], width=180); cb_gr.set("Auto")
    cb_rd = ctk.CTkOptionMenu(frm, values=["1 - Normais", "0 - Nenhuma", "2 - Densas"], width=180); cb_rd.set("1 - Normais")
    cb_via = ctk.CTkOptionMenu(frm, values=["AUTO", "8", "QUADRADO", "CRUZ_ANEL", "A", "H", "E", "S", "U", "3", "NENHUMA"], width=180); cb_via.set("8")
    ent_sd = ctk.CTkEntry(frm, width=180); ent_sd.insert(0, str(random.randint(100000, 999999)))
    for ri, (lts, wo) in enumerate([("Planeta:", cb_pl), ("Inimigos:", cb_en), ("Tamanho:", cb_sz), ("Tech:", cb_tc), ("Veiculos Vazios:", cb_vh), ("Caixas Granada:", cb_gr), ("Rodovia:", cb_via), ("Seed:", ent_sd)]):
        ctk.CTkLabel(frm, text=lts, font=("Bahnschrift", 12, "bold")).grid(row=ri, column=0, sticky="w", padx=12, pady=3); wo.grid(row=ri, column=1, padx=8, pady=3)
    chk_flora = ctk.CTkCheckBox(frm, text=flora_labels[0], font=("Bahnschrift", 11, "bold")); chk_flora.select(); chk_flora.grid(row=9, column=0, columnspan=2, sticky="w", padx=12, pady=2)
    hdr_mid = ctk.CTkFrame(frm_mid, fg_color="transparent"); hdr_mid.pack(fill="x", padx=10, pady=(8, 2))
    ctk.CTkLabel(hdr_mid, text="MAPA TATICO (SCROLL = ZOOM | ARRASTAR = MOVER)", font=("Bahnschrift", 11, "bold"), text_color="#5dade2").pack(side="left")
    chk_zonas = ctk.CTkCheckBox(hdr_mid, text="Exibir Zonas (Setores)", font=("Bahnschrift", 11, "bold"), text_color="#f7dc6f", checkbox_width=18, checkbox_height=18); chk_zonas.pack(side="right")
    lbl_prev = ctk.CTkLabel(frm_mid, text="Clique em '1. Visualizar Seed Atual' ou em um mapa da lista", font=("Consolas", 11), text_color="#bcdc32"); lbl_prev.pack(pady=(0, 4))
    cnv = tk.Canvas(frm_mid, bg="#0b0d11", highlightthickness=1, highlightbackground="#2c3e50", cursor="fleur"); cnv.pack(fill="both", expand=True, padx=10, pady=(0, 10))
    estado = {"zm": None, "base_pil": None, "tk_img": None, "zoom": 1.0, "pan_x": 0.0, "pan_y": 0.0, "drag_x": 0, "drag_y": 0}
    def _redesenhar(ajustar=False):
        zm = estado["zm"]
        if zm is None or estado["base_pil"] is None: return
        cw, ch = max(480, cnv.winfo_width()), max(420, cnv.winfo_height())
        if ajustar:
            estado["zoom"] = min((cw - 16) / max(1, zm.width * 16), (ch - 16) / max(1, zm.height * 16), 1.5); estado["pan_x"], estado["pan_y"] = 0.0, 0.0
        img = estado["base_pil"].copy()
        if chk_zonas.get():
            ov = Image.new("RGBA", img.size, (0, 0, 0, 0)); dr = ImageDraw.Draw(ov)
            pal = [(52, 152, 219, 45), (46, 204, 113, 45), (241, 196, 15, 45), (155, 89, 182, 45), (230, 126, 34, 45), (26, 188, 156, 45)]
            for zi, z in enumerate(zm.zones):
                x0, y0, x1, y1 = z.x * 16, z.y * 16, (z.x + z.w) * 16, (z.y + z.h) * 16
                dr.rectangle([x0, y0, x1 - 1, y1 - 1], fill=pal[zi % len(pal)], outline=(247, 220, 111, 220), width=2)
            img = Image.alpha_composite(img.convert("RGBA"), ov).convert("RGB")
        nw, nh = max(16, int(img.width * estado["zoom"])), max(16, int(img.height * estado["zoom"]))
        estado["tk_img"] = ImageTk.PhotoImage(img.resize((nw, nh), Image.NEAREST))
        cnv.delete("all"); cnv.create_image(cw // 2 + int(estado["pan_x"]), ch // 2 + int(estado["pan_y"]), image=estado["tk_img"], anchor="center")
    chk_zonas.configure(command=lambda: _redesenhar(False))
    cnv.bind("<MouseWheel>", lambda e: (estado.update({"zoom": max(0.15, min(3.0, estado["zoom"] * (1.15 if e.delta > 0 else 0.87)))}), _redesenhar(False)))
    cnv.bind("<ButtonPress-1>", lambda e: estado.update({"drag_x": e.x, "drag_y": e.y}))
    cnv.bind("<B1-Motion>", lambda e: (estado.update({"pan_x": estado["pan_x"] + (e.x - estado["drag_x"]), "pan_y": estado["pan_y"] + (e.y - estado["drag_y"]), "drag_x": e.x, "drag_y": e.y}), _redesenhar(False)))
    def _mostrar_preview(zm, nome_arq):
        estado["zm"] = zm; estado["base_pil"] = render_map_pil(app.game_dir, os.path.join(app.game_dir, "maps", nome_arq))
        n_flags = sum(1 for o in zm.objects if o.otype == mc.OBJ_MAP_ITEM and o.oid == 0)
        lbl_prev.configure(text=f"PREVIEW: {nome_arq} ({zm.width}x{zm.height} | {len(zm.zones)} Zonas | {n_flags} Bandeiras)"); top.update_idletasks(); _redesenhar(True)
    ctk.CTkLabel(frm_r, text="MAPAS GERADOS (SKIRMISH)", font=("Bahnschrift", 12, "bold"), text_color="#f5b041").pack(pady=(10, 4))
    scr_list = ctk.CTkScrollableFrame(frm_r, fg_color="#10141c", width=230, height=455); scr_list.pack(fill="both", expand=True, padx=10, pady=4)
    checks_mapas = {}
    def _atualizar_lista():
        for w in scr_list.winfo_children(): w.destroy()
        checks_mapas.clear()
        for nm in listar_mapas_gerados(app.game_dir):
            row_f = ctk.CTkFrame(scr_list, fg_color="transparent"); row_f.pack(fill="x", pady=2)
            var = tk.BooleanVar(value=False); checks_mapas[nm] = var
            ctk.CTkCheckBox(row_f, text="", variable=var, width=22, checkbox_width=18, checkbox_height=18).pack(side="left", padx=(2, 4))
            ctk.CTkButton(row_f, text=nm, anchor="w", height=24, fg_color="#1d2430", hover_color="#2c3e50", font=("Consolas", 10), command=lambda f=nm: _abrir_existente(f)).pack(side="left", fill="x", expand=True)
    def _abrir_existente(nm):
        fp = os.path.join(app.game_dir, "maps", nm)
        if os.path.isfile(fp): _mostrar_preview(ZodMap.load(fp), nm)
    def _gerar_em_memoria():
        pid = int(cb_pl.get().split("-")[0]); en = int(cb_en.get().split()[0]); W, H = map(int, cb_sz.get().split("x"))
        tc = int(cb_tc.get()); vh = -1 if cb_vh.get() == "Auto" else int(cb_vh.get()); gr = -1 if cb_gr.get() == "Auto" else int(cb_gr.get())
        rd = int(cb_rd.get().split("-")[0]); sd = int(ent_sd.get() or "12345")
        return gerar_mapa_skirmish_avancado(app.game_dir, pid, W, H, en, tc, sd, False, cb_via.get() != "NENHUMA", bool(chk_flora.get()), vh, gr, rd, cb_via.get())
    def _visualizar_atual():
        zm = _gerar_em_memoria(); pnames = ["desert", "volcanic", "arctic", "jungle", "city"]
        _mostrar_preview(zm, f"skirmish_{zm.width}x{zm.height}_s{ent_sd.get()}.map"); _atualizar_lista()
    def _gerar_outro():
        ent_sd.delete(0, "end"); ent_sd.insert(0, str(random.randint(100000, 999999))); _visualizar_atual()
    def _salvar_e_carregar():
        zm = _gerar_em_memoria(); pnames = ["desert", "volcanic", "arctic", "jungle", "city"]
        nm = f"skirmish_{zm.width}x{zm.height}_s{ent_sd.get()}.map"; zm.save(os.path.join(app.game_dir, "maps", nm))
        _atualizar_lista()
        if hasattr(app, "_refresh_map_list"): app._refresh_map_list()
        if hasattr(app, "map_var"): app.map_var.set(nm)
        if hasattr(app, "_on_map_select"): app._on_map_select(nm)
        top.destroy()
    def _marcar_todos():
        alvo = not all(v.get() for v in checks_mapas.values())
        for v in checks_mapas.values(): v.set(alvo)
    def _excluir_selecionados():
        sels = [nm for nm, v in checks_mapas.items() if v.get()]
        if not sels: messagebox.showwarning("Aviso", "Marque ao menos um mapa gerado.", parent=top); return
        if messagebox.askyesno("Excluir Mapas", f"Excluir {len(sels)} mapa(s) skirmish selecionado(s)?", parent=top):
            excluir_mapas_gerados(app.game_dir, sels); _atualizar_lista()
            if hasattr(app, "_refresh_map_list"): app._refresh_map_list()
    ctk.CTkButton(frm, text="1. Visualizar Seed Atual", fg_color="#1f618d", hover_color="#2980b9", font=("Bahnschrift", 12, "bold"), command=_visualizar_atual).grid(row=11, column=0, columnspan=2, sticky="ew", padx=12, pady=(8, 3))
    ctk.CTkButton(frm, text="2. Gerar Outro Mapa (Nova Seed)", fg_color="#1e8449", hover_color="#27ae60", font=("Bahnschrift", 12, "bold"), command=_gerar_outro).grid(row=12, column=0, columnspan=2, sticky="ew", padx=12, pady=3)
    ctk.CTkButton(frm, text="3. Salvar e Carregar no Jogo", fg_color="#b7950b", hover_color="#d4ac0d", font=("Bahnschrift", 12, "bold"), command=_salvar_e_carregar).grid(row=13, column=0, columnspan=2, sticky="ew", padx=12, pady=(3, 10))
    ctk.CTkButton(frm_r, text="Marcar / Desmarcar Todos", fg_color="#283747", hover_color="#34495e", font=("Bahnschrift", 11, "bold"), command=_marcar_todos).pack(fill="x", padx=10, pady=(4, 3))
    ctk.CTkButton(frm_r, text="Excluir Selecionados", fg_color="#922b21", hover_color="#c0392b", font=("Bahnschrift", 11, "bold"), command=_excluir_selecionados).pack(fill="x", padx=10, pady=(0, 10))
    def _editar_no_editor():
        zm = estado.get("zm")
        if zm is None:
            zm = _gerar_em_memoria()
        nm = os.path.basename(zm.filepath) if getattr(zm, "filepath", None) else f"skirmish_{zm.width}x{zm.height}_s{ent_sd.get()}.map"
        fp = os.path.join(app.game_dir, "maps", nm)
        zm.save(fp)
        _atualizar_lista()
        ed_py = os.path.join(os.path.dirname(os.path.abspath(__file__)), "z95_map_editor.py")
        env_clean = os.environ.copy()
        env_clean.pop("SDL_WINDOWID", None)
        env_clean.pop("SDL_VIDEODRIVER", None)
        if hasattr(app, "_refresh_map_list"): app._refresh_map_list()
        if hasattr(app, "map_var"): app.map_var.set(nm)
        top.destroy()
        cmd_ed = [sys.executable, "--map-editor", fp, "--game-dir", app.game_dir] if getattr(sys, "frozen", False) else [sys.executable, ed_py, fp, "--game-dir", app.game_dir]
        subprocess.Popen(cmd_ed, env=env_clean, cwd=app.game_dir)

    ctk.CTkButton(frm, text="4. Editar Mapa no Map Editor", fg_color="#117864", hover_color="#16a085", font=("Bahnschrift", 12, "bold"), command=_editar_no_editor).grid(row=14, column=0, columnspan=2, sticky="ew", padx=12, pady=3)
    ctk.CTkButton(frm, text="Abrir Editor de Carimbos (Prefabs)", fg_color="#6c3483", hover_color="#8e44ad", font=("Bahnschrift", 12, "bold"), command=lambda: abrir_editor_carimbos(top, app.game_dir)).grid(row=15, column=0, columnspan=2, sticky="ew", padx=12, pady=(2, 10))
    _atualizar_lista(); top.after(120, _visualizar_atual)
