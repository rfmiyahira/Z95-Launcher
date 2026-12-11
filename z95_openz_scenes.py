# -*- coding: utf-8 -*-
import os, json, math, time, random
import pygame

def _fonte_militar(tamanho):
    if not pygame.get_init(): pygame.init()
    if not pygame.font.get_init(): pygame.font.init()
    if not pygame.get_init(): pygame.init()
    if not pygame.font.get_init(): pygame.font.init()
    if not pygame.get_init(): pygame.init()
    if not pygame.font.get_init(): pygame.font.init()
    if not pygame.get_init(): pygame.init()
    if not pygame.font.get_init(): pygame.font.init()
    for nome in ["bahnschrift", "arialblack", "segoeui", "arial"]:
        f = pygame.font.SysFont(nome, tamanho, bold=True)
        if f: return f
    return pygame.font.SysFont(None, tamanho, bold=True)

def _render_militar(font, texto, cor, max_w=None):
    if not pygame.font.get_init(): pygame.font.init()
    texto = str(texto) if texto is not None else ''
    if not pygame.font.get_init(): pygame.font.init()
    texto = str(texto) if texto is not None else ''
    if not pygame.font.get_init(): pygame.font.init()
    texto = str(texto) if texto is not None else ''
    if not pygame.font.get_init(): pygame.font.init()
    texto = str(texto) if texto is not None else ""
    surf = font.render(texto, True, cor)
    sombra = font.render(texto, True, (8, 10, 12))
    if max_w and surf.get_width() > max_w:
        escala = max_w / float(surf.get_width())
        nw, nh = max_w, max(12, int(surf.get_height() * escala))
        surf = pygame.transform.smoothscale(surf, (nw, nh))
        sombra = pygame.transform.smoothscale(sombra, (nw, nh))
    out = pygame.Surface((surf.get_width() + 3, surf.get_height() + 3), pygame.SRCALPHA)
    out.blit(sombra, (2, 2))
    out.blit(surf, (0, 0))
    return out

def _desenhar_placa_metalica(surf, rect, cor_fundo, borda_clara=(105, 112, 122), borda_escura=(14, 16, 20), rebites=False):
    pygame.draw.rect(surf, cor_fundo, rect, border_radius=4)
    top_hl = pygame.Rect(rect.left + 2, rect.top + 2, rect.width - 4, max(2, rect.height // 3))
    s_hl = pygame.Surface((top_hl.width, top_hl.height), pygame.SRCALPHA)
    s_hl.fill((255, 255, 255, 16))
    surf.blit(s_hl, top_hl.topleft)
    pygame.draw.rect(surf, borda_escura, rect, 2, border_radius=4)
    pygame.draw.line(surf, borda_clara, (rect.left + 2, rect.top + 2), (rect.right - 3, rect.top + 2), 1)
    pygame.draw.line(surf, borda_clara, (rect.left + 2, rect.top + 2), (rect.left + 2, rect.bottom - 3), 1)
    if rebites and rect.width > 40 and rect.height > 20:
        for rx, ry in [(rect.left+5, rect.top+5), (rect.right-6, rect.top+5), (rect.left+5, rect.bottom-6), (rect.right-6, rect.bottom-6)]:
            pygame.draw.circle(surf, (130, 138, 148), (rx, ry), 2)

def _desenhar_icone_botao(surf, tipo, cx, cy, sz, cor):
    r = sz // 2
    if tipo == "proxima":
        pygame.draw.polygon(surf, cor, [(cx - r, cy - r + 2), (cx, cy), (cx - r, cy + r - 2)])
        pygame.draw.polygon(surf, cor, [(cx, cy - r + 2), (cx + r, cy), (cx, cy + r - 2)])
    elif tipo == "repetir":
        pygame.draw.arc(surf, cor, (cx - r + 1, cy - r + 1, sz - 2, sz - 2), 0.5, 5.4, 2)
        pygame.draw.polygon(surf, cor, [(cx + r - 1, cy - 2), (cx + r - 6, cy - 6), (cx + r - 6, cy + 2)])
    elif tipo == "launcher":
        pygame.draw.polygon(surf, cor, [(cx, cy - r), (cx + r, cy), (cx - r, cy)])
        pygame.draw.rect(surf, cor, (cx - r + 3, cy, sz - 6, r))
    elif tipo == "sair":
        pygame.draw.line(surf, cor, (cx - r + 2, cy - r + 2), (cx + r - 2, cy + r - 2), 3)
        pygame.draw.line(surf, cor, (cx + r - 2, cy - r + 2), (cx - r + 2, cy + r - 2), 3)
def exibir_cena_pos_batalha(game_dir, fullscreen, modo, cor_jog, titulo_fase, tempo_s, patente, novo_rec, textos_ui, on_ready=None, construidas=0, perdidas=0, on_before_close=None):
    textos_ui = {
        "titulo": textos_ui.get("titulo") or ("MISSION ACCOMPLISHED!" if modo == "VITORIA" else "MISSION FAILED"),
        "time_lbl": textos_ui.get("time_lbl") or "TIME:",
        "new_rec_lbl": textos_ui.get("new_rec_lbl") or "NEW RECORD!",
        "pat_lbl": textos_ui.get("pat_lbl") or "RANK:",
        "btn_next": textos_ui.get("btn_next") or "NEXT STAGE >>",
        "btn_retry": textos_ui.get("btn_retry") or "PLAY AGAIN",
        "btn_menu": textos_ui.get("btn_menu") or "BACK TO LAUNCHER",
        "btn_quit": textos_ui.get("btn_quit") or "EXIT GAME",
    }
    try:
        pygame.display.quit()
        pygame.quit()
    except Exception:
        pass
    time.sleep(0.35)
    mon_pre = os.environ.get('Z95_MON_FULL', os.environ.get('Z95_MON_RECT', ''))
    if mon_pre and len(mon_pre.split(',')) == 4: os.environ['SDL_VIDEO_WINDOW_POS'] = ','.join(mon_pre.split(',')[:2])
    os.environ.pop('SDL_WINDOWID', None)
    os.environ.pop('SDL_VIDEODRIVER', None)
    pygame.display.init(); pygame.font.init()
    mon_env = os.environ.get("Z95_MON_FULL", os.environ.get("Z95_MON_RECT", ""))
    if mon_env and len(mon_env.split(",")) == 4:
        mx, my, mw_a, mh_a = [int(v) for v in mon_env.split(",")]
    else:
        info = pygame.display.Info()
        mx, my, mw_a, mh_a = 0, 0, info.current_w, info.current_h
    if fullscreen:
        sw, sh = mw_a, mh_a
        wx, wy = mx, my
        os.environ["SDL_VIDEO_WINDOW_POS"] = f"{wx},{wy}"
        disp_idx = 1 if (len(pygame.display.get_desktop_sizes()) > 1 and (mx != 0 or my != 0)) else 0
        try: screen = pygame.display.set_mode((sw, sh), pygame.NOFRAME, display=disp_idx)
        except Exception: screen = pygame.display.set_mode((sw, sh), pygame.NOFRAME)
    else:
        sw, sh = 800, 600
        wx = mx + max(0, (mw_a - sw) // 2)
        wy = my + max(0, (mh_a - sh) // 2)
        os.environ["SDL_VIDEO_WINDOW_POS"] = f"{wx},{wy}"
        screen = pygame.display.set_mode((sw, sh))
    pygame.display.set_caption("Z95: Expansion Kit - Combat Report")
    pygame.mouse.set_visible(True)
    try:
        import ctypes
        from ctypes import wintypes
        u32 = ctypes.windll.user32
        hwnd = pygame.display.get_wm_info().get("window")
        if hwnd:
            u32.SetWindowPos.argtypes = [wintypes.HWND, wintypes.HWND, ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_uint]
            u32.SetWindowLongW.argtypes = [wintypes.HWND, ctypes.c_int, ctypes.c_long]
            u32.SetWindowLongW(wintypes.HWND(hwnd), -16, -0x70000000)
            u32.ShowWindow(wintypes.HWND(hwnd), 9)
            u32.SetWindowPos(wintypes.HWND(hwnd), wintypes.HWND(-1 if fullscreen else 0), int(wx), int(wy), int(sw), int(sh), 0x0041)
            u32.SetForegroundWindow(wintypes.HWND(hwnd))
    except Exception: pass

    bh = sh
    bw = int(sh * (4.0 / 3.0)) if fullscreen else sw
    ox, oy = (sw - bw) // 2, 0
    bg_map = {"VITORIA": "victory_bg.png", "DERROTA": "defeat_bg.png", "ABANDONADO": "retreat_bg.png"}
    bg_fn = bg_map.get(modo, "retreat_bg.png")
    bg_path = os.path.join(game_dir, "img", bg_fn)
    if not os.path.exists(bg_path) and os.path.exists(os.path.join("E:/z_launcher_v105/img", bg_fn)):
        bg_path = os.path.join("E:/z_launcher_v105/img", bg_fn)
    bg_surf = pygame.transform.smoothscale(pygame.image.load(bg_path).convert(), (bw, bh)) if os.path.exists(bg_path) else None

    f_tit = _fonte_militar(max(30, int(bh * 0.064)))
    f_sec = _fonte_militar(max(15, int(bh * 0.027)))
    f_txt = _fonte_militar(max(14, int(bh * 0.025)))
    f_btn = _fonte_militar(max(13, int(bh * 0.022)))

    rank_img = None
    if patente and patente.upper() != "NONE":
        rp = os.path.join(game_dir, "img", "ranks", f"rank_{patente.split()[0].lower()}.png")
        if os.path.exists(rp):
            rk_sz = max(24, int(bh * 0.042))
            rank_img = pygame.transform.smoothscale(pygame.image.load(rp).convert_alpha(), (rk_sz, rk_sz))

    particulas = [[random.uniform(0, 1), random.uniform(0, 1), random.uniform(0.08, 0.25), random.uniform(0, 6.28)] for _ in range(32)]
    pygame.event.clear(); t0, clock = time.perf_counter(), pygame.time.Clock()

    rect_tit = pygame.Rect(ox + int(bw * 0.145), oy + int(bh * 0.038), int(bw * 0.710), int(bh * 0.110))
    if modo == "ABANDONADO":
        rect_hdr = pygame.Rect(ox + int(bw * 0.285), oy + int(bh * 0.620), int(bw * 0.409), int(bh * 0.048))
        rect_box = pygame.Rect(ox + int(bw * 0.285), oy + int(bh * 0.672), int(bw * 0.409), int(bh * 0.158))
        rect_btn_bg = pygame.Rect(ox + int(bw * 0.020), oy + int(bh * 0.810), int(bw * 0.480), int(bh * 0.156))
        b1 = pygame.Rect(ox + int(bw * 0.028), oy + int(bh * 0.818), int(bw * 0.224), int(bh * 0.050))
        b2 = pygame.Rect(ox + int(bw * 0.268), oy + int(bh * 0.848), int(bw * 0.224), int(bh * 0.048))
        b3 = pygame.Rect(ox + int(bw * 0.028), oy + int(bh * 0.888), int(bw * 0.224), int(bh * 0.050))
        b4 = pygame.Rect(ox + int(bw * 0.268), oy + int(bh * 0.912), int(bw * 0.224), int(bh * 0.048))
    else:
        rect_hdr = pygame.Rect(ox + int(bw * 0.285), oy + int(bh * 0.624), int(bw * 0.409), int(bh * 0.048))
        rect_box = pygame.Rect(ox + int(bw * 0.285), oy + int(bh * 0.676), int(bw * 0.409), int(bh * 0.156))
        rect_btn_bg = pygame.Rect(ox + int(bw * 0.020), oy + int(bh * 0.846), int(bw * 0.678), int(bh * 0.122))
        b1 = pygame.Rect(ox + int(bw * 0.024), oy + int(bh * 0.852), int(bw * 0.326), int(bh * 0.048))
        b2 = pygame.Rect(ox + int(bw * 0.368), oy + int(bh * 0.852), int(bw * 0.326), int(bh * 0.048))
        b3 = pygame.Rect(ox + int(bw * 0.024), oy + int(bh * 0.914), int(bw * 0.326), int(bh * 0.048))
        b4 = pygame.Rect(ox + int(bw * 0.368), oy + int(bh * 0.914), int(bw * 0.326), int(bh * 0.048))
    sc_path = os.path.join(game_dir, "img", "scenes_layout.json")
    if not os.path.exists(sc_path) and os.path.exists("E:/z_launcher_v105/img/scenes_layout.json"):
        sc_path = "E:/z_launcher_v105/img/scenes_layout.json"
    if os.path.exists(sc_path):
        try:
            with open(sc_path, "r", encoding="utf-8") as fs:
                all_sl = json.load(fs)
            perfil = modo if modo in ("VITORIA", "DERROTA", "ABANDONADO") else "VITORIA"
            sl = all_sl.get(perfil, all_sl)
            def _r(k, padrao):
                if k in sl and isinstance(sl[k], dict) and "rx" in sl[k]:
                    c = sl[k]
                    return pygame.Rect(ox + int(bw * c["rx"]), oy + int(bh * c["ry"]), int(bw * c["rw"]), int(bh * c["rh"]))
                return padrao
            rect_tit = _r("rect_tit", rect_tit); rect_hdr = _r("rect_hdr", rect_hdr); rect_box = _r("rect_box", rect_box)
            rect_btn_bg = _r("rect_btn_bg", rect_btn_bg)
            b1 = _r("b1", b1); b2 = _r("b2", b2); b3 = _r("b3", b3); b4 = _r("b4", b4)
        except Exception: pass

    botoes = [("proxima", b1, textos_ui["btn_next"]), ("repetir", b2, textos_ui["btn_retry"]), ("launcher", b3, textos_ui["btn_menu"]), ("sair", b4, textos_ui["btn_quit"])] if modo == "VITORIA" else [("repetir", b2, textos_ui["btn_retry"]), ("launcher", b3, textos_ui["btn_menu"]), ("sair", b4, textos_ui["btn_quit"])]
    cor_tit = (255, 224, 110) if modo == "VITORIA" else ((255, 105, 95) if modo == "DERROTA" else (255, 195, 75))
    cor_borda_tit = (210, 175, 75) if modo == "VITORIA" else ((200, 70, 65) if modo == "DERROTA" else (200, 150, 55))

    pygame.display.flip()
    try:
        import ctypes
        from ctypes import wintypes
        u32 = ctypes.windll.user32
        hwnd = pygame.display.get_wm_info().get("window")
        if hwnd:
            u32.MoveWindow.argtypes = [wintypes.HWND, ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_int, wintypes.BOOL]
            u32.SetWindowPos.argtypes = [wintypes.HWND, wintypes.HWND, ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_uint]
            u32.ShowWindow(wintypes.HWND(hwnd), 9)
            u32.MoveWindow(wintypes.HWND(hwnd), int(wx), int(wy), int(sw), int(sh), True)
            u32.SetWindowPos(wintypes.HWND(hwnd), wintypes.HWND(-1), int(wx), int(wy), int(sw), int(sh), 0x0043)
            u32.SetForegroundWindow(wintypes.HWND(hwnd))
            rc = wintypes.RECT()
            u32.GetWindowRect(wintypes.HWND(hwnd), ctypes.byref(rc))
            pass
    except Exception as e:
        print("[DEBUG-SCENE] err=", e)
    if callable(on_ready):
        try: on_ready()
        except Exception: pass

    def _sair_cena(ret):
        if callable(on_before_close):
            try: on_before_close()
            except Exception: pass
        return ret

    _pos_frames = 0
    while True:
        if _pos_frames < 5:
            _pos_frames += 1
            try:
                import ctypes
                from ctypes import wintypes
                u32 = ctypes.windll.user32
                hwnd = pygame.display.get_wm_info().get("window")
                if hwnd:
                    u32.SetWindowPos.argtypes = [wintypes.HWND, wintypes.HWND, ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_uint]
                    u32.SetWindowPos(wintypes.HWND(hwnd), wintypes.HWND(-1), int(wx), int(wy), int(sw), int(sh), 0x0040)
            except Exception: pass
        t = time.perf_counter() - t0
        screen.fill((8, 10, 14))
        if bg_surf: screen.blit(bg_surf, (ox, oy))
        for p in particulas:
            px = ox + int(((p[0] + math.sin(t * 1.8 + p[3]) * 0.02) % 0.92 + 0.04) * bw)
            if modo == "VITORIA": pygame.draw.circle(screen, (255, 215, 85), (px, oy + int(((p[1] + t * p[2]) % 0.44 + 0.16) * bh)), 2)
            elif modo == "DERROTA": pygame.draw.circle(screen, (95, 95, 102), (px, oy + int(((0.56 - (t * p[2]) % 0.36)) * bh)), 5)
            else: pygame.draw.circle(screen, (215, 190, 135), (px, oy + int(((p[1] * 0.38 + 0.20)) * bh)), 2)

        _desenhar_placa_metalica(screen, rect_tit, (26, 29, 34), cor_borda_tit, (12, 14, 18), rebites=True)
        _desenhar_placa_metalica(screen, rect_hdr, (40, 44, 50), (110, 118, 128), (14, 16, 20), rebites=True)
        _desenhar_placa_metalica(screen, rect_box, (22, 25, 29), (90, 98, 108), (12, 14, 18))

        tit_s = _render_militar(f_tit, textos_ui["titulo"].upper(), cor_tit, rect_tit.width - 30)
        screen.blit(tit_s, (rect_tit.centerx - tit_s.get_width() // 2, rect_tit.centery - tit_s.get_height() // 2))
        hdr_s = _render_militar(f_sec, titulo_fase.upper(), (248, 226, 150), rect_hdr.width - 16)
        screen.blit(hdr_s, (rect_hdr.centerx - hdr_s.get_width() // 2, rect_hdr.centery - hdr_s.get_height() // 2))

        pad_x = 16
        f_st = _fonte_militar(max(12, int(bh * 0.020)))
        y1 = rect_box.top + int(rect_box.height * 0.06)
        y2 = rect_box.top + int(rect_box.height * 0.27)
        y3 = rect_box.top + int(rect_box.height * 0.48)
        y4 = rect_box.top + int(rect_box.height * 0.71)

        lbl_t = textos_ui["time_lbl"].upper() + (f"  [{textos_ui['new_rec_lbl'].upper()}]" if novo_rec else "")
        screen.blit(_render_militar(f_st, lbl_t, (255, 215, 50) if novo_rec else (215, 222, 230)), (rect_box.left + pad_x, y1))
        t_val = _render_militar(f_st, tempo_s, (255, 255, 255))
        screen.blit(t_val, (rect_box.right - t_val.get_width() - pad_x, y1))

        lbl_b = (textos_ui.get("built_lbl") or "UNITS BUILT:").upper()
        screen.blit(_render_militar(f_st, lbl_b, (215, 222, 230)), (rect_box.left + pad_x, y2))
        b_val = _render_militar(f_st, str(construidas), (130, 224, 170))
        screen.blit(b_val, (rect_box.right - b_val.get_width() - pad_x, y2))

        lbl_l = (textos_ui.get("lost_lbl") or "UNITS LOST:").upper()
        screen.blit(_render_militar(f_st, lbl_l, (215, 222, 230)), (rect_box.left + pad_x, y3))
        l_val = _render_militar(f_st, str(perdidas), (241, 148, 138))
        screen.blit(l_val, (rect_box.right - l_val.get_width() - pad_x, y3))

        if modo == "VITORIA" and patente:
            screen.blit(_render_militar(f_st, textos_ui["pat_lbl"].upper(), (215, 222, 230)), (rect_box.left + pad_x, y4))
            pat_s = _render_militar(f_st, patente.upper(), (255, 195, 55))
            screen.blit(pat_s, (rect_box.right - pat_s.get_width() - pad_x, y4))
            if rank_img:
                rk_h = max(20, int(bh * 0.034)); rk_s = pygame.transform.smoothscale(rank_img, (int(rk_h * 1.66), rk_h))
                screen.blit(rk_s, (rect_box.right - pat_s.get_width() - rk_s.get_width() - pad_x - 6, y4 - 3))

        mpos = pygame.mouse.get_pos()
        ico_sz = max(14, int(bh * 0.022))
        for acao, rect, label in botoes:
            hover = rect.collidepoint(mpos)
            cor_f = (62, 52, 28) if (hover and acao == "proxima") else ((58, 32, 30) if (hover and acao == "sair") else ((48, 54, 62) if hover else (28, 32, 38)))
            cor_b = (244, 208, 63) if hover else (105, 114, 126)
            _desenhar_placa_metalica(screen, rect, cor_f, cor_b, (12, 14, 18), rebites=True)
            cor_lbl = (255, 240, 150) if hover else (235, 240, 245)
            lbl_s = _render_militar(f_btn, label.upper(), cor_lbl, rect.width - ico_sz - 26)
            total_w = ico_sz + 8 + lbl_s.get_width()
            sx = rect.centerx - total_w // 2
            _desenhar_icone_botao(screen, acao, sx + ico_sz // 2, rect.centery, ico_sz, (244, 208, 63) if hover else cor_lbl)
            screen.blit(lbl_s, (sx + ico_sz + 8, rect.centery - lbl_s.get_height() // 2))

        pygame.display.flip()
        for ev in pygame.event.get():
            if ev.type == pygame.QUIT: return _sair_cena("sair")
            elif ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1:
                for acao, rect, _ in botoes:
                    if rect.collidepoint(ev.pos): return _sair_cena(acao)
            elif ev.type == pygame.KEYDOWN and (time.perf_counter() - t0) >= 1.0:
                if ev.key == pygame.K_RETURN: return _sair_cena("proxima" if modo == "VITORIA" else "repetir")
                elif ev.key == pygame.K_ESCAPE: return _sair_cena("launcher")
        clock.tick(30)
