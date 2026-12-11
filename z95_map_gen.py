import os, glob, random
import json
from collections import Counter
import z95_map_core as mc
from z95_map_core import ZodMap, ZoneRect, MapObject

_CACHE_SETORES = {}

def _extrair_setores_reais(game_dir, planet_id):
    if planet_id in _CACHE_SETORES: return _CACHE_SETORES[planet_id]
    pname = ["desert", "volcanic", "arctic", "jungle", "city"][planet_id] if 0 <= planet_id < 5 else "desert"
    ti_path = os.path.join(game_dir, "assets", "planets", f"{pname}.tileinfo")
    tinfo = {}
    if os.path.exists(ti_path):
        raw = open(ti_path, "rb").read()
        for idx_t, off in enumerate(range(0, len(raw) - 11, 12)):
            tinfo[idx_t] = {"water": bool(raw[off]), "passable": bool(raw[off+1]), "usable": bool(raw[off+2]), "road": bool(raw[off+3])}
    mapas = [mp for mp in sorted(glob.glob(os.path.join(game_dir, "maps", "*.map"))) if not os.path.basename(mp).startswith("skirmish_")]
    road_cnt8, road_cnt4, road_all, wat_cnt8, wat_all, bg, rock_tiles, ref_maps, cliff_patches = {}, {}, Counter(), {}, Counter(), Counter(), [], [], []
    dirs8 = [(0,-1,1),(1,-1,2),(1,0,4),(1,1,8),(0,1,16),(-1,1,32),(-1,0,64),(-1,-1,128)]
    dirs4 = [(0,-1,1),(1,0,2),(0,1,4),(-1,0,8)]
    for mp in mapas:
        try:
            zm = ZodMap.load(mp)
            if zm.planet_id != planet_id: continue
            W, H, T = zm.width, zm.height, zm.tiles
            ref_maps.append((W, H, list(T)))
            is_via = [[False] * W for _ in range(H)]
            vis = [[False] * W for _ in range(H)]
            for cy in range(9, H - 9):
                for cx in range(9, W - 9):
                    ti0 = tinfo.get(T[cy*W+cx], {})
                    if vis[cy][cx] or (ti0.get("passable", True) and ti0.get("usable", True)) or ti0.get("road") or ti0.get("water"): continue
                    comp, q = [], [(cx, cy)]; vis[cy][cx] = True
                    while q:
                        ux, uy = q.pop()
                        comp.append((ux, uy))
                        for dx in (-1, 0, 1):
                            for dy in (-1, 0, 1):
                                nx, ny = ux + dx, uy + dy
                                nti = tinfo.get(T[ny*W+nx], {})
                                if 9 <= nx < W - 9 and 9 <= ny < H - 9 and not vis[ny][nx] and not (nti.get("passable", True) and nti.get("usable", True)) and not nti.get("road") and not nti.get("water"):
                                    vis[ny][nx] = True; q.append((nx, ny))
                    if 8 <= len(comp) <= 220:
                        minx = min(x for x, _ in comp); maxx = max(x for x, _ in comp)
                        miny = min(y for _, y in comp); maxy = max(y for _, y in comp)
                        cw0, ch0 = maxx - minx + 1, maxy - miny + 1
                        if 4 <= cw0 <= 24 and 4 <= ch0 <= 16 and any(not tinfo.get(T[y*W+x], {}).get("passable", True) for x, y in comp):
                            cliff_patches.append((maxx - minx + 1, maxy - miny + 1, [(x - minx, y - miny, T[y*W+x]) for x, y in comp]))
            for y in range(1, H - 1):
                for x in range(1, W - 1):
                    if tinfo.get(T[y * W + x], {}).get("road"):
                        for dy in (-1, 0, 1):
                            for dx in (-1, 0, 1):
                                if not tinfo.get(T[(y+dy)*W+(x+dx)], {}).get("water"): is_via[y+dy][x+dx] = True
            for y in range(1, H - 1):
                for x in range(1, W - 1):
                    tt = T[y * W + x]
                    ti = tinfo.get(tt, {"water": False, "passable": True, "usable": True, "road": False})
                    is_w = ti["water"] or (planet_id == 0 and ti["passable"] and not ti["road"] and not is_via[y][x] and tt not in (120,121,122,123,124,125,105,106,107,108,109,110,111,112,113,114,115,116,117,118,119))
                    if is_w:
                        def _w_nb(nx, ny):
                            nt = T[ny*W+nx]; nti = tinfo.get(nt, {})
                            return nti.get("water") or (planet_id == 0 and nti.get("passable") and not nti.get("road") and not is_via[ny][nx] and nt not in (120,121,122,123,124,125,105,106,107,108,109,110,111,112,113,114,115,116,117,118,119))
                        wm8 = sum(b for dx, dy, b in dirs8 if _w_nb(x+dx, y+dy))
                        wat_cnt8.setdefault(wm8, Counter())[tt] += 1; wat_all[tt] += 1
                    elif is_via[y][x]:
                        m8 = sum(b for dx, dy, b in dirs8 if is_via[y+dy][x+dx])
                        m4 = sum(b for dx, dy, b in dirs4 if is_via[y+dy][x+dx])
                        road_cnt8.setdefault(m8, Counter())[tt] += 1; road_cnt4.setdefault(m4, Counter())[tt] += 1
                        if ti["road"]: road_all[tt] += 1
                    elif ti["passable"] and ti["usable"]: bg[tt] += 1
                    else: rock_tiles.append(tt)
        except Exception: pass
    tab8 = {m: c.most_common(1)[0][0] for m, c in road_cnt8.items()}
    tab4 = {m: c.most_common(1)[0][0] for m, c in road_cnt4.items()}
    top_r = tab8.get(255, road_all.most_common(1)[0][0] if road_all else 0)
    wtab8 = {m: c.most_common(1)[0][0] for m, c in wat_cnt8.items()}
    top_w = wtab8.get(255, wat_all.most_common(1)[0][0] if wat_all else -1)
    _CACHE_SETORES[planet_id] = ((tab8, tab4, top_r), bg, (wtab8, top_w, set(wat_all.keys())), rock_tiles, ref_maps, cliff_patches)
    return _CACHE_SETORES[planet_id]
def _aplicar_borda_oficial(tiles, reserved, W, H, ref_maps, rock_t, idx):
    if ref_maps:
        rw, rh, rt = min(ref_maps, key=lambda m: abs(m[0] - W) + abs(m[1] - H))
        if rw >= 24 and rh >= 24:
            for y in range(H):
                for x in range(W):
                    if x < 8 or x >= W - 8 or y < 8 or y >= H - 8:
                        sx = x if x < 8 else (rw - (W - x) if x >= W - 8 else min(rw - 9, max(8, int(x * rw / W))))
                        sy = y if y < 8 else (rh - (H - y) if y >= H - 8 else min(rh - 9, max(8, int(y * rh / H))))
                        tiles[idx(x, y)] = int(rt[max(0, min(rh - 1, sy)) * rw + max(0, min(rw - 1, sx))]); reserved[idx(x, y)] = True
            return
    for y in range(H):
        for x in range(W):
            if x < 8 or x >= W - 8 or y < 8 or y >= H - 8: tiles[idx(x, y)] = rock_t; reserved[idx(x, y)] = True

def _gerar_zonas_assimetricas(W, H, rng):
    zonas = []
    def _dividir(x, y, w, h, prof):
        if prof <= 0 or (w < 34 and h < 34): zonas.append(ZoneRect(x, y, w, h)); return
        horiz = (h > w * 1.15) if abs(w - h) > 12 else (rng.random() < 0.5)
        if horiz and h >= 34:
            cut = rng.randint(max(16, int(h * 0.34)), min(h - 16, int(h * 0.66)))
            _dividir(x, y, w, cut, prof - 1); _dividir(x, y + cut, w, h - cut, prof - 1)
        elif not horiz and w >= 34:
            cut = rng.randint(max(16, int(w * 0.34)), min(w - 16, int(w * 0.66)))
            _dividir(x, y, cut, h, prof - 1); _dividir(x + cut, y, w - cut, h, prof - 1)
        else: zonas.append(ZoneRect(x, y, w, h))
    _dividir(8, 8, W - 16, H - 16, 3 if (W * H) < 9500 else 4)
    return zonas

def _segmentos_rodovia(W, H, rng, forma_rodovia):
    xL, xR = max(18, int(W * 0.24)), min(W - 20, int(W * 0.76))
    xM = (xL + xR) // 2
    yT, yB = max(27, int(H * 0.26)), min(H - 28, int(H * 0.74))
    yM = (yT + yB) // 2
    opcoes = ["8", "QUADRADO", "CRUZ_ANEL", "A", "H", "E", "S", "U", "3"]
    padrao = rng.choice(opcoes) if (not forma_rodovia or forma_rodovia == "AUTO") else forma_rodovia
    if padrao == "8": return [(xL, yT, xR, yT), (xL, yM, xR, yM), (xL, yB, xR, yB), (xL, yT, xL, yB), (xR, yT, xR, yB)]
    if padrao == "CRUZ_ANEL": return [(xL, yT, xR, yT), (xL, yB, xR, yB), (xL, yT, xL, yB), (xR, yT, xR, yB), (xM, yT, xM, yB), (xL, yM, xR, yM)]
    if padrao == "A": return [(xL, yT, xR, yT), (xL, yM, xR, yM), (xL, yT, xL, yB), (xR, yT, xR, yB)]
    if padrao == "H": return [(xL, yT, xL, yB), (xR, yT, xR, yB), (xL, yM, xR, yM)]
    if padrao == "E": return [(xL, yT, xR, yT), (xL, yM, xR - 4, yM), (xL, yB, xR, yB), (xL, yT, xL, yB)]
    if padrao == "3": return [(xL, yT, xR, yT), (xM, yM, xR, yM), (xL, yB, xR, yB), (xR, yT, xR, yB)]
    if padrao == "S": return [(xL, yT, xR, yT), (xL, yT, xL, yM), (xL, yM, xR, yM), (xR, yM, xR, yB), (xL, yB, xR, yB)]
    if padrao == "U": return [(xL, yT, xL, yB), (xR, yT, xR, yB), (xL, yB, xR, yB)]
    return [(xL, yT, xR, yT), (xL, yB, xR, yB), (xL, yT, xL, yB), (xR, yT, xR, yB)]

def gerar_mapa_skirmish_avancado(game_dir, planet_id=0, W=80, H=100, enemies=1, tech=3, seed=12345, usar_agua=True, usar_estradas=True, usar_flora=True, n_veiculos=-1, n_granadas=-1, cordilheiras=1, forma_rodovia="AUTO"):
    rng = random.Random(seed)
    road_tab, bg, water_pack, rock_list, ref_maps, cliff_patches = _extrair_setores_reais(game_dir, planet_id)
    wtab8, water_t, water_set = water_pack
    base_g = bg.most_common(1)[0][0] if bg else 0; alt_g = [t for t, _ in bg.most_common(4)[1:]]
    rock_t = Counter(rock_list).most_common(1)[0][0] if rock_list else base_g
    tiles = [base_g] * (W * H); reserved = [False] * (W * H); keepout = [False] * (W * H); road_locked = [False] * (W * H); objects = []
    def idx(x, y): return y * W + x
    _aplicar_borda_oficial(tiles, reserved, W, H, ref_maps, rock_t, idx)
    road_mask = [[False] * W for _ in range(H)]
    if usar_estradas and road_tab[0] and forma_rodovia != "NENHUMA":
        tab8, tab4, top_r = road_tab
        dirs8 = [(0,-1,1),(1,-1,2),(1,0,4),(1,1,8),(0,1,16),(-1,1,32),(-1,0,64),(-1,-1,128)]
        dirs4 = [(0,-1,1),(1,0,2),(0,1,4),(-1,0,8)]
        for x1, y1, x2, y2 in _segmentos_rodovia(W, H, rng, forma_rodovia):
            sx = 1 if x2 >= x1 else -1
            for x in range(x1 - 1, x2 + sx * 2, sx):
                for dy in (-1, 0, 1, 2):
                    if 3 <= x < W - 3 and 3 <= y1 + dy < H - 3: road_mask[y1 + dy][x] = True
            sy = 1 if y2 >= y1 else -1
            for y in range(y1 - 1, y2 + sy * 2, sy):
                for dx in (-1, 0, 1, 2):
                    if 3 <= x2 + dx < W - 3 and 3 <= y < H - 3: road_mask[y][x2 + dx] = True
        for y in range(3, H - 3):
            for x in range(3, W - 3):
                if road_mask[y][x]:
                    m8 = sum(b for dx, dy, b in dirs8 if road_mask[y + dy][x + dx])
                    m4 = sum(b for dx, dy, b in dirs4 if road_mask[y + dy][x + dx])
                    tiles[idx(x, y)] = tab8.get(m8, tab4.get(m4, top_r)); reserved[idx(x, y)] = True
                    for oy in range(-3, 4):
                        for ox in range(-3, 4):
                            if 3 <= x + ox < W - 3 and 3 <= y + oy < H - 3: road_locked[idx(x + ox, y + oy)] = True; keepout[idx(x + ox, y + oy)] = True
    zones = _gerar_zonas_assimetricas(W, H, rng)
    def _livre_para_predio(x, y, w, h):
        return all(9 <= i < W - 9 and 9 <= j < H - 9 and not road_locked[idx(i, j)] and not reserved[idx(i, j)] and not keepout[idx(i, j)] for j in range(y - 2, y + h + 2) for i in range(x - 2, x + w + 2))
    def _ocupar_predio(x, y, w, h):
        for j in range(max(3, y - 3), min(H - 3, y + h + 3)):
            for i in range(max(3, x - 3), min(W - 3, x + w + 3)):
                keepout[idx(i, j)] = True
                if y <= j < y + h and x <= i < x + w: reserved[idx(i, j)] = True
    def _achar_pos(z, w, h):
        cx0, cy0 = z.x + z.w // 2 - w // 2, z.y + z.h // 2 - h // 2
        for rad in range(0, max(W, H)):
            for dy in range(-rad, rad + 1):
                for dx in range(-rad, rad + 1):
                    px, py = cx0 + dx, cy0 + dy
                    if _livre_para_predio(px, py, w, h): return px, py
        return max(5, min(W - w - 5, cx0)), max(5, min(H - h - 5, cy0))
    fx_top = rng.randint(11, max(12, W - 21))
    fx_bot = rng.randint(11, max(12, W - 21))
    bases_alvo = [(fx_top, 9, 0), (fx_bot, H - 23, 1), (9, H // 2 - 7, 0), (W - 19, H // 2 - 7, 1)]
    teams_ordem = [1, 2, 3, 4]
    if rng.random() < 0.5:
        teams_ordem[0], teams_ordem[1] = 2, 1
    corners = [(b[0] + 5, b[1] + 5) for b in bases_alvo[:enemies + 1]]
    fort_zones = []
    for cx_c, cy_c in corners:
        fort_zones.append(min([i for i in range(len(zones)) if i not in fort_zones], key=lambda i: (zones[i].x + zones[i].w/2 - cx_c)**2 + (zones[i].y + zones[i].h/2 - cy_c)**2))
    usadas = set(fort_zones); zone_team = {}
    for t, fzi in enumerate(fort_zones):
        fz = zones[fzi]; tm = teams_ordem[t]; zone_team[fzi] = tm
        fx, fy, f_oid = bases_alvo[t]
        y_ini = max(9, fy - 4) if f_oid == 1 else max(9, fy - 1)
        y_fim = min(H - 9, fy + 11) if f_oid == 1 else min(H - 9, fy + 16)
        for j in range(y_ini, y_fim):
            for i in range(max(9, fx - 2), min(W - 9, fx + 12)):
                if not road_locked[idx(i, j)]: tiles[idx(i, j)] = base_g
        _ocupar_predio(fx, fy - 3 if f_oid == 1 else fy, 10, 14)
        objects.append(MapObject(fx, fy, tm, mc.OBJ_BUILDING, f_oid, 0))
        door_y = (fy - 3) if f_oid == 1 else (fy + 14)
        keepout[idx(fx + 2, door_y)] = True; keepout[idx(fx + 7, door_y)] = True
        objects.append(MapObject(fx + 2, door_y, tm, mc.OBJ_ROBOT, 0, 0)); objects.append(MapObject(fx + 7, door_y, tm, mc.OBJ_VEHICLE, 0, 0))
        cands = sorted([(abs((zones[i].x + zones[i].w/2) - (fz.x + fz.w/2)) + abs((zones[i].y + zones[i].h/2) - (fz.y + fz.h/2)), i) for i in range(len(zones)) if i not in usadas], key=lambda it: it[0])
        if cands:
            rzi = cands[0][1]; usadas.add(rzi); zone_team[rzi] = tm; rx, ry = _achar_pos(zones[rzi], 3, 3); _ocupar_predio(rx, ry, 3, 3)
            objects.append(MapObject(rx, ry, tm, mc.OBJ_BUILDING, 2, 0))
    pf_path = os.path.join(game_dir, "prefabs_terrain.json")
    if os.path.exists(pf_path):
        try:
            meus_pfs = [pf for pf in json.load(open(pf_path, encoding="utf-8")) if int(pf.get("planet_id", -1)) == planet_id and pf.get("cells")]
        except Exception:
            meus_pfs = []
        if meus_pfs:
            alvo_pf = max(4, (W * H) // 950)
            placed_pf = 0
            for _ in range(alvo_pf * 150):
                if placed_pf >= alvo_pf: break
                pf = rng.choice(meus_pfs)
                pw, ph = int(pf["w"]), int(pf["h"])
                if W - 12 - pw <= 11 or H - 12 - ph <= 11: continue
                px, py = rng.randint(11, W - 12 - pw), rng.randint(11, H - 12 - ph)
                if all(not road_locked[idx(px + dx, py + dy)] and not keepout[idx(px + dx, py + dy)] and not reserved[idx(px + dx, py + dy)] for dx in range(-2, pw + 2) for dy in range(-2, ph + 2)):
                    for dx, dy, tt in pf["cells"]:
                        if 9 <= px + dx < W - 9 and 9 <= py + dy < H - 9:
                            tiles[idx(px + dx, py + dy)] = int(tt)
                            keepout[idx(px + dx, py + dy)] = True
                            reserved[idx(px + dx, py + dy)] = True
                    for ob in pf.get("objs", []):
                        odx, ody, otype, oid = int(ob[0]), int(ob[1]), int(ob[2]), int(ob[3])
                        if 9 <= px + odx < W - 9 and 9 <= py + ody < H - 9:
                            objects.append(MapObject(px + odx, py + ody, 0, otype, oid, 0)); keepout[idx(px + odx, py + ody)] = True
                    placed_pf += 1
    livres = [zi for zi in range(len(zones)) if zi not in usadas]; rng.shuffle(livres)
    for zi in livres[:max(4, 4 + (W * H) // 3200)]:
        usadas.add(zi); zone_team[zi] = 0; px, py = _achar_pos(zones[zi], 4, 5); _ocupar_predio(px, py, 4, 5)
        objects.append(MapObject(px, py, 0, mc.OBJ_BUILDING, rng.choice([3, 4]), 0))
    for zi, z in enumerate(zones):
        if zi in fort_zones: continue
        fx, fy = _achar_pos(z, 1, 2); _ocupar_predio(fx, fy, 1, 2)
        objects.append(MapObject(fx, fy, zone_team.get(zi, 0), mc.OBJ_MAP_ITEM, 0, 0))
    if alt_g:
        for _ in range((W * H) // 18):
            x, y = rng.randint(4, W - 5), rng.randint(4, H - 5)
            if not road_locked[idx(x, y)] and not reserved[idx(x, y)]: tiles[idx(x, y)] = rng.choice(alt_g)
    def _place_loose(otype, oid, cnt):
        placed = 0
        for _ in range(cnt * 80):
            if placed >= cnt: break
            x, y = rng.randint(5, W - 6), rng.randint(5, H - 6)
            if not keepout[idx(x, y)] and not road_locked[idx(x, y)] and tiles[idx(x, y)] not in water_set and tiles[idx(x, y)] != rock_t:
                keepout[idx(x, y)] = True; objects.append(MapObject(x, y, 0, otype, oid, 0)); placed += 1
    if usar_flora:
        _place_loose(mc.OBJ_MAP_ITEM, 3, max(6, (W * H) // 1200)); _place_loose(mc.OBJ_MAP_ITEM, 4, max(3, (W * H) // 2500))
    _place_loose(mc.OBJ_MAP_ITEM, 2, max(4, (W * H) // 1800) if n_granadas < 0 else n_granadas)
    for _ in range(max(2, (W * H) // 3500) if n_veiculos < 0 else n_veiculos): _place_loose(mc.OBJ_VEHICLE, rng.choice([0, 1, 2]), 1)
    zm = ZodMap(); zm.width = W; zm.height = H; zm.planet_id = planet_id; zm.tiles = tiles; zm.zones = zones; zm.objects = objects
    zm.save(os.path.join(game_dir, "maps", f"skirmish_{W}x{H}_s{seed}.map")); return zm

def listar_mapas_gerados(game_dir):
    return sorted([os.path.basename(p) for p in glob.glob(os.path.join(game_dir, "maps", "skirmish_*.map"))])

def excluir_mapas_gerados(game_dir, nomes):
    removidos = 0
    for nm in nomes:
        bn = os.path.basename(nm)
        if not bn.startswith("skirmish_") or not bn.endswith(".map"): continue
        fp = os.path.join(game_dir, "maps", bn)
        if os.path.isfile(fp): os.remove(fp); removidos += 1
    return removidos
