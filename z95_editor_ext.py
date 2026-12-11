import os
from collections import Counter
import pygame
from z95_map_core import MapObject, OBJ_MAP_ITEM
from z95_prefab_editor import carregar_prefabs, salvar_prefabs
from z95_map_gen import _extrair_setores_reais

def get_planet_tileinfo(game_dir: str, planet_id: int):
    pname = ["desert", "volcanic", "arctic", "jungle", "city"][planet_id] if 0 <= planet_id < 5 else "desert"
    ti_path = os.path.join(game_dir, "assets", "planets", f"{pname}.tileinfo")
    tinfo = {}
    if os.path.exists(ti_path):
        raw = open(ti_path, "rb").read()
        for idx_t, off in enumerate(range(0, len(raw) - 11, 12)):
            tinfo[idx_t] = {
                "water": bool(raw[off]),
                "passable": bool(raw[off + 1]),
                "usable": bool(raw[off + 2]),
                "road": bool(raw[off + 3]),
            }
    return tinfo

def build_stamp_from_rect(zmap, rect_tuple, strip_bg=False):
    x0, y0, x1, y1 = rect_tuple
    rx0, rx1 = min(x0, x1), max(x0, x1)
    ry0, ry1 = min(y0, y1), max(y0, y1)
    w, h = rx1 - rx0 + 1, ry1 - ry0 + 1
    bg_common = Counter(zmap.tiles).most_common(1)[0][0] if zmap.tiles else 0
    cells = []
    for dy in range(h):
        for dx in range(w):
            tid = int(zmap.get_tile(rx0 + dx, ry0 + dy))
            if strip_bg and tid == bg_common:
                continue
            cells.append([dx, dy, tid])
    objs = []
    for o in zmap.objects:
        if rx0 <= o.x <= rx1 and ry0 <= o.y <= ry1:
            objs.append([o.x - rx0, o.y - ry0, int(o.otype), int(o.oid), int(o.owner), int(o.blevel)])
    return {"w": w, "h": h, "cells": cells, "objs": objs}

def apply_stamp_at(zmap, stamp, tx: int, ty: int, team_override=None):
    if not stamp:
        return 0
    cells = stamp.get("cells", [])
    objs = stamp.get("objs", [])
    for item in cells:
        dx, dy, tid = int(item[0]), int(item[1]), int(item[2])
        zmap.set_tile(tx + dx, ty + dy, tid)
    added_objs = []
    for item in objs:
        dx, dy, otype, oid = int(item[0]), int(item[1]), int(item[2]), int(item[3])
        owner = int(item[4]) if len(item) > 4 else (team_override if team_override is not None else 0)
        blevel = int(item[5]) if len(item) > 5 else 0
        nx, ny = tx + dx, ty + dy
        if 0 <= nx < zmap.width and 0 <= ny < zmap.height:
            zmap.objects = [o for o in zmap.objects if not (o.x == nx and o.y == ny and o.otype == otype and o.oid == oid)]
            mo = MapObject(nx, ny, owner, otype, oid, blevel)
            zmap.objects.append(mo)
            added_objs.append(mo)
    zmap.dirty = True
    return len(cells) + len(added_objs)

def compute_drag_extend_cells(game_dir: str, zmap, start_pos, end_pos, selected_tile: int, width_tiles: int = 2):
    x0, y0 = start_pos
    x1, y1 = end_pos
    w_span = max(1, min(10, int(width_tiles)))
    src_patch = {}
    for dy in range(w_span):
        for dx in range(w_span):
            sx = min(zmap.width - 1, max(0, x0 + dx))
            sy = min(zmap.height - 1, max(0, y0 + dy))
            src_patch[(dx, dy)] = int(zmap.get_tile(sx, sy))

    out = []
    if abs(x1 - x0) >= abs(y1 - y0):
        step = 1 if x1 >= x0 else -1
        for x in range(x0, x1 + step, step):
            pat_x = (x - x0) % w_span
            for dy in range(w_span):
                ny = y0 + dy
                if 0 <= x < zmap.width and 0 <= ny < zmap.height:
                    out.append((x, ny, src_patch[(pat_x, dy)]))
    else:
        step = 1 if y1 >= y0 else -1
        for y in range(y0, y1 + step, step):
            pat_y = (y - y0) % w_span
            for dx in range(w_span):
                nx = x0 + dx
                if 0 <= nx < zmap.width and 0 <= y < zmap.height:
                    out.append((nx, y, src_patch[(dx, pat_y)]))
    return out

def draw_stamp_ghost(screen, assets, stamp, tx: int, ty: int, tpx: float, itpx: int, top_h: int, cam_x: float, cam_y: float, zoom: float):
    if not stamp:
        return
    w, h = int(stamp.get("w", 1)), int(stamp.get("h", 1))
    for item in stamp.get("cells", []):
        dx, dy, tid = int(item[0]), int(item[1]), int(item[2])
        sx = int(round((tx + dx) * tpx - cam_x))
        sy = int(round(top_h + (ty + dy) * tpx - cam_y))
        ts = assets.get_scaled_tile(tid, itpx)
        if ts:
            g = ts.copy()
            g.set_alpha(185)
            screen.blit(g, (sx, sy))
    for item in stamp.get("objs", []):
        dx, dy, otype, oid = int(item[0]), int(item[1]), int(item[2]), int(item[3])
        owner = int(item[4]) if len(item) > 4 else 0
        sx = int(round((tx + dx) * tpx - cam_x))
        sy = int(round(top_h + (ty + dy) * tpx - cam_y))
        spr = assets.get_object_sprite(otype, oid, owner, 0, 0)
        if spr:
            sw = max(4, int(round(spr.get_width() * zoom)))
            sh = max(4, int(round(spr.get_height() * zoom)))
            gs = pygame.transform.scale(spr, (sw, sh)).copy()
            gs.set_alpha(190)
            screen.blit(gs, (sx, sy))
        else:
            pygame.draw.rect(screen, (80, 240, 160), (sx + 2, sy + 2, max(4, itpx - 4), max(4, itpx - 4)), 2)
    rx = int(round(tx * tpx - cam_x))
    ry = int(round(top_h + ty * tpx - cam_y))
    pygame.draw.rect(screen, (90, 255, 160), (rx, ry, int(w * tpx), int(h * tpx)), 2)

def mirror_stamp(stamp, axis="H"):
    if not stamp:
        return None
    w, h = int(stamp.get("w", 1)), int(stamp.get("h", 1))
    new_cells = []
    for item in stamp.get("cells", []):
        dx, dy, tid = int(item[0]), int(item[1]), int(item[2])
        nx = (w - 1 - dx) if axis == "H" else dx
        ny = (h - 1 - dy) if axis == "V" else dy
        new_cells.append([nx, ny, tid])
    new_objs = []
    for item in stamp.get("objs", []):
        dx, dy, otype, oid = int(item[0]), int(item[1]), int(item[2]), int(item[3])
        owner = int(item[4]) if len(item) > 4 else 0
        blevel = int(item[5]) if len(item) > 5 else 0
        nx = (w - 1 - dx) if axis == "H" else dx
        ny = (h - 1 - dy) if axis == "V" else dy
        if axis == "V" and otype == 2 and oid in (0, 1):
            oid = 1 if oid == 0 else 0
        new_objs.append([nx, ny, otype, oid, owner, blevel])
    return {"w": w, "h": h, "cells": new_cells, "objs": new_objs}

def draw_tool_icon(screen, kind, rect):
    cx, cy = rect.centerx, rect.centery
    col = (245, 248, 252)
    if kind == "tile":
        pygame.draw.rect(screen, col, (cx - 6, cy - 6, 12, 12), 2)
        pygame.draw.line(screen, col, (cx - 6, cy), (cx + 6, cy), 1)
        pygame.draw.line(screen, col, (cx, cy - 6), (cx, cy + 6), 1)
    elif kind == "object":
        pygame.draw.polygon(screen, (255, 210, 70), [(cx, cy - 7), (cx + 6, cy - 1), (cx + 4, cy + 6), (cx - 4, cy + 6), (cx - 6, cy - 1)], 2)
    elif kind == "zone":
        pygame.draw.rect(screen, (255, 225, 80), (cx - 7, cy - 5, 14, 10), 2)
    elif kind == "inspect":
        pygame.draw.circle(screen, (90, 210, 255), (cx - 2, cy - 2), 5, 2)
        pygame.draw.line(screen, (90, 210, 255), (cx + 2, cy + 2), (cx + 6, cy + 6), 2)
    elif kind == "select":
        for ox in (-6, 2):
            pygame.draw.line(screen, (80, 245, 255), (cx + ox, cy - 6), (cx + ox + 4, cy - 6), 2)
            pygame.draw.line(screen, (80, 245, 255), (cx + ox, cy + 6), (cx + ox + 4, cy + 6), 2)
        for oy in (-6, 2):
            pygame.draw.line(screen, (80, 245, 255), (cx - 6, cy + oy), (cx - 6, cy + oy + 4), 2)
            pygame.draw.line(screen, (80, 245, 255), (cx + 6, cy + oy), (cx + 6, cy + oy + 4), 2)
    elif kind == "extend":
        pygame.draw.line(screen, (110, 255, 140), (cx - 7, cy), (cx + 7, cy), 3)
        pygame.draw.polygon(screen, (110, 255, 140), [(cx + 8, cy), (cx + 3, cy - 4), (cx + 3, cy + 4)])
        pygame.draw.polygon(screen, (110, 255, 140), [(cx - 8, cy), (cx - 3, cy - 4), (cx - 3, cy + 4)])

def paint_autotile_at(game_dir: str, zmap, tx: int, ty: int, kind: str = "road", brush_size: int = 1):
    tinfo = get_planet_tileinfo(game_dir, zmap.planet_id)
    road_tab, bg, water_pack, _, _, _ = _extrair_setores_reais(game_dir, zmap.planet_id)
    tab8, tab4, top_r = road_tab
    wtab8, top_w, water_set = water_pack
    base_g = bg.most_common(1)[0][0] if bg else 0

    half = brush_size // 2
    painted = set()
    for dy in range(-half, half + 1):
        for dx in range(-half, half + 1):
            nx, ny = tx + dx, ty + dy
            if 0 <= nx < zmap.width and 0 <= ny < zmap.height:
                painted.add((nx, ny))
                if kind == "road":
                    zmap.set_tile(nx, ny, top_r)
                elif kind == "water" and top_w >= 0:
                    zmap.set_tile(nx, ny, top_w)
                elif kind == "ground":
                    zmap.set_tile(nx, ny, base_g)

    dirs8 = [(0,-1,1),(1,-1,2),(1,0,4),(1,1,8),(0,1,16),(-1,1,32),(-1,0,64),(-1,-1,128)]
    dirs4 = [(0,-1,1),(1,0,2),(0,1,4),(-1,0,8)]

    def is_road(x, y):
        if not (0 <= x < zmap.width and 0 <= y < zmap.height):
            return False
        t = zmap.get_tile(x, y)
        return bool(tinfo.get(t, {}).get("road"))

    def is_water(x, y):
        if not (0 <= x < zmap.width and 0 <= y < zmap.height):
            return False
        t = zmap.get_tile(x, y)
        return bool(tinfo.get(t, {}).get("water")) or (t in water_set)

    to_update = set()
    for (px, py) in painted:
        for oy in range(-2, 3):
            for ox in range(-2, 3):
                nx, ny = px + ox, py + oy
                if 0 <= nx < zmap.width and 0 <= ny < zmap.height:
                    to_update.add((nx, ny))

    for (ux, uy) in to_update:
        if is_road(ux, uy):
            m8 = sum(b for dx, dy, b in dirs8 if is_road(ux + dx, uy + dy))
            m4 = sum(b for dx, dy, b in dirs4 if is_road(ux + dx, uy + dy))
            zmap.set_tile(ux, uy, int(tab8.get(m8, tab4.get(m4, top_r))))
        elif is_water(ux, uy) and top_w >= 0:
            m8 = sum(b for dx, dy, b in dirs8 if is_water(ux + dx, uy + dy))
            zmap.set_tile(ux, uy, int(wtab8.get(m8, top_w)))

def lint_map(game_dir: str, zmap):
    tinfo = get_planet_tileinfo(game_dir, zmap.planet_id)
    issues = []
    markers = []

    forts_t1 = [o for o in zmap.objects if o.otype == 2 and o.oid in (0, 1) and o.owner == 1]
    forts_t2 = [o for o in zmap.objects if o.otype == 2 and o.oid in (0, 1) and o.owner == 2]
    if not forts_t1:
        issues.append("[CRITICO] Falta Forte da Equipe 1 (Red).")
    if not forts_t2:
        issues.append("[CRITICO] Falta Forte da Equipe 2 (Blue).")

    flags = [o for o in zmap.objects if o.otype == 7 and o.oid == 0]
    if not zmap.zones:
        issues.append("[AVISO] O mapa nao possui nenhuma Zona territorial.")
    for zi, z in enumerate(zmap.zones):
        z_flags = [f for f in flags if z.x <= f.x < z.x + z.w and z.y <= f.y < z.y + z.h]
        if len(z_flags) == 0:
            issues.append(f"[AVISO] Zona Z{zi} ({z.x},{z.y}) esta sem Bandeira.")
            markers.append((z.x + z.w // 2, z.y + z.h // 2))
        elif len(z_flags) > 1:
            issues.append(f"[AVISO] Zona Z{zi} possui {len(z_flags)} bandeiras (recomendado: 1).")
            for f in z_flags[1:]:
                markers.append((f.x, f.y))

    for o in zmap.objects:
        if o.otype == 2 and o.oid in (6, 7):
            continue
        if o.otype == 7 and o.oid == 1:
            continue
        tid = zmap.get_tile(o.x, o.y)
        ti = tinfo.get(tid, {})
        if ti.get("water") or not ti.get("passable", True):
            issues.append(f"[ALERTA] Objeto (tipo {o.otype}, id {o.oid}) em ({o.x},{o.y}) sobre agua/bloqueio.")
            markers.append((o.x, o.y))

    return issues, markers
