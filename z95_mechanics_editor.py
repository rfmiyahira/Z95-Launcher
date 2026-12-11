import os, json, glob
import customtkinter as ctk
from tkinter import messagebox

PRESET_DOS_1996 = {"move_speed": 0.72, "build_time": 1.45, "attack_speed": 0.85, "attack_missile_speed": 0.82, "agro_distance": 0.85}

ENTIDADES_PT = {
    "grunt": "Robo Grunt", "psycho": "Robo Psycho", "sniper": "Robo Sniper", "tough": "Robo Tough",
    "pyro": "Robo Pyro", "laser": "Robo Laser", "jeep": "Jipe", "light": "Tanque Leve",
    "medium": "Tanque Medio", "heavy": "Tanque Pesado", "apc": "Blindado APC",
    "missile_launcher": "Lanca-Misseis", "crane": "Guindaste", "gatling": "Canhao Gatling",
    "gun": "Canhao Gun", "howitzer": "Obus Howitzer", "missile_cannon": "Canhao de Misseis",
    "fort": "Forte Principal", "radar": "Radar", "robot": "Fabrica de Robos",
    "vehicle": "Fabrica de Veiculos", "repair": "Oficina de Reparos", "bridge": "Ponte", "global": "Regras Globais"
}

ATRIBUTOS_INFO = {
    "move_speed": ("Velocidade de Movimento", "Controla a rapidez com que a unidade se desloca pelo terreno.", 1, 120),
    "build_time": ("Tempo de Fabricacao (seg)", "Tempo base em segundos para produzir esta unidade ou estrutura.", 5, 600),
    "health": ("Pontos de Vida / Blindagem", "Resistencia total a danos antes de ser destruida.", 0.01, 50.0),
    "attack_damage": ("Dano por Disparo", "Quantidade de energia retirada do alvo a cada impacto.", 0.0001, 10.0),
    "attack_speed": ("Intervalo de Tiro (seg)", "Tempo de recarga entre disparos (menor = atira mais rapido).", 0.05, 15.0),
    "attack_radius": ("Alcance de Tiro (px)", "Distancia maxima em pixels para engajar inimigos.", 20, 800),
    "attack_missile_speed": ("Velocidade do Projetil", "Rapidez do missil ou tiro ate atingir o alvo.", 0, 1000),
    "attack_damage_radius": ("Raio de Explosao (Area)", "Alcance do dano em area ao redor do impacto.", 0, 300),
    "attack_damage_chance": ("Chance de Acerto (0-1)", "Probabilidade de o disparo acertar o alvo (0.0 a 1.0).", 0.05, 1.0),
    "attack_snipe_chance": ("Chance de Abater Piloto", "Probabilidade de matar o robo piloto sem destruir o veiculo.", 0.0, 1.0),
    "group_amount": ("Tamanho do Esquadrao", "Numero de robos gerados juntos por ciclo de producao.", 1, 10),
    "max_run_time": ("Autonomia / Tempo Maximo", "Tempo maximo de operacao ou duracao do efeito.", 1, 300),
    "agro_distance": ("Distancia de Alerta IA", "Distancia em que unidades reagem automaticamente a inimigos.", 10, 400),
}

def traduzir_chave(k):
    partes = k.split(".")
    ent = ENTIDADES_PT.get(partes[1] if len(partes) > 1 else "", partes[1] if len(partes) > 1 else k)
    atr = partes[-1]
    if atr in ATRIBUTOS_INFO:
        nome_a, desc, vmin, vmax = ATRIBUTOS_INFO[atr]
        return f"{ent} - {nome_a}", desc, vmin, vmax
    return f"{ent} - {atr.replace('_', ' ').title()}", f"Parametro interno do motor ({k}).", 0, 9999

def carregar_default_settings(game_dir):
    p = os.path.join(game_dir, "default_settings.txt")
    if not os.path.exists(p): return []
    return [(l.split("=", 1)[0].strip(), l.split("=", 1)[1].strip()) for l in open(p, encoding="ascii", errors="ignore") if "=" in l and not l.strip().startswith("#")]

def aplicar_preset_dos(base_itens):
    out = {}
    for k, v in base_itens:
        try:
            fv = float(v); is_int = ("." not in v); novo = fv
            for suf, mult in PRESET_DOS_1996.items():
                if k.endswith("." + suf) and fv > 0: novo = fv * mult; break
            out[k] = str(max(1, int(round(novo)))) if is_int else (f"{novo:.6f}".rstrip("0").rstrip(".") or "0")
        except Exception: out[k] = v
    return out

def abrir_editor_mecanicas(parent, game_dir, data_dir, on_save_cb=None):
    base_itens = carregar_default_settings(game_dir)
    if not base_itens: return
    cust_path = os.path.join(data_dir, "custom_mechanics.json")
    valores = dict(base_itens)
    if os.path.exists(cust_path):
        try: valores.update(json.load(open(cust_path, encoding="utf-8")))
        except Exception: pass

    top = ctk.CTkToplevel(parent); top.title("Z95 - Editor de Parametros"); top.geometry("820x610"); top.configure(fg_color="#0F1115"); top.transient(parent); top.grab_set()
    bar = ctk.CTkFrame(top, fg_color="transparent"); bar.pack(fill="x", padx=14, pady=(10, 4))
    cat_var, busca_var = ctk.StringVar(value="Robos"), ctk.StringVar(value="")
    estado = {"pag": 0, "itens_filtrados": []}
    entries, base_map = {}, dict(base_itens)

    sc = ctk.CTkScrollableFrame(top, fg_color="#14171D", height=400); sc.pack(fill="both", expand=True, padx=14, pady=4)
    lbl_desc = ctk.CTkLabel(top, text="Dica: Clique ou passe o mouse sobre um parametro para ver sua descricao completa, valores padrao e limites seguros.", font=("Bahnschrift", 12), text_color="#82E0AA", fg_color="#181C23", corner_radius=6, height=64, wraplength=760, justify="left", anchor="w", padx=12, pady=6)
    lbl_desc.pack(fill="x", padx=14, pady=(2, 4))

    def _coletar():
        for k, (ent, vmin, vmax, is_int) in entries.items():
            raw = ent.get().strip().replace(",", ".")
            try:
                val = max(vmin, min(vmax, float(raw)))
                valores[k] = str(int(round(val))) if is_int else (f"{val:.6f}".rstrip("0").rstrip(".") or "0")
            except Exception:
                pass

    def _render_pagina():
        for w in sc.winfo_children(): w.destroy()
        entries.clear()
        itens = estado["itens_filtrados"]
        por_pag = 22
        max_pag = max(0, (len(itens) - 1) // por_pag)
        estado["pag"] = max(0, min(max_pag, estado["pag"]))
        ini = estado["pag"] * por_pag
        lbl_pag.configure(text=f"Pagina {estado['pag']+1}/{max_pag+1} ({len(itens)} itens)")

        for k in itens[ini:ini + por_pag]:
            nome_amig, desc, vmin, vmax = traduzir_chave(k)
            is_int = ("." not in base_map[k])
            row = ctk.CTkFrame(sc, fg_color="#1C2129"); row.pack(fill="x", padx=4, pady=2)
            cv = valores.get(k, base_map[k]); mod = (cv != base_map[k])
            lbl_n = ctk.CTkLabel(row, text=nome_amig, width=330, anchor="w", font=("Bahnschrift", 12, "bold" if mod else "normal"), text_color="#F4D03F" if mod else "#EAECEE")
            lbl_n.pack(side="left", padx=8, pady=3)
            ctk.CTkLabel(row, text=f"Padrao: {base_map[k]}  |  Lim: {vmin}..{vmax}", width=235, anchor="w", font=("Consolas", 10), text_color="#85929E").pack(side="left")
            ent = ctk.CTkEntry(row, width=120, height=24, font=("Consolas", 12)); ent.insert(0, cv); ent.pack(side="right", padx=8, pady=2)
            entries[k] = (ent, vmin, vmax, is_int)
            info_txt = f"{nome_amig} ({k}): {desc} [Min: {vmin} | Max: {vmax}]"
            for wg in (row, lbl_n, ent):
                wg.bind("<Enter>", lambda e, t=info_txt: lbl_desc.configure(text=t), add="+")
                wg.bind("<FocusIn>", lambda e, t=info_txt: lbl_desc.configure(text=t), add="+")

    def _filtrar(*_):
        _coletar()
        cat, q = cat_var.get(), busca_var.get().strip().lower()
        res = []
        ROBOS_SET = {"grunt", "psycho", "sniper", "tough", "pyro", "laser"}
        VEIC_SET = {"jeep", "light", "medium", "heavy", "apc", "missile_launcher", "crane"}
        CAN_SET = {"gatling", "gun", "howitzer", "missile_cannon"}
        for k, _ in base_itens:
            parts = k.split(".")
            ent_k = parts[1] if len(parts) > 1 else ""
            if cat == "Global" and parts[0] != "global": continue
            if cat == "Robos" and ent_k not in ROBOS_SET: continue
            if cat == "Veiculos" and ent_k not in VEIC_SET: continue
            if cat == "Canhoes" and ent_k not in CAN_SET: continue
            if cat == "Predios" and parts[0] != "building": continue
            nome_a, _, _, _ = traduzir_chave(k)
            if q and q not in k.lower() and q not in nome_a.lower(): continue
            res.append(k)
        estado["itens_filtrados"] = res
        estado["pag"] = 0
        _render_pagina()

    for cn in ["Robos", "Veiculos", "Canhoes", "Predios", "Global", "Todos"]:
        ctk.CTkButton(bar, text=cn, width=72, height=26, command=lambda c=cn: (cat_var.set(c), _filtrar())).pack(side="left", padx=2)
    ctk.CTkEntry(bar, textvariable=busca_var, placeholder_text="Buscar nome...", width=180, height=26).pack(side="right")
    busca_var.trace_add("write", _filtrar)

    nav = ctk.CTkFrame(top, fg_color="transparent"); nav.pack(fill="x", padx=14, pady=2)
    ctk.CTkButton(nav, text="< Anterior", width=95, height=24, fg_color="#232832", command=lambda: (_coletar(), estado.update({"pag": estado["pag"] - 1}), _render_pagina())).pack(side="left")
    lbl_pag = ctk.CTkLabel(nav, text="Pagina 1/1", font=("Consolas", 11)); lbl_pag.pack(side="left", padx=12)
    ctk.CTkButton(nav, text="Proxima >", width=95, height=24, fg_color="#232832", command=lambda: (_coletar(), estado.update({"pag": estado["pag"] + 1}), _render_pagina())).pack(side="left")

    rod = ctk.CTkFrame(top, fg_color="transparent"); rod.pack(fill="x", padx=14, pady=8)
    def _preset_sdl12():
        valores.update(base_map)
        if "global.global.agro_distance" in valores: valores["global.global.agro_distance"] = "95"
        _render_pagina()
    ctk.CTkButton(rod, text="Preset MS-DOS 1996", width=155, command=lambda: (valores.update(aplicar_preset_dos(base_itens)), _render_pagina())).pack(side="left", padx=3)
    ctk.CTkButton(rod, text="Preset SDL 1.2 (Z95)", width=155, fg_color="#1F618D", command=_preset_sdl12).pack(side="left", padx=3)
    def _preset_sdl3():
        s3_cfg = glob.glob(r'E:\z_launcher_v105\source_cpp_sdl3\**\default_settings.txt', recursive=True)
        if s3_cfg: valores.update(dict(carregar_default_settings(os.path.dirname(s3_cfg[0]))))
        else: valores.update(base_map)
        _render_pagina()
    ctk.CTkButton(rod, text='Preset SDL3 Original', width=155, fg_color='#117864', command=_preset_sdl3).pack(side='left', padx=3)
    ctk.CTkButton(rod, text="Salvar Personalizado", width=165, fg_color="#9A7D0A", command=lambda: (_coletar(), json.dump(valores, open(cust_path, "w", encoding="utf-8"), indent=2), on_save_cb() if callable(on_save_cb) else None, top.destroy())).pack(side="right")
    _filtrar()
