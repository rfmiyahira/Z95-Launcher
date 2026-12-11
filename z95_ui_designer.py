import os, sys, json, shutil, subprocess
import tkinter as tk
from PIL import Image, ImageTk

BASE_DIR = os.path.dirname(os.path.abspath(sys.executable)) if getattr(sys, "frozen", False) else os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BG_PATH = os.path.join(BASE_DIR, "img", "launcher_bg.png")
LAYOUT_JSON = os.path.join(BASE_DIR, "img", "ui_layout.json")
TH_DIR = os.path.join(BASE_DIR, "themes")
TH_CFG = os.path.join(TH_DIR, "themes_config.json")
os.makedirs(os.path.join(TH_DIR, "Default"), exist_ok=True)

def _listar_temas():
    return sorted([d for d in os.listdir(TH_DIR) if os.path.isdir(os.path.join(TH_DIR, d))]) or ["Default"]

def _tema_ativo():
    if os.path.exists(TH_CFG):
        try: return json.load(open(TH_CFG, encoding="utf-8")).get("active", "Default")
        except Exception: pass
    return "Default"

ELEMENTOS = {
    "btn_ui":          {"x": 974, "y": 596, "w": 34,  "h": 30, "txt": "UI", "cor": "#B7950B", "tipo": "btn", "z": 10, "alpha": 1.0},
    "btn_manual":      {"x": 934, "y": 596, "w": 34,  "h": 30, "txt": "MANUAL", "cor": "#1E3A8A", "tipo": "btn", "z": 10, "alpha": 1.0},
    "btn_expand_map":  {"x": 1018,"y": 75,  "w": 36,  "h": 20, "txt": "[ + ]", "cor": "#1F618D", "tipo": "btn", "z": 10, "alpha": 1.0},
    "cb_idioma":       {"x": 872, "y": 21,  "w": 178, "h": 24, "txt": "[IDIOMA]", "cor": "#1F618D", "tipo": "input", "z": 10, "alpha": 1.0},
    "rb_c":            {"x": 285, "y": 93,  "w": 190, "h": 24, "txt": "(o) CAMPANHA", "cor": "#B9770E", "tipo": "check", "z": 10, "alpha": 1.0},
    "rb_f":            {"x": 540, "y": 93,  "w": 190, "h": 24, "txt": "( ) ESCOLHER FASE", "cor": "#2C3E50", "tipo": "check", "z": 10, "alpha": 1.0},
    "lbl_s1":          {"x": 264, "y": 279, "w": 320, "h": 20, "txt": "1. CAMPANHA E MAPA", "cor": "#212F3D", "tipo": "label", "z": 10, "alpha": 1.0},
    "chk_livre":       {"x": 262, "y": 315, "w": 85,  "h": 22, "txt": "[x] Livre", "cor": "#283747", "tipo": "check", "z": 10, "alpha": 1.0},
    "lbl_mapa":        {"x": 356, "y": 315, "w": 46,  "h": 21, "txt": "Mapa:", "cor": "#34495E", "tipo": "label", "z": 10, "alpha": 1.0},
    "cb_mapas":        {"x": 402, "y": 313, "w": 346, "h": 24, "txt": "[Lista Mapas]", "cor": "#1B2631", "tipo": "input", "z": 10, "alpha": 1.0},
    "lbl_dif":         {"x": 266, "y": 342, "w": 56,  "h": 20, "txt": "Dif:", "cor": "#34495E", "tipo": "label", "z": 10, "alpha": 1.0},
    "cb_dif":          {"x": 328, "y": 342, "w": 172, "h": 24, "txt": "[Dificuldade]", "cor": "#1B2631", "tipo": "input", "z": 10, "alpha": 1.0},
    "btn_video":       {"x": 612, "y": 338, "w": 138, "h": 26, "txt": "ASSISTIR VIDEO", "cor": "#1976D2", "tipo": "btn", "z": 10, "alpha": 1.0},
    "lbl_s2":          {"x": 264, "y": 379, "w": 320, "h": 20, "txt": "2. EXERCITO E BOTS", "cor": "#212F3D", "tipo": "label", "z": 10, "alpha": 1.0},
    "lbl_exe":         {"x": 266, "y": 399, "w": 56,  "h": 20, "txt": "Cor:", "cor": "#34495E", "tipo": "label", "z": 10, "alpha": 1.0},
    "cb_cor":          {"x": 328, "y": 399, "w": 172, "h": 24, "txt": "[Cor]", "cor": "#922B21", "tipo": "input", "z": 10, "alpha": 1.0},
    "lbl_bot":         {"x": 266, "y": 432, "w": 56,  "h": 20, "txt": "Bots:", "cor": "#34495E", "tipo": "label", "z": 10, "alpha": 1.0},
    "cb_bots":         {"x": 328, "y": 432, "w": 172, "h": 24, "txt": "[Bots IA]", "cor": "#1B2631", "tipo": "input", "z": 10, "alpha": 1.0},
    "lbl_res":         {"x": 534, "y": 399, "w": 58,  "h": 20, "txt": "Resolucao:", "cor": "#34495E", "tipo": "label", "z": 10, "alpha": 1.0},
    "cb_res":          {"x": 594, "y": 399, "w": 156, "h": 24, "txt": "[Resolucao]", "cor": "#1B2631", "tipo": "input", "z": 10, "alpha": 1.0},
    "lbl_jog":         {"x": 544, "y": 432, "w": 48,  "h": 20, "txt": "Nome:", "cor": "#34495E", "tipo": "label", "z": 10, "alpha": 1.0},
    "ent_nome":        {"x": 594, "y": 432, "w": 156, "h": 24, "txt": "[Jogador]", "cor": "#1B2631", "tipo": "input", "z": 10, "alpha": 1.0},
    "lbl_s3":          {"x": 264, "y": 467, "w": 280, "h": 18, "txt": "3. EXIBICAO E VIDEOS", "cor": "#212F3D", "tipo": "label", "z": 10, "alpha": 1.0},
    "chk_win":         {"x": 264, "y": 487, "w": 140, "h": 20, "txt": "[ ] Janela", "cor": "#283747", "tipo": "check", "z": 10, "alpha": 1.0},
    "chk_nomusic":     {"x": 442, "y": 487, "w": 145, "h": 20, "txt": "[ ] Sem Musica", "cor": "#283747", "tipo": "check", "z": 10, "alpha": 1.0},
    "chk_videos":      {"x": 602, "y": 487, "w": 145, "h": 20, "txt": "[x] Videos", "cor": "#283747", "tipo": "check", "z": 10, "alpha": 1.0},
    "lbl_s4":          {"x": 264, "y": 517, "w": 320, "h": 18, "txt": "4. PERFORMANCE", "cor": "#212F3D", "tipo": "label", "z": 10, "alpha": 1.0},
    "chk_cursor":      {"x": 264, "y": 537, "w": 155, "h": 20, "txt": "[ ] Cursor", "cor": "#283747", "tipo": "check", "z": 10, "alpha": 1.0},
    "chk_noopengl":    {"x": 442, "y": 537, "w": 145, "h": 20, "txt": "[ ] Sem OpenGL", "cor": "#283747", "tipo": "check", "z": 10, "alpha": 1.0},
    "chk_nosound":     {"x": 602, "y": 537, "w": 145, "h": 20, "txt": "[ ] Sem Som", "cor": "#283747", "tipo": "check", "z": 10, "alpha": 1.0},
    "lbl_s5":          {"x": 264, "y": 567, "w": 320, "h": 18, "txt": "5. MODO PARTIDA", "cor": "#212F3D", "tipo": "label", "z": 10, "alpha": 1.0},
    "r_s":             {"x": 264, "y": 589, "w": 85,  "h": 22, "txt": "(o) Solo", "cor": "#283747", "tipo": "check", "z": 10, "alpha": 1.0},
    "r_h":             {"x": 378, "y": 589, "w": 95,  "h": 22, "txt": "( ) Host", "cor": "#283747", "tipo": "check", "z": 10, "alpha": 1.0},
    "r_j":             {"x": 490, "y": 589, "w": 95,  "h": 22, "txt": "( ) IP", "cor": "#283747", "tipo": "check", "z": 10, "alpha": 1.0},
    "ent_ip":          {"x": 596, "y": 588, "w": 116, "h": 22, "txt": "127.0.0.1", "cor": "#1B2631", "tipo": "input", "z": 10, "alpha": 1.0},
    "btn_cmd":         {"x": 720, "y": 588, "w": 36,  "h": 22, "txt": "...", "cor": "#34495E", "tipo": "btn", "z": 10, "alpha": 1.0},
    "btn_hist":        {"x": 36,  "y": 493, "w": 188, "h": 100,"txt": "HISTORICO / RECORDES", "cor": "#3A1C1A", "tipo": "btn", "z": 5, "alpha": 0.25},
    "mini_rk":         {"x": 105, "y": 520, "w": 50,  "h": 30, "txt": "[MINI EMBLEMA]", "cor": "#B7950B", "tipo": "panel", "z": 15, "alpha": 1.0},
    "lbl_relatorio":   {"x": 58,  "y": 500, "w": 144, "h": 84, "txt": "RECORDE / PATENTE", "cor": "#7D6608", "tipo": "label", "z": 12, "alpha": 1.0},
    "btn_rec_prev":    {"x": 38,  "y": 532, "w": 16,  "h": 22, "txt": "<", "cor": "#3A1C1A", "tipo": "btn", "z": 20, "alpha": 0.4},
    "btn_rec_next":    {"x": 206, "y": 532, "w": 16,  "h": 22, "txt": ">", "cor": "#3A1C1A", "tipo": "btn", "z": 20, "alpha": 0.4},
    "lbl_ajuda":       {"x": 254, "y": 618, "w": 500, "h": 22, "txt": "INFO / DICAS RODAPE", "cor": "#1E8449", "tipo": "label", "z": 10, "alpha": 1.0},
    "btn_rst":         {"x": 18,  "y": 645, "w": 216, "h": 48, "txt": "RESETAR PROGRESSO", "cor": "#922B21", "tipo": "btn", "z": 10, "alpha": 0.35},
    "btn_sair":        {"x": 256, "y": 645, "w": 182, "h": 48, "txt": "SAIR", "cor": "#2C3E50", "tipo": "btn", "z": 10, "alpha": 0.35},
    "btn_iniciar":     {"x": 454, "y": 645, "w": 292, "h": 48, "txt": "INICIAR", "cor": "#C0392B", "tipo": "btn", "z": 10, "alpha": 0.35},
    "lbl_tatico":      {"x": 808, "y": 76,  "w": 204, "h": 22, "txt": "MAPA TATICO", "cor": "#212F3D", "tipo": "label", "z": 10, "alpha": 1.0},
    "lbl_planeta_img": {"x": 808, "y": 104, "w": 248, "h": 290,"txt": "[MINIMAPA]", "cor": "#145A32", "tipo": "panel", "z": 10, "alpha": 1.0},
    "lbl_monitor_alvo":{"x": 808, "y": 396, "w": 245, "h": 18, "txt": "TELA: Monitor Ativo", "cor": "#1E8449", "tipo": "label", "z": 10, "alpha": 1.0},
    "lbl_rank_icon":   {"x": 808, "y": 446, "w": 78,  "h": 48, "txt": "[EMBLEMA PATENTE]", "cor": "#B7950B", "tipo": "panel", "z": 10, "alpha": 1.0},
    "lbl_missao_info": {"x": 876, "y": 444, "w": 172, "h": 95, "txt": "MISSAO / PLANETA / STATUS", "cor": "#1B2631", "tipo": "label", "z": 10, "alpha": 1.0},
        "lbl_motor": {"x": 524, "y": 383, "w": 54, "h": 20, "txt": "Motor:", "cor": "#F4D03F", "tipo": "label", "z": 10, "alpha": 1.0},
    "cb_engine": {"x": 582, "y": 383, "w": 157, "h": 22, "txt": "[Motor: SDL3]", "cor": "#1B2631", "tipo": "input", "z": 10, "alpha": 1.0},
    "cb_mec": {"x": 383, "y": 244, "w": 124, "h": 22, "txt": "[Mecanica]", "cor": "#1B2631", "tipo": "input", "z": 10, "alpha": 1.0},
    "btn_params": {"x": 512, "y": 243, "w": 64, "h": 24, "txt": "Params", "cor": "#B7950B", "tipo": "btn", "z": 10, "alpha": 1.0},
    "btn_genmap": {"x": 792, "y": 478, "w": 129, "h": 26, "txt": "+Mapa Skirmish", "cor": "#1E8449", "tipo": "btn", "z": 10, "alpha": 1.0},
    "btn_ed":          {"x": 804, "y": 598, "w": 80,  "h": 28, "txt": "Editor", "cor": "#1F618D", "tipo": "btn", "z": 10, "alpha": 1.0},
    "btn_lg":          {"x": 886, "y": 598, "w": 76,  "h": 28, "txt": "Ver Log", "cor": "#2C3E50", "tipo": "btn", "z": 10, "alpha": 1.0},
    "btn_sb":          {"x": 786, "y": 645, "w": 162, "h": 48, "txt": "SOBRE", "cor": "#212529", "tipo": "btn", "z": 10, "alpha": 0.35},
}
if os.path.exists(LAYOUT_JSON):
    try:
        salvo = json.load(open(LAYOUT_JSON, encoding="utf-8"))
        for k, v in salvo.items():
            if k in ELEMENTOS: ELEMENTOS[k].update(v)
            else:
                v.setdefault("tipo", "btn" if k.startswith("btn_") else ("label" if k.startswith("lbl_") else ("check" if k.startswith(("chk_", "rb_", "r_")) else "input")))
                v.setdefault("z", 10); v.setdefault("alpha", 1.0); ELEMENTOS[k] = v
    except Exception: pass

root = tk.Tk()
root.title("Z95 Editor Visual Pro - Temas, Camadas, Filtros & Transparencia")
root.geometry("1400x760"); root.resizable(True, True)
canvas = tk.Canvas(root, width=1080, height=720, highlightthickness=0); canvas.place(x=0, y=0)
bg_img = ImageTk.PhotoImage(Image.open(BG_PATH).resize((1080, 720), Image.Resampling.LANCZOS))
bg_canvas_item = canvas.create_image(0, 0, anchor="nw", image=bg_img)
painel = tk.Frame(root, bg="#16191E", width=315, height=760); painel.place(x=1085, y=0)
tk.Label(painel, text="INSPETOR VISUAL PRO", bg="#16191E", fg="#F5B041", font=("Arial", 11, "bold")).place(x=12, y=10)
lbl_sel = tk.Label(painel, text="Item: nenhum", bg="#16191E", fg="#ECF0F1", font=("Consolas", 9, "bold"), justify="left"); lbl_sel.place(x=12, y=34)
lbl_dim = tk.Label(painel, text="X:- Y:- W:- H:-\nCamada Z: - | Opacidade: -", bg="#16191E", fg="#82E0AA", font=("Consolas", 9), justify="left"); lbl_dim.place(x=12, y=54)
widgets, estado = {}, {"nome": None, "modo": "mover", "dx": 0, "dy": 0, "tema": _tema_ativo(), "zoom": 1.0, "filtro": "Todos"}

def _selecionar_item(n):
    if n not in widgets: return
    estado["nome"] = n; var_obj.set(n); w = widgets[n]; cfg = ELEMENTOS[n]
    for k, wid in widgets.items(): wid.config(highlightthickness=2 if k == n else 0, highlightbackground="#00FFFF")
    lbl_sel.config(text=f"Item: {n} [{cfg.get('tipo','btn')}]")
    lbl_dim.config(text=f"X:{w.winfo_x()} Y:{w.winfo_y()} W:{w.winfo_width()} H:{w.winfo_height()}\nCamada Z: {cfg.get('z',10)} | Opacidade: {int(cfg.get('alpha',1.0)*100)}%")

def _ordenar_camadas():
    for k in sorted(widgets.keys(), key=lambda x: ELEMENTOS[x].get("z", 10)):
        if widgets[k].winfo_ismapped(): widgets[k].lift()

def _subir_camada():
    n = estado["nome"]
    if n: ELEMENTOS[n]["z"] = ELEMENTOS[n].get("z", 10) + 1; _ordenar_camadas(); _selecionar_item(n)

def _descer_camada():
    n = estado["nome"]
    if n: ELEMENTOS[n]["z"] = max(1, ELEMENTOS[n].get("z", 10) - 1); _ordenar_camadas(); _selecionar_item(n)

def _ajustar_alpha(d):
    n = estado["nome"]
    if n: ELEMENTOS[n]["alpha"] = max(0.05, min(1.0, round(ELEMENTOS[n].get("alpha", 1.0) + d, 2))); _selecionar_item(n)

def _filtrar_objetos(filtro_sel=None):
    if filtro_sel: estado["filtro"] = filtro_sel
    alvo = {"Todos": None, "Botoes": "btn", "Labels": "label", "Check/Radio": "check", "Inputs": "input", "Paineis/Emblemas": "panel"}.get(estado["filtro"])
    z = estado["zoom"]; vis = []
    for k, w in widgets.items():
        cfg = ELEMENTOS[k]
        if alvo is None or cfg.get("tipo") == alvo:
            w.place(x=int(cfg["x"]*z), y=int(cfg["y"]*z), width=int(cfg["w"]*z), height=int(cfg["h"]*z)); vis.append(k)
        else: w.place_forget()
    _ordenar_camadas()
    om_obj["menu"].delete(0, "end")
    for k in sorted(vis): om_obj["menu"].add_command(label=k, command=lambda v=k: _selecionar_item(v))
    if vis: _selecionar_item(estado["nome"] if estado["nome"] in vis else vis[0])

def salvar(event=None):
    z = estado.get("zoom", 1.0); out = {}
    for k, w in widgets.items():
        cfg = ELEMENTOS[k]
        if w.winfo_ismapped(): cfg["x"], cfg["y"], cfg["w"], cfg["h"] = int(w.winfo_x()/z), int(w.winfo_y()/z), int(w.winfo_width()/z), int(w.winfo_height()/z)
        out[k] = {p: cfg.get(p) for p in ("x","y","w","h","txt","cor","tipo","z","alpha")}
    json.dump(out, open(LAYOUT_JSON, "w", encoding="utf-8"), indent=2)
    t_ly = os.path.join(TH_DIR, estado.get("tema", "Default"), "ui_layout.json")
    if os.path.isdir(os.path.dirname(t_ly)): json.dump(out, open(t_ly, "w", encoding="utf-8"), indent=2)
    lbl_status.config(text="Layout, camadas e transparencia salvos!", fg="#2ECC71")

def alterar_fundo():
    global bg_img
    from tkinter import filedialog
    arq = filedialog.askopenfilename(title="Selecionar Nova Imagem de Fundo", filetypes=[("Imagens", "*.png *.jpg *.jpeg *.bmp *.webp")])
    if not arq: return
    im_nova = Image.open(arq).convert("RGBA").resize((1080, 720), Image.Resampling.LANCZOS)
    im_nova.save(BG_PATH)
    t_bg = os.path.join(TH_DIR, estado.get("tema", "Default"), "launcher_bg.png")
    if os.path.isdir(os.path.dirname(t_bg)): im_nova.save(t_bg)
    bg_img = ImageTk.PhotoImage(im_nova.resize((int(1080*estado["zoom"]), int(720*estado["zoom"])), Image.Resampling.LANCZOS))
    canvas.itemconfigure(bg_canvas_item, image=bg_img)

def abrir_preview():
    salvar()
    subprocess.Popen([sys.executable] if getattr(sys, "frozen", False) else [sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), "z95_launcher.py")], cwd=BASE_DIR)

def ajustar_dim(dx, dy, dw, dh):
    n = estado["nome"]
    if not n or not widgets[n].winfo_ismapped(): return
    w = widgets[n]
    nx, ny = max(0, min(1070, w.winfo_x()+dx)), max(0, min(710, w.winfo_y()+dy))
    nw, nh = max(14, min(1080-nx, w.winfo_width()+dw)), max(14, min(720-ny, w.winfo_height()+dh))
    w.place(x=nx, y=ny, width=nw, height=nh); root.update_idletasks(); _selecionar_item(n)

tk.Label(painel, text="FILTRAR POR TIPO:", bg="#16191E", fg="#F5B041", font=("Arial", 8, "bold")).place(x=12, y=92)
var_filtro = tk.StringVar(value="Todos")
tk.OptionMenu(painel, var_filtro, "Todos", "Botoes", "Labels", "Check/Radio", "Inputs", "Paineis/Emblemas", command=_filtrar_objetos).place(x=12, y=110, width=290, height=25)
tk.Label(painel, text="SELECIONAR OBJETO:", bg="#16191E", fg="#F5B041", font=("Arial", 8, "bold")).place(x=12, y=140)
var_obj = tk.StringVar(value="btn_iniciar")
om_obj = tk.OptionMenu(painel, var_obj, *sorted(ELEMENTOS.keys()), command=_selecionar_item); om_obj.place(x=12, y=158, width=290, height=25)
tk.Button(painel, text="Subir Camada (+Z)", bg="#2E4053", fg="white", font=("Arial", 8, "bold"), command=_subir_camada).place(x=12, y=192, width=140, height=25)
tk.Button(painel, text="Descer Camada (-Z)", bg="#2E4053", fg="white", font=("Arial", 8, "bold"), command=_descer_camada).place(x=162, y=192, width=140, height=25)
tk.Button(painel, text="Transp. (-10%)", bg="#5B2C6F", fg="white", font=("Arial", 8, "bold"), command=lambda: _ajustar_alpha(-0.1)).place(x=12, y=224, width=140, height=25)
tk.Button(painel, text="Opacidade (+10%)", bg="#5B2C6F", fg="white", font=("Arial", 8, "bold"), command=lambda: _ajustar_alpha(0.1)).place(x=162, y=224, width=140, height=25)
tk.Button(painel, text="Larg -4", bg="#2C3E50", fg="white", command=lambda: ajustar_dim(0,0,-4,0)).place(x=12, y=258, width=68, height=24)
tk.Button(painel, text="Larg +4", bg="#2C3E50", fg="white", command=lambda: ajustar_dim(0,0,4,0)).place(x=84, y=258, width=68, height=24)
tk.Button(painel, text="Alt -2", bg="#2C3E50", fg="white", command=lambda: ajustar_dim(0,0,0,-2)).place(x=162, y=258, width=68, height=24)
tk.Button(painel, text="Alt +2", bg="#2C3E50", fg="white", command=lambda: ajustar_dim(0,0,0,2)).place(x=234, y=258, width=68, height=24)
tk.Button(painel, text="SALVAR TUDO (CTRL+S)", bg="#27AE60", fg="white", font=("Arial", 9, "bold"), command=salvar).place(x=12, y=294, width=290, height=34)
tk.Button(painel, text="ABRIR PREVIEW REAL", bg="#D35400", fg="white", font=("Arial", 9, "bold"), command=abrir_preview).place(x=12, y=334, width=290, height=34)
tk.Button(painel, text="ALTERAR FUNDO DO TEMA", bg="#2980B9", fg="white", font=("Arial", 9, "bold"), command=alterar_fundo).place(x=12, y=374, width=290, height=32)

def _aplicar_tema_ativo(nome_tema):
    tdir = os.path.join(TH_DIR, nome_tema); os.makedirs(tdir, exist_ok=True)
    bg_t, ly_t = os.path.join(tdir, "launcher_bg.png"), os.path.join(tdir, "ui_layout.json")
    if not os.path.exists(bg_t) and os.path.exists(BG_PATH): shutil.copy2(BG_PATH, bg_t)
    if not os.path.exists(ly_t) and os.path.exists(LAYOUT_JSON): shutil.copy2(LAYOUT_JSON, ly_t)
    if os.path.exists(bg_t):
        shutil.copy2(bg_t, BG_PATH); global bg_img
        bg_img = ImageTk.PhotoImage(Image.open(bg_t).resize((int(1080*estado["zoom"]), int(720*estado["zoom"])), Image.Resampling.LANCZOS))
        canvas.config(width=int(1080*estado["zoom"]), height=int(720*estado["zoom"])); canvas.itemconfigure(bg_canvas_item, image=bg_img)
    if os.path.exists(ly_t):
        shutil.copy2(ly_t, LAYOUT_JSON); ELEMENTOS.update(json.load(open(ly_t, encoding="utf-8"))); _filtrar_objetos()
    json.dump({"active": nome_tema}, open(TH_CFG, "w", encoding="utf-8"), indent=2); estado["tema"] = nome_tema
    lbl_status.config(text=f"Tema: {nome_tema} ({int(estado['zoom']*100)}%)", fg="#2ECC71")

def _novo_tema():
    from tkinter import simpledialog
    nm = simpledialog.askstring("Novo Tema", "Nome do novo tema:", parent=root)
    if not nm: return
    nm = "".join(c for c in nm if c.isalnum() or c in ("_", "-")).strip()
    if not nm: return
    salvar(); tdir = os.path.join(TH_DIR, nm); os.makedirs(tdir, exist_ok=True)
    shutil.copy2(BG_PATH, os.path.join(tdir, "launcher_bg.png")); shutil.copy2(LAYOUT_JSON, os.path.join(tdir, "ui_layout.json"))
    var_tema.set(nm); om_tema["menu"].add_command(label=nm, command=lambda v=nm: (var_tema.set(v), _aplicar_tema_ativo(v))); _aplicar_tema_ativo(nm)

def _set_zoom(nz): salvar(); estado["zoom"] = max(0.75, min(1.5, round(nz, 2))); _aplicar_tema_ativo(estado["tema"])

tk.Label(painel, text="TEMA VISUAL:", bg="#16191E", fg="#F5B041", font=("Arial", 8, "bold")).place(x=12, y=416)
var_tema = tk.StringVar(value=estado["tema"])
om_tema = tk.OptionMenu(painel, var_tema, *_listar_temas(), command=_aplicar_tema_ativo); om_tema.place(x=12, y=434, width=190, height=25)
tk.Button(painel, text="+ Novo", bg="#1E8449", fg="white", font=("Arial", 8, "bold"), command=_novo_tema).place(x=208, y=434, width=94, height=25)
tk.Button(painel, text="Zoom -", bg="#34495E", fg="white", command=lambda: _set_zoom(estado["zoom"]-0.1)).place(x=12, y=466, width=68, height=25)
tk.Button(painel, text="100%", bg="#34495E", fg="white", command=lambda: _set_zoom(1.0)).place(x=84, y=466, width=68, height=25)
tk.Button(painel, text="Zoom +", bg="#34495E", fg="white", command=lambda: _set_zoom(estado["zoom"]+0.1)).place(x=156, y=466, width=68, height=25)
tk.Button(painel, text="Max", bg="#8E44AD", fg="white", font=("Arial", 8, "bold"), command=lambda: root.state("normal" if root.state()=="zoomed" else "zoomed")).place(x=228, y=466, width=74, height=25)
lbl_status = tk.Label(painel, text="Pronto.", bg="#16191E", fg="#85C1E9", font=("Arial", 8, "bold"), wraplength=290); lbl_status.place(x=12, y=500)

_mini_rk_tk = None
rk_sample = os.path.join(BASE_DIR, "img", "ranks", "rank_warlord.png")
if os.path.exists(rk_sample): _mini_rk_tk = ImageTk.PhotoImage(Image.open(rk_sample).resize((50, 30), Image.Resampling.LANCZOS))

for nome, cfg in ELEMENTOS.items():
    if nome == "mini_rk" and _mini_rk_tk: lbl = tk.Label(root, image=_mini_rk_tk, bg="#181A1E", bd=1, relief="solid")
    else: lbl = tk.Label(root, text=cfg.get("txt", nome), bg=cfg.get("cor", "#2C3E50"), fg="white", font=("Arial", 8, "bold"), relief="ridge", bd=1)
    lbl.place(x=cfg["x"], y=cfg["y"], width=cfg["w"], height=cfg["h"])
    lbl.bind("<Motion>", lambda e, w=lbl: w.config(cursor="bottom_right_corner" if (e.x >= w.winfo_width()-8 or e.y >= w.winfo_height()-6) else "fleur"))
    def on_press(e, n=nome, w=lbl):
        _selecionar_item(n); estado["dx"] = e.x; estado["dy"] = e.y
        estado["modo"] = "resize" if (e.x >= w.winfo_width()-8 or e.y >= w.winfo_height()-6) else "mover"
    def on_drag(e, n=nome, w=lbl):
        if estado["modo"] == "resize": w.place(x=w.winfo_x(), y=w.winfo_y(), width=max(14, min(1080-w.winfo_x(), e.x)), height=max(14, min(720-w.winfo_y(), e.y)))
        else: w.place(x=max(0, min(1080-w.winfo_width(), w.winfo_x()+e.x-estado["dx"])), y=max(0, min(720-w.winfo_height(), w.winfo_y()+e.y-estado["dy"])), width=w.winfo_width(), height=w.winfo_height())
        _selecionar_item(n)
    lbl.bind("<ButtonPress-1>", on_press); lbl.bind("<B1-Motion>", on_drag); widgets[nome] = lbl

def on_key(e):
    shift = (e.state & 0x0001) != 0
    dx = -1 if e.keysym == "Left" else (1 if e.keysym == "Right" else 0)
    dy = -1 if e.keysym == "Up" else (1 if e.keysym == "Down" else 0)
    if dx or dy: ajustar_dim(0, 0, dx, dy) if shift else ajustar_dim(dx, dy, 0, 0)

_filtrar_objetos("Todos")
root.bind("<Key>", on_key); root.bind("<Control-s>", salvar); root.mainloop()
