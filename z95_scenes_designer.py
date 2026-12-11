import os, json, subprocess
import tkinter as tk
from PIL import Image, ImageTk

BASE_DIR = "E:/z_launcher_v105"
SC_JSON = os.path.join(BASE_DIR, "img", "scenes_layout.json")
PY312 = r"C:\Users\rfmiy\AppData\Local\Programs\Python\Python312\python.exe"
W, H = 800, 600

PERFIS = {
    "VITORIA": {
        "rect_tit": {"rx": 0.145, "ry": 0.038, "rw": 0.710, "rh": 0.110, "txt": "TITULO VITORIA", "cor": "#7D6608"},
        "rect_hdr": {"rx": 0.285, "ry": 0.624, "rw": 0.409, "rh": 0.048, "txt": "CABECALHO MISSAO", "cor": "#1F618D"},
        "rect_box": {"rx": 0.285, "ry": 0.676, "rw": 0.409, "rh": 0.156, "txt": "QUADRO ESTATISTICAS", "cor": "#1B2631"},
        "b1":       {"rx": 0.024, "ry": 0.852, "rw": 0.326, "rh": 0.048, "txt": "B1: PROXIMA FASE", "cor": "#145A32"},
        "b2":       {"rx": 0.368, "ry": 0.852, "rw": 0.326, "rh": 0.048, "txt": "B2: JOGAR NOVAMENTE", "cor": "#283747"},
        "b3":       {"rx": 0.024, "ry": 0.914, "rw": 0.326, "rh": 0.048, "txt": "B3: VOLTAR LAUNCHER", "cor": "#283747"},
        "b4":       {"rx": 0.368, "ry": 0.914, "rw": 0.326, "rh": 0.048, "txt": "B4: SAIR DO JOGO", "cor": "#78281F"},
    },
    "DERROTA": {
        "rect_tit": {"rx": 0.145, "ry": 0.038, "rw": 0.710, "rh": 0.110, "txt": "TITULO DERROTA", "cor": "#78281F"},
        "rect_hdr": {"rx": 0.285, "ry": 0.624, "rw": 0.409, "rh": 0.048, "txt": "CABECALHO MISSAO", "cor": "#1F618D"},
        "rect_box": {"rx": 0.285, "ry": 0.676, "rw": 0.409, "rh": 0.156, "txt": "QUADRO ESTATISTICAS", "cor": "#1B2631"},
        "b2":       {"rx": 0.368, "ry": 0.852, "rw": 0.326, "rh": 0.048, "txt": "B2: JOGAR NOVAMENTE", "cor": "#283747"},
        "b3":       {"rx": 0.024, "ry": 0.914, "rw": 0.326, "rh": 0.048, "txt": "B3: VOLTAR LAUNCHER", "cor": "#283747"},
        "b4":       {"rx": 0.368, "ry": 0.914, "rw": 0.326, "rh": 0.048, "txt": "B4: SAIR DO JOGO", "cor": "#78281F"},
    },
    "ABANDONADO": {
        "rect_tit": {"rx": 0.145, "ry": 0.038, "rw": 0.710, "rh": 0.110, "txt": "TITULO RECUO TATICO", "cor": "#9A7D0A"},
        "rect_hdr": {"rx": 0.285, "ry": 0.620, "rw": 0.409, "rh": 0.048, "txt": "CABECALHO MISSAO", "cor": "#1F618D"},
        "rect_box": {"rx": 0.285, "ry": 0.672, "rw": 0.409, "rh": 0.158, "txt": "QUADRO ESTATISTICAS", "cor": "#1B2631"},
        "b2":       {"rx": 0.268, "ry": 0.848, "rw": 0.224, "rh": 0.048, "txt": "B2: JOGAR NOVAMENTE", "cor": "#283747"},
        "b3":       {"rx": 0.028, "ry": 0.888, "rw": 0.224, "rh": 0.050, "txt": "B3: VOLTAR LAUNCHER", "cor": "#283747"},
        "b4":       {"rx": 0.268, "ry": 0.912, "rw": 0.224, "rh": 0.048, "txt": "B4: SAIR DO JOGO", "cor": "#78281F"},
    }
}

if os.path.exists(SC_JSON):
    try:
        with open(SC_JSON, "r", encoding="utf-8") as f:
            salvo = json.load(f)
        for p in ["VITORIA", "DERROTA", "ABANDONADO"]:
            if p in salvo and isinstance(salvo[p], dict):
                salvo[p].pop("rect_btn_bg", None)
                for k, v in salvo[p].items():
                    if k in PERFIS[p]:
                        PERFIS[p][k] = dict(v)
    except Exception:
        pass
root = tk.Tk()
root.title("Editor Visual Pos-Batalha (3 Telas 100% Independentes)")
root.geometry("1100x600"); root.resizable(False, False)

canvas = tk.Canvas(root, width=W, height=H, highlightthickness=0); canvas.place(x=0, y=0)
imgs_bg = {k: ImageTk.PhotoImage(Image.open(os.path.join(BASE_DIR, "img", fn)).resize((W, H), Image.Resampling.LANCZOS))
           for k, fn in [("VITORIA", "victory_bg.png"), ("DERROTA", "defeat_bg.png"), ("ABANDONADO", "retreat_bg.png")]}
bg_id = canvas.create_image(0, 0, anchor="nw", image=imgs_bg["VITORIA"])

painel = tk.Frame(root, bg="#16191E", width=300, height=600); painel.place(x=800, y=0)
tk.Label(painel, text="EDITOR POS-BATALHA", bg="#16191E", fg="#F5B041", font=("Arial", 12, "bold")).place(x=15, y=14)
lbl_sel = tk.Label(painel, text="Tela: VITORIA", bg="#16191E", fg="#ECF0F1", font=("Consolas", 10, "bold")); lbl_sel.place(x=15, y=44)
lbl_dim = tk.Label(painel, text="X: - | Y: -\nLargura: - | Altura: -", bg="#16191E", fg="#82E0AA", font=("Consolas", 10), justify="left"); lbl_dim.place(x=15, y=70)

widgets, st = {}, {"perfil": "VITORIA", "nome": None, "modo": "mover", "dx": 0, "dy": 0}
def salvar_perfil_atual():
    p = st["perfil"]
    for k, w in widgets.items():
        PERFIS[p][k] = {"rx": round(w.winfo_x()/W, 4), "ry": round(w.winfo_y()/H, 4), "rw": round(w.winfo_width()/W, 4), "rh": round(w.winfo_height()/H, 4), "txt": w.cget("text"), "cor": w.cget("bg")}
    with open(SC_JSON, "w", encoding="utf-8") as f: json.dump(PERFIS, f, indent=2)
    lbl_st.config(text=f"Salvo apenas na tela [{p}]!", fg="#2ECC71")

def upd_info():
    n = st["nome"]
    if not n or n not in widgets: return
    w = widgets[n]
    lbl_sel.config(text=f"[{st['perfil']}] {n}")
    lbl_dim.config(text=f"X: {w.winfo_x()} | Y: {w.winfo_y()}\nLargura: {w.winfo_width()} | Altura: {w.winfo_height()}")

def carregar_perfil(modo_tela):
    if widgets: salvar_perfil_atual()
    for w in widgets.values(): w.destroy()
    widgets.clear()
    canvas.itemconfigure(bg_id, image=imgs_bg[modo_tela])
    st["perfil"] = modo_tela; st["nome"] = None
    lbl_sel.config(text=f"Editando: {modo_tela}")
    for nome, cfg in PERFIS[modo_tela].items():
        lbl = tk.Label(root, text=cfg["txt"], bg=cfg["cor"], fg="white", font=("Arial", 8, "bold"), relief="ridge", bd=2)
        lbl.place(x=int(W*cfg["rx"]), y=int(H*cfg["ry"]), width=int(W*cfg["rw"]), height=int(H*cfg["rh"]))
        lbl.bind("<Motion>", lambda e, w=lbl: w.config(cursor="bottom_right_corner" if (e.x >= w.winfo_width()-10 or e.y >= w.winfo_height()-8) else "fleur"))
        def on_p(e, n=nome, w=lbl):
            st["nome"] = n; st["dx"] = e.x; st["dy"] = e.y
            st["modo"] = "resize" if (e.x >= w.winfo_width()-10 or e.y >= w.winfo_height()-8) else "mover"; upd_info()
        def on_d(e, n=nome, w=lbl):
            if st["modo"] == "resize": w.place(x=w.winfo_x(), y=w.winfo_y(), width=max(20, min(W-w.winfo_x(), e.x)), height=max(16, min(H-w.winfo_y(), e.y)))
            else: w.place(x=max(0, min(W-w.winfo_width(), w.winfo_x()+e.x-st["dx"])), y=max(0, min(H-w.winfo_height(), w.winfo_y()+e.y-st["dy"])), width=w.winfo_width(), height=w.winfo_height())
            upd_info()
        lbl.bind("<ButtonPress-1>", on_p); lbl.bind("<B1-Motion>", on_d); widgets[nome] = lbl

def adj(dx, dy, dw, dh):
    n = st["nome"]
    if not n or n not in widgets: return
    w = widgets[n]
    nx, ny = max(0, min(W-10, w.winfo_x()+dx)), max(0, min(H-10, w.winfo_y()+dy))
    nw, nh = max(20, min(W-nx, w.winfo_width()+dw)), max(16, min(H-ny, w.winfo_height()+dh))
    w.place(x=nx, y=ny, width=nw, height=nh); root.update_idletasks(); upd_info()

def testar_cenas():
    salvar_perfil_atual()
    cmd = "import sys; sys.path.insert(0, 'E:/z'); import z95_openz_scenes as s; ui={'titulo':'MISSAO CUMPRIDA - VITORIA!','time_lbl':'TEMPO:','new_rec_lbl':'NOVO RECORDE!','pat_lbl':'PATENTE:','built_lbl':'UNIDADES CONSTRUIDAS:','lost_lbl':'UNIDADES PERDIDAS:','btn_next':'PROXIMA FASE >>','btn_retry':'JOGAR NOVAMENTE','btn_menu':'VOLTAR AO LAUNCHER','btn_quit':'SAIR DO JOGO'}; s.exibir_cena_pos_batalha('E:/z_launcher_v105', False, 'VITORIA', 'red', 'L01: Virgin Soldiers', '01:42', 'WARLORD', True, ui, construidas=18, perdidas=6); ui['titulo']='MISSAO FRACASSADA - DERROTA'; s.exibir_cena_pos_batalha('E:/z_launcher_v105', False, 'DERROTA', 'red', 'L05: Hot Nuts', '02:15', 'NONE', False, ui, construidas=9, perdidas=14); ui['titulo']='RECUO TATICO - ABANDONADO'; s.exibir_cena_pos_batalha('E:/z_launcher_v105', False, 'ABANDONADO', 'red', 'L08: Molten Kombat', '00:54', 'NONE', False, ui)"
    subprocess.Popen([PY312, "-c", cmd])

tk.Button(painel, text="Vitoria", bg="#1E8449", fg="white", font=("Arial", 9, "bold"), command=lambda: carregar_perfil("VITORIA")).place(x=15, y=130, width=85, height=28)
tk.Button(painel, text="Derrota", bg="#922B21", fg="white", font=("Arial", 9, "bold"), command=lambda: carregar_perfil("DERROTA")).place(x=107, y=130, width=85, height=28)
tk.Button(painel, text="Recuo Tatico", bg="#9A7D0A", fg="white", font=("Arial", 9, "bold"), command=lambda: carregar_perfil("ABANDONADO")).place(x=199, y=130, width=85, height=28)
tk.Button(painel, text="Largura -4px", bg="#2C3E50", fg="white", command=lambda: adj(0,0,-4,0)).place(x=15, y=180, width=130, height=28)
tk.Button(painel, text="Largura +4px", bg="#2C3E50", fg="white", command=lambda: adj(0,0,4,0)).place(x=155, y=180, width=130, height=28)
tk.Button(painel, text="Altura -2px", bg="#2C3E50", fg="white", command=lambda: adj(0,0,0,-2)).place(x=15, y=215, width=130, height=28)
tk.Button(painel, text="Altura +2px", bg="#2C3E50", fg="white", command=lambda: adj(0,0,0,2)).place(x=155, y=215, width=130, height=28)
tk.Button(painel, text="SALVAR TUDO (CTRL+S)", bg="#27AE60", fg="white", font=("Arial", 9, "bold"), command=salvar_perfil_atual).place(x=15, y=270, width=270, height=38)
tk.Button(painel, text="TESTAR AS 3 TELAS REAIS AGORA", bg="#D35400", fg="white", font=("Arial", 10, "bold"), command=testar_cenas).place(x=15, y=320, width=270, height=44)
lbl_st = tk.Label(painel, text="Cada tela salva suas proprias posicoes independentemente.", bg="#16191E", fg="#85C1E9", font=("Arial", 9, "bold"), wraplength=270); lbl_st.place(x=15, y=380)

carregar_perfil("VITORIA")
root.bind("<Key>", lambda e: adj(0, 0, -1 if e.keysym=="Left" else (1 if e.keysym=="Right" else 0), -1 if e.keysym=="Up" else (1 if e.keysym=="Down" else 0)) if (e.state & 1) else adj(-1 if e.keysym=="Left" else (1 if e.keysym=="Right" else 0), -1 if e.keysym=="Up" else (1 if e.keysym=="Down" else 0), 0, 0))
root.bind("<Control-s>", lambda e: salvar_perfil_atual()); root.mainloop()
