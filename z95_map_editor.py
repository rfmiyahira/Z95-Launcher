import os
import sys
import argparse
import tkinter as tk
from tkinter import filedialog, simpledialog, messagebox
import pygame

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

from z95_map_core import (
    ZodMap, ZoneRect, MapObject, UndoStack, PLANETS, OWNERS,
    OBJ_BUILDING, OBJ_MAP_ITEM,
)
from z95_map_assets import AssetBank, OBJECT_CATALOG, CATALOG_LABELS, TEAM_COLORS
from z95_prefab_editor import carregar_prefabs, salvar_prefabs
from z95_editor_ext import build_stamp_from_rect, apply_stamp_at, compute_drag_extend_cells, draw_stamp_ghost, mirror_stamp, draw_tool_icon, paint_autotile_at, lint_map

try:
    from z95_minimap_gen import renderizar_mapa_hd
except Exception:
    renderizar_mapa_hd = None



EDITOR_I18N = {
    "PT-BR": {
        "new": "Novo", "open": "Abrir", "save": "Salvar", "saveas": "SalvarComo",
        "undo": "Undo", "redo": "Redo", "t_tile": "1:Tile", "t_obj": "2:Obj",
        "t_zone": "3:Zona", "t_info": "4:Info", "t_sel": "5:Sel", "t_ext": "6:Ext",
        "grid": "Grade", "zones": "Zonas", "objs": "Objs", "col": "Colisao", "help": "Ajuda",
        "layer": "Camada:", "l_all": "Tudo", "l_terr": "Terr", "l_obj": "Objs", "l_zone": "Zona",
        "copy": "Copiar", "paste": "Colar", "dup": "Duplicar", "del": "Excluir",
        "tab_tiles": "Tiles", "tab_objs": "Objetos", "tab_stamps": "Carimbos", "tab_info": "Info",
        "brush": "Pincel:", "team": "Time:", "level": "Nivel:", "ro_badge": "MODO TATICO (SOMENTE LEITURA)",
    },
    "EN": {
        "new": "New", "open": "Open", "save": "Save", "saveas": "SaveAs",
        "undo": "Undo", "redo": "Redo", "t_tile": "1:Tile", "t_obj": "2:Obj",
        "t_zone": "3:Zone", "t_info": "4:Info", "t_sel": "5:Sel",
        "grid": "Grid", "zones": "Zones", "objs": "Objs", "col": "Collsn", "help": "Help",
        "layer": "Layer:", "l_all": "All", "l_terr": "Terr", "l_obj": "Objs", "l_zone": "Zone",
        "copy": "Copy", "paste": "Paste", "dup": "Duplic", "del": "Delete",
        "tab_tiles": "Tiles", "tab_objs": "Objects", "tab_info": "Info",
        "brush": "Brush:", "team": "Team:", "level": "Level:", "ro_badge": "TACTICAL VIEW (READ-ONLY)",
    },
    "ES": {
        "new": "Nuevo", "open": "Abrir", "save": "Guardar", "saveas": "GuardarC",
        "undo": "Desh", "redo": "Reh", "t_tile": "1:Tile", "t_obj": "2:Obj",
        "t_zone": "3:Zona", "t_info": "4:Info", "t_sel": "5:Sel", "t_ext": "6:Ext",
        "grid": "Reja", "zones": "Zonas", "objs": "Objs", "col": "Colis", "help": "Ayuda",
        "layer": "Capa:", "l_all": "Todo", "l_terr": "Terr", "l_obj": "Objs", "l_zone": "Zona",
        "copy": "Copiar", "paste": "Pegar", "dup": "Duplic", "del": "Borrar",
        "tab_tiles": "Tiles", "tab_objs": "Objetos", "tab_stamps": "Carimbos", "tab_info": "Info",
        "brush": "Pincel:", "team": "Equipo:", "level": "Nivel:", "ro_badge": "MODO TACTICO (SOLO LECTURA)",
    },
    "DE": {
        "new": "Neu", "open": "Offnen", "save": "Speich", "saveas": "SpUnter",
        "undo": "Zuruck", "redo": "Wieder", "t_tile": "1:Tile", "t_obj": "2:Obj",
        "t_zone": "3:Zone", "t_info": "4:Info", "t_sel": "5:Ausw",
        "grid": "Raster", "zones": "Zonen", "objs": "Objs", "col": "Kollis", "help": "Hilfe",
        "layer": "Ebene:", "l_all": "Alle", "l_terr": "Terr", "l_obj": "Objs", "l_zone": "Zone",
        "copy": "Kopier", "paste": "Einfug", "dup": "Dupliz", "del": "Losch",
        "tab_tiles": "Tiles", "tab_objs": "Objekte", "tab_info": "Info",
        "brush": "Pinsel:", "team": "Team:", "level": "Stufe:", "ro_badge": "TAKTISCHE ANSICHT (SCHREIBGESCHUTZT)",
    },
    "IT": {
        "new": "Nuovo", "open": "Apri", "save": "Salva", "saveas": "SalvaC",
        "undo": "Annulla", "redo": "Ripeti", "t_tile": "1:Tile", "t_obj": "2:Ogg",
        "t_zone": "3:Zona", "t_info": "4:Info", "t_sel": "5:Sel", "t_ext": "6:Ext",
        "grid": "Grig", "zones": "Zone", "objs": "Ogg", "col": "Collis", "help": "Aiuto",
        "layer": "Liv:", "l_all": "Tutto", "l_terr": "Terr", "l_obj": "Ogg", "l_zone": "Zona",
        "copy": "Copia", "paste": "Incolla", "dup": "Duplic", "del": "Elimina",
        "tab_tiles": "Tile", "tab_objs": "Oggetti", "tab_info": "Info",
        "brush": "Penn:", "team": "Squad:", "level": "Liv:", "ro_badge": "VISTA TATTICA (SOLA LETTURA)",
    },
    "FR": {
        "new": "Nouv", "open": "Ouvrir", "save": "Sauver", "saveas": "SauvSous",
        "undo": "Annul", "redo": "Refaire", "t_tile": "1:Tuile", "t_obj": "2:Obj",
        "t_zone": "3:Zone", "t_info": "4:Info", "t_sel": "5:Sel",
        "grid": "Grille", "zones": "Zones", "objs": "Objs", "col": "Collis", "help": "Aide",
        "layer": "Calque:", "l_all": "Tout", "l_terr": "Terr", "l_obj": "Objs", "l_zone": "Zone",
        "copy": "Copier", "paste": "Coller", "dup": "Dupliq", "del": "Suppr",
        "tab_tiles": "Tuiles", "tab_objs": "Objets", "tab_info": "Info",
        "brush": "Pinc:", "team": "Equipe:", "level": "Niv:", "ro_badge": "VUE TACTIQUE (LECTURE SEULE)",
    },
    "RU": {
        "new": "Nov", "open": "Otkr", "save": "Sohr", "saveas": "SohrKak",
        "undo": "Otmen", "redo": "Povt", "t_tile": "1:Tayl", "t_obj": "2:Obk",
        "t_zone": "3:Zona", "t_info": "4:Info", "t_sel": "5:Vyd",
        "grid": "Setka", "zones": "Zony", "objs": "Obk", "col": "Kolliz", "help": "Pomosh",
        "layer": "Sloy:", "l_all": "Vse", "l_terr": "Terr", "l_obj": "Obk", "l_zone": "Zona",
        "copy": "Kopir", "paste": "Vstav", "dup": "Dubl", "del": "Udalit",
        "tab_tiles": "Tayly", "tab_objs": "Obekty", "tab_info": "Info",
        "brush": "Kist:", "team": "Kom:", "level": "Urov:", "ro_badge": "TAKTICHESKIY REZHIM",
    },
}


class MapEditorApp:
    def __init__(self, game_dir: str, map_path=None, readonly: bool = False, lang: str = "PT-BR", embed_size=None, state_file: str = ""):
        self.game_dir = game_dir
        self.readonly = readonly
        self.lang = lang

        pygame.init()
        self.embed_mode = bool(embed_size)
        self.state_file = state_file
        self._last_state_txt = ""
        if embed_size:
            self.win_w, self.win_h = embed_size
            self.screen = pygame.display.set_mode((self.win_w, self.win_h), pygame.NOFRAME)
        else:
            self.win_w, self.win_h = 1360, 820
            self.screen = pygame.display.set_mode((self.win_w, self.win_h), pygame.RESIZABLE)
        self.clock = pygame.time.Clock()
        self.font = pygame.font.SysFont("Consolas", 14)
        self.font_bold = pygame.font.SysFont("Consolas", 14, bold=True)
        self.font_lg = pygame.font.SysFont("Consolas", 16, bold=True)

        self.assets = AssetBank(game_dir)
        self.undo_stack = UndoStack(max_steps=50)
        self.zmap = None

        self.top_h = 0 if self.embed_mode else 44
        self.panel_w = 0 if readonly else 340
        self.zoom = 1.5
        self.cam_x = 0.0
        self.cam_y = 0.0
        self.panning = False
        self.pan_start = (0.0, 0.0)

        self.tool = "inspect" if readonly else "tile"
        self.active_layer = "all"  # all | terrain | objects | zones
        self.selected_objects = []
        self.clipboard_objects = []
        self.sel_drag_start = None
        self.sel_rect = None
        self.clipboard_stamp = None
        self.active_stamp = None
        self.extend_drag_start = None
        self.extend_width = 2
        self.stamp_scroll = 0
        self.selected_stamp_idx = -1
        self.moving_selection = False
        self.move_last_tile = None
        self.palette_tab = "info" if readonly else "tiles"
        self.selected_tile = 0
        self.random_tiles = []
        self.auto_tile_mode = None
        self.lint_markers = []
        self.brush_size = 1
        self.selected_obj_idx = 0
        self.selected_team = 1
        self.selected_blevel = 0
        self.tile_scroll = 0
        self.obj_scroll = 0

        self.show_grid = False if (readonly or embed_size) else True
        self.show_zones = False if embed_size else True
        self.show_objects = True
        self.show_passability = False

        self.painting = False
        self.zone_drag_start = None
        self.inspected_obj = None
        self.status_msg = "Pronto."
        self.buttons = []

        if map_path and os.path.exists(map_path):
            self.load_map(map_path)
            if self.readonly and self.zmap:
                fit_z = min((self.win_w - 40) / max(1, self.zmap.width * 16), (self.win_h - 40) / max(1, self.zmap.height * 16))
                self.zoom = max(0.5, min(2.0, fit_z))
                self.cam_x = (self.zmap.width * 16 * self.zoom - self.win_w) * 0.5
                self.cam_y = (self.zmap.height * 16 * self.zoom - (self.win_h - self.top_h)) * 0.5
        else:
            self.zmap = ZodMap.new_from_blank(self.game_dir, 0, 64, 86, "CUSTOM_MAP")
            self.assets.ensure_planet(self.zmap.planet_id)
            self._update_title()

    def tr(self, key: str) -> str:
        d = EDITOR_I18N.get(self.lang.upper(), EDITOR_I18N["EN"])
        return d.get(key, EDITOR_I18N["EN"].get(key, key))

    def _update_title(self):
        fname = os.path.basename(self.zmap.filepath) if self.zmap.filepath else "Novo Mapa"
        star = "*" if (self.zmap.dirty and not self.readonly) else ""
        mode = " [SOMENTE LEITURA]" if self.readonly else ""
        pygame.display.set_caption(f"Z95 Map Editor - {fname}{star}{mode}")

    def load_map(self, path: str):
        self.zmap = ZodMap.load(path)
        self.assets.ensure_planet(self.zmap.planet_id)
        self.undo_stack = UndoStack(max_steps=50)
        self.cam_x, self.cam_y = 0.0, 0.0
        self.inspected_obj = None
        self.status_msg = f"Aberto: {os.path.basename(path)} ({self.zmap.width}x{self.zmap.height})"
        self._update_title()

    def _export_minimap(self, map_path: str):
        if not renderizar_mapa_hd:
            return
        try:
            im = renderizar_mapa_hd(self.game_dir, map_path)
            if im:
                out_dir = os.path.join(self.game_dir, "img", "minimaps")
                os.makedirs(out_dir, exist_ok=True)
                stem = os.path.splitext(os.path.basename(map_path))[0]
                im.save(os.path.join(out_dir, f"{stem}.png"))
        except Exception as e:
            self.status_msg = f"Salvo (aviso minimapa: {e})"

    def save_map(self, save_as: bool = False):
        if self.readonly:
            return
        target = self.zmap.filepath
        if save_as or not target:
            root = tk.Tk()
            root.withdraw()
            maps_dir = os.path.join(self.game_dir, "maps")
            os.makedirs(maps_dir, exist_ok=True)
            target = filedialog.asksaveasfilename(
                initialdir=maps_dir,
                defaultextension=".map",
                filetypes=[("Zod Map", "*.map")],
                initialfile=f"{self.zmap.name.lower().replace(' ', '_')}.map",
            )
            root.destroy()
            if not target:
                return
        saved = self.zmap.save(target)
        self.status_msg = f"Salvo: {os.path.basename(saved)}"
        self._update_title()
    def show_help(self):
        root = tk.Tk()
        root.withdraw()
        guia = (
            "Z95 MAP EDITOR - GUIA RAPIDO\n"
            "========================================\n"
            "1. NAVEGACAO E VISUALIZACAO\n"
            "  - Roda do Mouse : Zoom In / Zoom Out no cursor\n"
            "  - Espaco + Arrastar ou Botao do Meio : Mover camera\n"
            "  - Setas / Barras Laterais : Rolar vertical e horizontalmente\n"
            "  - Minimapa (canto inferior esquerdo) : Clique para saltar\n"
            "  - H : Mostrar/ocultar grade | Tab : Overlay de colisao\n\n"
            "2. FERRAMENTAS DE EDICAO (TECLAS 1 A 4)\n"
            "  - [1] Tile : Clique esquerdo pinta (pincel 1x1, 3x3, 5x5)\n"
            "               Alt + Clique : Conta-gotas de tile\n"
            "               G : Balde de preenchimento na area\n"
            "  - [2] Obj  : Escolha Time e Nivel na aba Objetos\n"
            "               Clique esquerdo insere | Clique direito remove\n"
            "  - [3] Zona : Clique e arraste para criar zona territorial\n"
            "               Clique direito dentro da zona para remover\n"
            "  - [4] Info : Clique para inspecionar tile, colisao e objeto\n\n"
            "3. ARQUIVOS E HISTORICO\n"
            "  - Ctrl+N : Novo mapa (a partir de blank_maps)\n"
            "  - Ctrl+O : Abrir .map | Ctrl+S : Salvar (+ minimapa PNG)\n"
            "  - Ctrl+Z : Desfazer | Ctrl+Y : Refazer | F1 : Esta ajuda"
        )
        messagebox.showinfo("Ajuda - Z95 Map Editor", guia, parent=root)
        root.destroy()

    def _set_layer(self, layer: str):
        self.active_layer = layer
        if layer == "terrain":
            self.tool = "tile"; self.palette_tab = "tiles"
        elif layer == "objects":
            self.tool = "object"; self.palette_tab = "objects"
        elif layer == "zones":
            self.tool = "zone"
        self.status_msg = f"Camada ativa: {layer.upper()}"

    def _copy_selection(self):
        if getattr(self, "sel_rect", None):
            self.clipboard_stamp = build_stamp_from_rect(self.zmap, self.sel_rect, strip_bg=False)
            self.status_msg = f"Area {self.clipboard_stamp['w']}x{self.clipboard_stamp['h']} copiada (Ctrl+V para colar)."
            return
        if not self.selected_objects:
            self.status_msg = "Selecione uma area ou objeto primeiro."
            return
        min_x, min_y = min(o.x for o in self.selected_objects), min(o.y for o in self.selected_objects)
        max_x, max_y = max(o.x for o in self.selected_objects), max(o.y for o in self.selected_objects)
        self.clipboard_stamp = {"w": max_x - min_x + 1, "h": max_y - min_y + 1, "cells": [], "objs": [[o.x - min_x, o.y - min_y, o.otype, o.oid, o.owner, o.blevel] for o in self.selected_objects]}
        self.status_msg = f"{len(self.selected_objects)} objeto(s) copiado(s)."

    def _paste_clipboard(self, target_tx: int, target_ty: int):
        if not getattr(self, "clipboard_stamp", None):
            self.status_msg = "Area de transferencia vazia."
            return
        self.active_stamp = self.clipboard_stamp
        self.tool = "stamp"
        self.status_msg = "Modo Colar ativo: clique no mapa para carimbar (Dir/Esc cancela)."

    def _save_selection_as_prefab(self):
        if not getattr(self, "sel_rect", None):
            self.status_msg = "Use [5:Sel] e arraste um retangulo no mapa primeiro."
            return
        root = tk.Tk(); root.withdraw()
        nome = simpledialog.askstring("Salvar Carimbo", "Nome do Carimbo (Prefab):", parent=root)
        cat = simpledialog.askstring("Categoria", "Categoria (Rio, Falesia, Lago, Ruina):", initialvalue="Detalhe / Ruina", parent=root)
        root.destroy()
        if not nome: return
        st = build_stamp_from_rect(self.zmap, self.sel_rect, strip_bg=True)
        lst = carregar_prefabs(self.game_dir)
        lst.append({"nome": nome.strip(), "categoria": (cat or "Detalhe / Ruina").strip(), "planet_id": int(self.zmap.planet_id), "origem": os.path.basename(self.zmap.filepath) if self.zmap.filepath else "editor.map", "w": st["w"], "h": st["h"], "cells": st["cells"], "objs": st["objs"]})
        salvar_prefabs(self.game_dir, lst)
        self.palette_tab = "stamps"
        self.status_msg = f"Carimbo '{nome.strip()}' ({st['w']}x{st['h']}) salvo!"

    def _duplicate_selection(self):
        if not self.selected_objects:
            return
        self._copy_selection()
        min_x = min(o.x for o in self.selected_objects)
        min_y = min(o.y for o in self.selected_objects)
        self._paste_clipboard(min_x + 2, min_y + 2)

    def _delete_selection(self):
        if not self.selected_objects:
            return
        self.undo_stack.push(self.zmap)
        cnt = len(self.selected_objects)
        sel_ids = {id(o) for o in self.selected_objects}
        self.zmap.objects = [o for o in self.zmap.objects if id(o) not in sel_ids]
        self.selected_objects.clear()
        self.zmap.dirty = True
        self._update_title()
        self.status_msg = f"{cnt} objeto(s) excluido(s)."

    def dialog_new(self):
        if self.readonly:
            return
        root = tk.Tk()
        root.withdraw()
        p_str = simpledialog.askstring("Novo Mapa", "Planeta (0=Desert, 1=Volcanic, 2=Arctic, 3=Jungle, 4=City):", initialvalue="0", parent=root)
        if p_str is None:
            root.destroy()
            return
        sz_str = simpledialog.askstring("Dimensoes", "Largura x Altura (ex: 64x86, 80x80, 100x120, 128x128):", initialvalue="80x80", parent=root)
        nm_str = simpledialog.askstring("Nome Interno", "Nome do mapa (ASCII):", initialvalue="CUSTOM_BATTLE", parent=root)
        root.destroy()
        try:
            pid = max(0, min(4, int(p_str.strip())))
            w_s, h_s = sz_str.lower().replace(" ", "").split("x")
            w = max(32, min(256, int(w_s)))
            h = max(32, min(256, int(h_s)))
            self.zmap = ZodMap.new_from_blank(self.game_dir, pid, w, h, (nm_str or "CUSTOM_MAP").strip())
            self.assets.ensure_planet(self.zmap.planet_id)
            self.undo_stack = UndoStack(max_steps=50)
            self.cam_x, self.cam_y = 0.0, 0.0
            self.status_msg = f"Novo mapa {w}x{h} ({PLANETS[pid]})."
            self._update_title()
        except Exception as e:
            self.status_msg = f"Erro ao criar: {e}"

    def dialog_open(self):
        root = tk.Tk()
        root.withdraw()
        fp = filedialog.askopenfilename(initialdir=os.path.join(self.game_dir, "maps"), filetypes=[("Zod Map", "*.map")])
        root.destroy()
        if fp:
            self.load_map(fp)

    def screen_to_tile(self, sx: int, sy: int):
        view_w = self.win_w - self.panel_w
        if sx < 0 or sx >= view_w or sy < self.top_h or sy >= self.win_h:
            return None
        tpx = 16.0 * self.zoom
        tx = int((sx + self.cam_x) // tpx)
        ty = int((sy - self.top_h + self.cam_y) // tpx)
        if 0 <= tx < self.zmap.width and 0 <= ty < self.zmap.height:
            return (tx, ty)
        return None

    def _paint_brush(self, tx: int, ty: int):
        if getattr(self, "auto_tile_mode", None):
            paint_autotile_at(self.game_dir, self.zmap, tx, ty, self.auto_tile_mode, self.brush_size)
            self._update_title()
            return
        import random
        pool = getattr(self, "random_tiles", None) or [self.selected_tile]
        half = self.brush_size // 2
        for dy in range(-half, half + 1):
            for dx in range(-half, half + 1):
                self.zmap.set_tile(tx + dx, ty + dy, random.choice(pool))
        self._update_title()

    def _run_lint(self):
        issues, markers = lint_map(self.game_dir, self.zmap)
        self.lint_markers = markers
        root = tk.Tk(); root.withdraw()
        if not issues:
            messagebox.showinfo("Validacao Tatica (Lint)", "Nenhum problema encontrado! O mapa esta pronto para batalha.", parent=root)
            self.status_msg = "Lint OK: 0 problemas."
        else:
            msg = f"Foram encontrados {len(issues)} ponto(s) de atencao:\n\n" + "\n".join(issues[:18])
            messagebox.showwarning("Validacao Tatica (Lint)", msg, parent=root)
            self.status_msg = f"Lint: {len(issues)} alerta(s) marcados no mapa."
        root.destroy()

    def _place_object(self, tx: int, ty: int):
        otype, oid, label, _, def_bl = OBJECT_CATALOG[self.selected_obj_idx]
        self.undo_stack.push(self.zmap)
        self.zmap.objects = [
            o for o in self.zmap.objects
            if not (o.x == tx and o.y == ty and o.otype == otype and o.oid == oid)
        ]
        bl = self.selected_blevel if otype == OBJ_BUILDING else def_bl
        self.zmap.objects.append(MapObject(tx, ty, self.selected_team, otype, oid, bl))
        self.zmap.dirty = True
        self.status_msg = f"Inserido {label} em ({tx},{ty})."
        self._update_title()

    def _remove_object(self, tx: int, ty: int):
        for i in range(len(self.zmap.objects) - 1, -1, -1):
            o = self.zmap.objects[i]
            if abs(o.x - tx) <= 1 and abs(o.y - ty) <= 1:
                self.undo_stack.push(self.zmap)
                rem = self.zmap.objects.pop(i)
                self.zmap.dirty = True
                self.status_msg = f"Removido {CATALOG_LABELS.get((rem.otype, rem.oid), 'Obj')}."
                self._update_title()
                return

    def _inspect_at(self, tx: int, ty: int):
        tid = self.zmap.get_tile(tx, ty)
        ok = self.assets.tile_passable[tid] if tid < len(self.assets.tile_passable) else True
        self.inspected_obj = next((o for o in self.zmap.objects if abs(o.x - tx) <= 1 and abs(o.y - ty) <= 1), None)
        self.palette_tab = "info"
        self.status_msg = f"Tile ({tx},{ty}) ID={tid} [{'Livre' if ok else 'Bloqueado'}]"

    def get_vscroll_rects(self):
        view_w = self.win_w - self.panel_w
        view_h = self.win_h - self.top_h
        map_h_px = self.zmap.height * 16.0 * self.zoom
        if self.embed_mode or map_h_px <= view_h:
            return None, None
        sb_w = 14
        track = pygame.Rect(view_w - sb_w, self.top_h, sb_w, view_h)
        ratio = max(0.08, min(1.0, view_h / map_h_px))
        thumb_h = max(28, int(view_h * ratio))
        max_cam_y = max(1.0, map_h_px - view_h)
        norm_y = max(0.0, min(1.0, self.cam_y / max_cam_y))
        thumb_y = self.top_h + int((view_h - thumb_h) * norm_y)
        thumb = pygame.Rect(view_w - sb_w + 2, thumb_y, sb_w - 4, thumb_h)
        return track, thumb

    def get_hscroll_rects(self):
        view_w = self.win_w - self.panel_w - 14
        view_h = self.win_h - self.top_h - (0 if self.readonly else 24)
        map_w_px = self.zmap.width * 16.0 * self.zoom
        if self.embed_mode or map_w_px <= view_w:
            return None, None
        sb_h = 14
        y0 = self.top_h + view_h - sb_h
        track = pygame.Rect(0, y0, view_w, sb_h)
        ratio = max(0.08, min(1.0, view_w / map_w_px))
        thumb_w = max(28, int(view_w * ratio))
        max_cam_x = max(1.0, map_w_px - view_w)
        norm_x = max(0.0, min(1.0, self.cam_x / max_cam_x))
        thumb_x = int((view_w - thumb_w) * norm_x)
        thumb = pygame.Rect(thumb_x, y0 + 2, thumb_w, sb_h - 4)
        return track, thumb

    def get_minimap_rect(self):
        if not self.zmap:
            return None
        max_s = 160
        asp = self.zmap.width / max(1, self.zmap.height)
        mw, mh = (max_s, int(max_s / asp)) if asp >= 1.0 else (int(max_s * asp), max_s)
        return pygame.Rect(14, self.win_h - mh - 34, mw, mh)
    def handle_events(self):
        for ev in pygame.event.get():
            if ev.type == pygame.QUIT:
                if self.zmap and self.zmap.dirty and not self.readonly:
                    root = tk.Tk()
                    root.withdraw()
                    ans = messagebox.askyesnocancel("Alteracoes nao salvas", "Salvar mapa antes de sair?")
                    root.destroy()
                    if ans is None:
                        continue
                    if ans is True:
                        self.save_map(False)
                return False

            elif ev.type == pygame.VIDEORESIZE:
                self.win_w, self.win_h = max(960, ev.w), max(620, ev.h)
                self.screen = pygame.display.set_mode((self.win_w, self.win_h), pygame.RESIZABLE)

            elif ev.type == pygame.KEYDOWN:
                mods = pygame.key.get_mods()
                ctrl = bool(mods & pygame.KMOD_CTRL)
                if ctrl and ev.key == pygame.K_s:
                    self.save_map(bool(mods & pygame.KMOD_SHIFT))
                elif ctrl and ev.key == pygame.K_o:
                    self.dialog_open()
                elif ctrl and ev.key == pygame.K_n:
                    self.dialog_new()
                elif ctrl and ev.key == pygame.K_z and not self.readonly:
                    if self.undo_stack.undo(self.zmap):
                        self.status_msg = "Desfeito (Ctrl+Z)."
                        self._update_title()
                elif ctrl and ev.key == pygame.K_y and not self.readonly:
                    if self.undo_stack.redo(self.zmap):
                        self.status_msg = "Refeito (Ctrl+Y)."
                        self._update_title()
                elif ev.key == pygame.K_g and not self.readonly and self.tool == "tile":
                    pos = self.screen_to_tile(*pygame.mouse.get_pos())
                    if pos:
                        self.undo_stack.push(self.zmap)
                        if self.zmap.flood_fill(pos[0], pos[1], self.selected_tile):
                            self._update_title()
                elif ev.key == pygame.K_1 and not self.readonly:
                    self.tool = "tile"; self.palette_tab = "tiles"
                elif ev.key == pygame.K_2 and not self.readonly:
                    self.tool = "object"; self.palette_tab = "objects"
                elif ev.key == pygame.K_3 and not self.readonly:
                    self.tool = "zone"
                elif ev.key == pygame.K_4:
                    self.tool = "inspect"; self.palette_tab = "info"
                elif ev.key == pygame.K_5 and not self.readonly:
                    self.tool = "select"
                elif ev.key == pygame.K_6 and not self.readonly:
                    self.tool = "extend"
                elif ev.key == pygame.K_x and not self.readonly and getattr(self, "active_stamp", None):
                    self.active_stamp = mirror_stamp(self.active_stamp, "H"); self.status_msg = "Carimbo espelhado Horizontalmente (X)."
                elif ev.key == pygame.K_y and not ctrl and not self.readonly and getattr(self, "active_stamp", None):
                    self.active_stamp = mirror_stamp(self.active_stamp, "V"); self.status_msg = "Carimbo espelhado Verticalmente (Y)."
                elif ev.key == pygame.K_ESCAPE:
                    self.active_stamp = None
                    if self.tool == "stamp": self.tool = "select"
                elif ctrl and ev.key == pygame.K_c and not self.readonly:
                    self._copy_selection()
                elif ctrl and ev.key == pygame.K_v and not self.readonly:
                    pos = self.screen_to_tile(*pygame.mouse.get_pos())
                    if pos:
                        self._paste_clipboard(pos[0], pos[1])
                elif ctrl and ev.key == pygame.K_d and not self.readonly:
                    self._duplicate_selection()
                elif ev.key in (pygame.K_DELETE, pygame.K_BACKSPACE) and not self.readonly:
                    self._delete_selection()
                elif ev.key == pygame.K_h:
                    self.show_grid = not self.show_grid
                elif ev.key == pygame.K_TAB:
                    self.show_passability = not self.show_passability
                elif ev.key == pygame.K_F1:
                    self.show_help()

            elif ev.type == pygame.MOUSEWHEEL and not self.embed_mode:
                mx, my = pygame.mouse.get_pos()
                if mx < self.win_w - self.panel_w and my > self.top_h:
                    old_z = self.zoom
                    min_z = 0.15 if self.embed_mode else 0.4
                    self.zoom = max(min_z, min(4.0, self.zoom * (1.2 if ev.y > 0 else 1.0 / 1.2)))
                    if self.embed_mode and (mx <= 0 or my <= 0):
                        mx, my = self.win_w * 0.5, self.win_h * 0.5
                    wx = (mx + self.cam_x) / old_z
                    wy = (my - self.top_h + self.cam_y) / old_z
                    self.cam_x = wx * self.zoom - mx
                    self.cam_y = wy * self.zoom - (my - self.top_h)
                elif self.palette_tab == "tiles":
                    self.tile_scroll = max(0, self.tile_scroll - ev.y * 2)
                elif self.palette_tab == "objects":
                    self.obj_scroll = max(0, min(max(0, len(OBJECT_CATALOG) - 14), self.obj_scroll - ev.y * 2))
                elif self.palette_tab == "stamps":
                    self.stamp_scroll = max(0, self.stamp_scroll - ev.y * 2)

            elif ev.type == pygame.MOUSEBUTTONDOWN:
                mx, my = ev.pos
                hit = False
                for rect, cb in self.buttons:
                    if rect.collidepoint(mx, my):
                        cb()
                        hit = True
                        break
                if hit:
                    continue

                track, thumb = self.get_vscroll_rects()
                if track and track.collidepoint(mx, my):
                    self.vscroll_dragging = True
                    view_h = self.win_h - self.top_h
                    map_h_px = self.zmap.height * 16.0 * self.zoom
                    norm_y = max(0.0, min(1.0, (my - self.top_h - thumb.h * 0.5) / max(1.0, view_h - thumb.h)))
                    self.cam_y = norm_y * max(0.0, map_h_px - view_h)
                    continue

                htrack, hthumb = self.get_hscroll_rects()
                if htrack and htrack.collidepoint(mx, my):
                    self.hscroll_dragging = True
                    view_w = self.win_w - self.panel_w - 14
                    map_w_px = self.zmap.width * 16.0 * self.zoom
                    norm_x = max(0.0, min(1.0, (mx - hthumb.w * 0.5) / max(1.0, view_w - hthumb.w)))
                    self.cam_x = norm_x * max(0.0, map_w_px - view_w)
                    continue

                mm = self.get_minimap_rect()
                if mm and mm.collidepoint(mx, my):
                    rx = (mx - mm.x) / mm.w
                    ry = (my - mm.y) / mm.h
                    vw = self.win_w - self.panel_w
                    vh = self.win_h - self.top_h
                    self.cam_x = rx * (self.zmap.width * 16 * self.zoom) - vw / 2
                    self.cam_y = ry * (self.zmap.height * 16 * self.zoom) - vh / 2
                    continue

                if ev.button == 2 or (ev.button == 1 and pygame.key.get_pressed()[pygame.K_SPACE]):
                    self.panning = True
                    self.pan_start = (mx + self.cam_x, my + self.cam_y)
                    continue

                tpos = self.screen_to_tile(mx, my)
                if not tpos:
                    continue
                tx, ty = tpos

                if ev.button == 1:
                    if self.embed_mode:
                        self.panning = True
                        self.pan_start = (mx + self.cam_x, my + self.cam_y)
                    elif self.readonly or self.tool == "inspect":
                        self._inspect_at(tx, ty)
                    elif self.tool == "stamp" and getattr(self, "active_stamp", None):
                        self.undo_stack.push(self.zmap)
                        cnt = apply_stamp_at(self.zmap, self.active_stamp, tx, ty)
                        self._update_title()
                        self.status_msg = f"Carimbo aplicado ({cnt} itens)."
                    elif self.tool == "extend":
                        self.extend_drag_start = (tx, ty)
                    elif self.tool == "select":
                        hit_obj = next((o for o in reversed(self.zmap.objects) if abs(o.x - tx) <= 1 and abs(o.y - ty) <= 1), None)
                        shift = bool(pygame.key.get_mods() & pygame.KMOD_SHIFT)
                        if hit_obj:
                            if shift:
                                if hit_obj in self.selected_objects:
                                    self.selected_objects.remove(hit_obj)
                                else:
                                    self.selected_objects.append(hit_obj)
                            else:
                                if hit_obj not in self.selected_objects:
                                    self.selected_objects = [hit_obj]
                                self.undo_stack.push(self.zmap)
                                self.moving_selection = True
                                self.move_last_tile = (tx, ty)
                            self.status_msg = f"{len(self.selected_objects)} objeto(s) selecionado(s)."
                        else:
                            if not shift:
                                self.selected_objects.clear()
                            self.sel_drag_start = (tx, ty)
                    elif self.tool == "tile":
                        if self.active_layer not in ("all", "terrain"):
                            self.status_msg = "Camada Terreno bloqueada (mude para Todas ou Terreno)."
                            continue
                        if pygame.key.get_mods() & pygame.KMOD_ALT:
                            self.selected_tile = self.zmap.get_tile(tx, ty)
                            self.status_msg = f"Conta-gotas: Tile #{self.selected_tile}"
                        else:
                            self.undo_stack.push(self.zmap)
                            self.painting = True
                            self._paint_brush(tx, ty)
                    elif self.tool == "object":
                        if self.active_layer not in ("all", "objects"):
                            self.status_msg = "Camada Objetos bloqueada."
                            continue
                        self._place_object(tx, ty)
                    elif self.tool == "zone":
                        if self.active_layer not in ("all", "zones"):
                            self.status_msg = "Camada Zonas bloqueada."
                            continue
                        self.zone_drag_start = (tx, ty)

                elif ev.button == 3 and not self.readonly:
                    if self.tool == "stamp" or getattr(self, "active_stamp", None):
                        self.active_stamp = None; self.tool = "tile"; self.status_msg = "Modo carimbo cancelado."
                    elif self.tool in ("tile", "extend"):
                        self.extend_drag_start = (tx, ty)
                    elif self.tool == "object":
                        self._remove_object(tx, ty)
                    elif self.tool == "zone":
                        for i in range(len(self.zmap.zones) - 1, -1, -1):
                            z = self.zmap.zones[i]
                            if z.x <= tx < z.x + z.w and z.y <= ty < z.y + z.h:
                                self.undo_stack.push(self.zmap)
                                self.zmap.zones.pop(i)
                                self.zmap.dirty = True
                                self.status_msg = f"Zona #{i} removida."
                                self._update_title()
                                break

            elif ev.type == pygame.MOUSEBUTTONUP:
                if ev.button in (1, 2):
                    self.panning = False
                    self.painting = False
                    self.vscroll_dragging = False
                    self.hscroll_dragging = False
                    self.moving_selection = False
                if ev.button in (1, 3) and getattr(self, "extend_drag_start", None) and not self.readonly:
                    tpos = self.screen_to_tile(*ev.pos)
                    if tpos:
                        cells = compute_drag_extend_cells(self.game_dir, self.zmap, self.extend_drag_start, tpos, self.selected_tile, self.extend_width)
                        if cells:
                            self.undo_stack.push(self.zmap)
                            for cx, cy, ctid in cells: self.zmap.set_tile(cx, cy, ctid)
                            self._update_title()
                            self.status_msg = f"Estendido: {len(cells)} tiles."
                    self.extend_drag_start = None
                if ev.button == 1 and getattr(self, "sel_drag_start", None) and not self.readonly:
                    tpos = self.screen_to_tile(*ev.pos)
                    if tpos:
                        x0, y0 = self.sel_drag_start; x1, y1 = tpos
                        rx0, rx1 = min(x0, x1), max(x0, x1); ry0, ry1 = min(y0, y1), max(y0, y1)
                        self.sel_rect = (rx0, ry0, rx1, ry1)
                        self.selected_objects = [o for o in self.zmap.objects if rx0 <= o.x <= rx1 and ry0 <= o.y <= ry1]
                        self.status_msg = f"Selecao {rx1-rx0+1}x{ry1-ry0+1} + {len(self.selected_objects)} obj(s). Ctrl+C p/ copiar."
                    self.sel_drag_start = None
                if ev.button == 1 and self.zone_drag_start and not self.readonly:
                    tpos = self.screen_to_tile(*ev.pos)
                    if tpos:
                        x0, y0 = self.zone_drag_start
                        x1, y1 = tpos
                        zx, zy = min(x0, x1), min(y0, y1)
                        zw, zh = abs(x1 - x0) + 1, abs(y1 - y0) + 1
                        if zw >= 2 and zh >= 2:
                            self.undo_stack.push(self.zmap)
                            self.zmap.zones.append(ZoneRect(zx, zy, zw, zh))
                            self.zmap.dirty = True
                            self.status_msg = f"Zona criada: ({zx},{zy}) {zw}x{zh}"
                            self._update_title()
                    self.zone_drag_start = None

            elif ev.type == pygame.MOUSEMOTION:
                mx, my = ev.pos
                if getattr(self, "vscroll_dragging", False):
                    track, thumb = self.get_vscroll_rects()
                    if track and thumb:
                        view_h = self.win_h - self.top_h
                        map_h_px = self.zmap.height * 16.0 * self.zoom
                        norm_y = max(0.0, min(1.0, (my - self.top_h - thumb.h * 0.5) / max(1.0, view_h - thumb.h)))
                        self.cam_y = norm_y * max(0.0, map_h_px - view_h)
                    continue
                if getattr(self, "hscroll_dragging", False):
                    htrack, hthumb = self.get_hscroll_rects()
                    if htrack and hthumb:
                        view_w = self.win_w - self.panel_w - 14
                        map_w_px = self.zmap.width * 16.0 * self.zoom
                        norm_x = max(0.0, min(1.0, (mx - hthumb.w * 0.5) / max(1.0, view_w - hthumb.w)))
                        self.cam_x = norm_x * max(0.0, map_w_px - view_w)
                    continue
                if self.panning:
                    self.cam_x = self.pan_start[0] - mx
                    self.cam_y = self.pan_start[1] - my
                elif getattr(self, "moving_selection", False) and not self.readonly:
                    tpos = self.screen_to_tile(mx, my)
                    if tpos and self.move_last_tile and tpos != self.move_last_tile:
                        dx = tpos[0] - self.move_last_tile[0]
                        dy = tpos[1] - self.move_last_tile[1]
                        for o in self.selected_objects:
                            o.x = max(0, min(self.zmap.width - 1, o.x + dx))
                            o.y = max(0, min(self.zmap.height - 1, o.y + dy))
                        self.move_last_tile = tpos
                        self.zmap.dirty = True
                        self._update_title()
                elif self.painting and not self.readonly and self.tool == "tile":
                    tpos = self.screen_to_tile(mx, my)
                    if tpos:
                        self._paint_brush(tpos[0], tpos[1])

        keys = pygame.key.get_pressed()
        spd = 14
        if keys[pygame.K_LEFT]: self.cam_x -= spd
        if keys[pygame.K_RIGHT]: self.cam_x += spd
        if keys[pygame.K_UP]: self.cam_y -= spd
        if keys[pygame.K_DOWN]: self.cam_y += spd
        return True
    def _get_minimap_surface(self):
        key = (self.zmap.width, self.zmap.height, self.zmap.planet_id, len(self.zmap.objects), self.zmap.dirty)
        if getattr(self, "_mm_cache_key", None) != key or getattr(self, "_mm_surf", None) is None:
            surf = pygame.Surface((self.zmap.width, self.zmap.height))
            cols = self.assets.tile_avg_colors
            n_cols = len(cols)
            w, h = self.zmap.width, self.zmap.height
            tiles = self.zmap.tiles
            for y in range(h):
                row_off = y * w
                for x in range(w):
                    tid = tiles[row_off + x]
                    surf.set_at((x, y), cols[tid] if 0 <= tid < n_cols else (40, 40, 40))
            for o in self.zmap.objects:
                c = TEAM_COLORS.get(o.owner, (220, 220, 220))
                if 0 <= o.x < w and 0 <= o.y < h:
                    surf.set_at((o.x, o.y), c)
            self._mm_surf = surf
            self._mm_cache_key = key
        return self._mm_surf

    def draw_viewport(self):
        view_w = self.win_w - self.panel_w
        vrect = pygame.Rect(0, self.top_h, view_w, self.win_h - self.top_h)
        self.screen.set_clip(vrect)
        pygame.draw.rect(self.screen, (18, 20, 24), vrect)

        tick_ms = pygame.time.get_ticks()
        tpx = 16.0 * self.zoom
        itpx = max(1, int(round(tpx)))
        c0 = max(0, int(self.cam_x // tpx))
        r0 = max(0, int(self.cam_y // tpx))
        c1 = min(self.zmap.width, int((self.cam_x + view_w) // tpx) + 2)
        r1 = min(self.zmap.height, int((self.cam_y + vrect.h) // tpx) + 2)

        for r in range(r0, r1):
            sy = int(round(self.top_h + r * tpx - self.cam_y))
            sy2 = int(round(self.top_h + (r + 1) * tpx - self.cam_y))
            th_px = max(1, sy2 - sy)
            for c in range(c0, c1):
                sx = int(round(c * tpx - self.cam_x))
                sx2 = int(round((c + 1) * tpx - self.cam_x))
                tw_px = max(1, sx2 - sx)
                tid = self.zmap.tiles[r * self.zmap.width + c]
                ts = self.assets.get_scaled_tile(tid, itpx)
                if ts:
                    if tw_px != itpx or th_px != itpx:
                        self.screen.blit(pygame.transform.scale(ts, (tw_px, th_px)), (sx, sy))
                    else:
                        self.screen.blit(ts, (sx, sy))
                if self.show_passability and tid < len(self.assets.tile_passable) and not self.assets.tile_passable[tid]:
                    ov = pygame.Surface((itpx, itpx), pygame.SRCALPHA)
                    ov.fill((220, 40, 40, 90))
                    self.screen.blit(ov, (sx, sy))

        rock_set = {(o.x, o.y) for o in self.zmap.objects if o.otype == OBJ_MAP_ITEM and o.oid == 1}
        if self.show_objects and self.assets.rocks_surf and rock_set:
            rk_surf = self.assets.rocks_surf
            ordered_rocks = sorted(rock_set, key=lambda p: (p[1], p[0]))

            # Passe 1: Paredoes frontais de 2 camadas (row 3 em ry+1, row 4 em ry+2) apenas onde nao ha rocha
            for (rx, ry) in ordered_rocks:
                s = (rx, ry + 1) in rock_set
                w_, e = (rx - 1, ry) in rock_set, (rx + 1, ry) in rock_set
                if not s:
                    tc = 3 if (not w_ and not e) else (0 if not w_ else (2 if not e else 1))
                    sx = int(round(rx * tpx - self.cam_x))
                    sy = int(round(self.top_h + ry * tpx - self.cam_y))
                    self.screen.blit(pygame.transform.scale(rk_surf.subsurface((tc * 16, 3 * 16, 16, 16)), (itpx, itpx)), (sx, sy + itpx))
                    if (rx, ry + 2) not in rock_set:
                        self.screen.blit(pygame.transform.scale(rk_surf.subsurface((tc * 16, 4 * 16, 16, 16)), (itpx, itpx)), (sx, sy + itpx * 2))

            # Passe 2: Plato superior (row 0 topo N, row 1 meio, row 2 borda S) sempre por cima
            for (rx, ry) in ordered_rocks:
                n, s = (rx, ry - 1) in rock_set, (rx, ry + 1) in rock_set
                w_, e = (rx - 1, ry) in rock_set, (rx + 1, ry) in rock_set
                tc = 3 if (not w_ and not e) else (0 if not w_ else (2 if not e else 1))
                tr = 2 if (not n and not s) else (0 if not n else (2 if not s else 1))
                sx = int(round(rx * tpx - self.cam_x))
                sy = int(round(self.top_h + ry * tpx - self.cam_y))
                self.screen.blit(pygame.transform.scale(rk_surf.subsurface((tc * 16, tr * 16, 16, 16)), (itpx, itpx)), (sx, sy))

        if self.show_objects:
            ov_map = self.assets.bld_overlays
            f8 = (tick_ms // 140) % 8
            f5 = (tick_ms // 160) % 5
            f4 = (tick_ms // 170) % 4
            for o in sorted(self.zmap.objects, key=lambda item: (item.y, item.x)):
                if o.otype == OBJ_MAP_ITEM and o.oid == 1:
                    continue
                ox_px = o.x * tpx - self.cam_x
                oy_px = self.top_h + o.y * tpx - self.cam_y

                dir_idx = o.blevel if (o.otype in (3, 4, 5) and 0 <= o.blevel <= 7) else (4 if o.y < (self.zmap.height // 2) else 0)
                spr = self.assets.get_object_sprite(o.otype, o.oid, o.owner, tick_ms, dir_idx)
                if spr:
                    if o.otype != OBJ_BUILDING:
                        if o.otype == OBJ_MAP_ITEM and o.oid == 0:
                            oy_px -= (int(round(spr.get_height() * self.zoom)) - itpx)
                        elif not (o.otype == OBJ_MAP_ITEM and o.oid >= 4):
                            ox_px -= (int(round(spr.get_width() * self.zoom)) - itpx) * 0.5
                            oy_px -= (int(round(spr.get_height() * self.zoom)) - itpx) * 0.5
                    sx, sy = int(round(ox_px)), int(round(oy_px))
                    if o.otype == OBJ_BUILDING and o.oid in (6, 7) and 0 <= o.blevel < 20:
                        if o.oid == 7:
                            span = 80 + o.blevel * 16
                            full = pygame.Surface((span, 64), pygame.SRCALPHA)
                            full.blit(spr.subsurface((0, 0, 16, 64)), (0, 0))
                            for k in range(3 + o.blevel):
                                full.blit(spr.subsurface((16 + (k % 2) * 16, 0, 16, 64)), ((1 + k) * 16, 0))
                            full.blit(spr.subsurface((48, 0, 16, 64)), (span - 16, 0))
                        else:
                            span = 64 + o.blevel * 16
                            full = pygame.Surface((64, span), pygame.SRCALPHA)
                            full.blit(spr.subsurface((0, 0, 64, 16)), (0, 0))
                            for k in range(2 + o.blevel):
                                full.blit(spr.subsurface((0, 16 + (k % 2) * 16, 64, 16)), (0, (1 + k) * 16))
                            full.blit(spr.subsurface((0, 48, 64, 16)), (0, span - 16))
                        sw = max(4, int(round(full.get_width() * self.zoom)))
                        sh = max(4, int(round(full.get_height() * self.zoom)))
                        self.screen.blit(pygame.transform.scale(full, (sw, sh)), (sx, sy))
                    else:
                        sw = max(4, int(round(spr.get_width() * self.zoom)))
                        sh = max(4, int(round(spr.get_height() * self.zoom)))
                        self.screen.blit(pygame.transform.scale(spr, (sw, sh)), (sx, sy))

                    if o.otype == OBJ_BUILDING:
                        plate = ov_map.get("team_plate", {}).get((o.oid, o.owner))
                        if plate:
                            pw = max(2, int(round(plate.get_width() * self.zoom)))
                            ph = max(2, int(round(plate.get_height() * self.zoom)))
                            self.screen.blit(pygame.transform.scale(plate, (pw, ph)), (sx, sy))

                        anim_ov = None
                        ax, ay = sx, sy
                        if o.oid in (0, 1):
                            fseq = self.assets.fort_flags.get(o.owner) or []
                            if fseq:
                                anim_ov = fseq[f4 % len(fseq)]
                                ax = sx + int(round(64 * self.zoom))
                                ay = sy + int(round((18 if o.oid == 0 else 6) * self.zoom))
                        elif o.oid == 2 and ov_map.get("radar_dish"):
                            anim_ov = ov_map["radar_dish"][f8]
                            ax = sx + int(round(32 * self.zoom))
                            ay = sy - int(round(4 * self.zoom))
                        elif o.oid == 3 and ov_map.get("veh_spin"):
                            anim_ov = ov_map["veh_spin"][f8]
                            ax = sx + int(round(32 * self.zoom))
                            ay = sy + int(round(12 * self.zoom))
                        elif o.oid == 4 and ov_map.get("robot_spin"):
                            anim_ov = ov_map["robot_spin"][f8]
                            ax = sx + int(round(32 * self.zoom))
                            ay = sy + int(round(12 * self.zoom))
                        elif o.oid == 5 and ov_map.get("rep_smoke"):
                            anim_ov = ov_map["rep_smoke"][f5]
                            ax = sx + int(round(48 * self.zoom))
                            ay = sy - int(round(12 * self.zoom))

                        if anim_ov:
                            aw = max(3, int(round(anim_ov.get_width() * self.zoom)))
                            ah = max(3, int(round(anim_ov.get_height() * self.zoom)))
                            self.screen.blit(pygame.transform.scale(anim_ov, (aw, ah)), (ax, ay))
                else:
                    sx, sy = int(round(ox_px)), int(round(oy_px))
                    col = TEAM_COLORS.get(o.owner, (220, 220, 220))
                    pygame.draw.rect(self.screen, col, (sx + 2, sy + 2, max(6, itpx - 4), max(6, itpx - 4)))

        if self.show_zones:
            for idx, z in enumerate(self.zmap.zones):
                rx = int(round(z.x * tpx - self.cam_x))
                ry = int(round(self.top_h + z.y * tpx - self.cam_y))
                pygame.draw.rect(self.screen, (255, 220, 60), (rx, ry, int(z.w * tpx), int(z.h * tpx)), 2)
                self.screen.blit(self.font.render(f"Z{idx}", True, (255, 235, 110)), (rx + 4, ry + 2))

        if self.show_grid and not self.embed_mode and self.zoom >= 0.8:
            for c in range(c0, c1 + 1):
                gx = int(round(c * tpx - self.cam_x))
                pygame.draw.line(self.screen, (45, 50, 58), (gx, self.top_h), (gx, self.win_h))
            for r in range(r0, r1 + 1):
                gy = int(round(self.top_h + r * tpx - self.cam_y))
                pygame.draw.line(self.screen, (45, 50, 58), (0, gy), (view_w, gy))

        if not self.readonly and getattr(self, "lint_markers", None):
            for lx, ly in self.lint_markers:
                sx = int(round(lx * tpx - self.cam_x))
                sy = int(round(self.top_h + ly * tpx - self.cam_y))
                pygame.draw.rect(self.screen, (255, 65, 65), (sx - 3, sy - 3, itpx + 6, itpx + 6), 3)

        if not self.readonly and getattr(self, "selected_objects", None):
            for o in self.selected_objects:
                sx = int(round(o.x * tpx - self.cam_x))
                sy = int(round(self.top_h + o.y * tpx - self.cam_y))
                pygame.draw.rect(self.screen, (60, 235, 255), (sx - 2, sy - 2, itpx + 4, itpx + 4), 2)

        if not self.readonly and getattr(self, "sel_rect", None):
            rx0, ry0, rx1, ry1 = self.sel_rect
            pygame.draw.rect(self.screen, (255, 225, 60), (int(rx0 * tpx - self.cam_x), int(self.top_h + ry0 * tpx - self.cam_y), int((rx1 - rx0 + 1) * tpx), int((ry1 - ry0 + 1) * tpx)), 2)
        tpos = self.screen_to_tile(*pygame.mouse.get_pos())
        if tpos:
            tx, ty = tpos
            if not self.readonly and getattr(self, "active_stamp", None):
                draw_stamp_ghost(self.screen, self.assets, self.active_stamp, tx, ty, tpx, itpx, self.top_h, self.cam_x, self.cam_y, self.zoom)
            elif getattr(self, "extend_drag_start", None) and not self.readonly:
                for cx, cy, ctid in compute_drag_extend_cells(self.game_dir, self.zmap, self.extend_drag_start, (tx, ty), self.selected_tile, self.extend_width):
                    sx, sy = int(round(cx * tpx - self.cam_x)), int(round(self.top_h + cy * tpx - self.cam_y))
                    ts = self.assets.get_scaled_tile(ctid, itpx)
                    if ts: g = ts.copy(); g.set_alpha(190); self.screen.blit(g, (sx, sy))
            elif getattr(self, "sel_drag_start", None) and not self.readonly:
                x0, y0 = self.sel_drag_start
                zx, zy = min(x0, tx), min(y0, ty)
                zw, zh = abs(tx - x0) + 1, abs(ty - y0) + 1
                pygame.draw.rect(self.screen, (60, 235, 255), (int(zx * tpx - self.cam_x), int(self.top_h + zy * tpx - self.cam_y), int(zw * tpx), int(zh * tpx)), 2)
            elif self.zone_drag_start and not self.readonly:
                x0, y0 = self.zone_drag_start
                zx, zy = min(x0, tx), min(y0, ty)
                zw, zh = abs(tx - x0) + 1, abs(ty - y0) + 1
                pygame.draw.rect(self.screen, (80, 240, 255), (int(zx * tpx - self.cam_x), int(self.top_h + zy * tpx - self.cam_y), int(zw * tpx), int(zh * tpx)), 2)
            elif self.tool in ("tile", "extend") and not self.readonly and (self.tool == "extend" or getattr(self, "extend_width", 1) > 1):
                ew = max(1, min(10, getattr(self, "extend_width", 2)))
                cx = int(tx * tpx - self.cam_x)
                cy = int(self.top_h + ty * tpx - self.cam_y)
                cs = int(ew * tpx)
                pygame.draw.rect(self.screen, (110, 255, 140), (cx, cy, cs, cs), 2)
            else:
                half = (self.brush_size // 2) if (self.tool == "tile" and not self.readonly) else 0
                cx = int((tx - half) * tpx - self.cam_x)
                cy = int(self.top_h + (ty - half) * tpx - self.cam_y)
                cs = int((half * 2 + 1) * tpx)
                pygame.draw.rect(self.screen, (255, 255, 255), (cx, cy, cs, cs), 2)

        track, thumb = self.get_vscroll_rects()
        if track and thumb:
            pygame.draw.rect(self.screen, (22, 26, 32), track)
            pygame.draw.line(self.screen, (55, 65, 80), (track.x, track.y), (track.x, track.bottom))
            pygame.draw.rect(self.screen, (115, 130, 150), thumb, border_radius=4)

        htrack, hthumb = self.get_hscroll_rects()
        if htrack and hthumb:
            pygame.draw.rect(self.screen, (22, 26, 32), htrack)
            pygame.draw.line(self.screen, (55, 65, 80), (htrack.x, htrack.y), (htrack.right, htrack.y))
            pygame.draw.rect(self.screen, (115, 130, 150), hthumb, border_radius=4)

        mm = None if self.readonly else self.get_minimap_rect()
        if mm:
            pygame.draw.rect(self.screen, (12, 14, 18), mm.inflate(4, 4))
            mm_img = pygame.transform.scale(self._get_minimap_surface(), (mm.w, mm.h))
            self.screen.blit(mm_img, mm.topleft)
            pygame.draw.rect(self.screen, (110, 125, 145), mm.inflate(4, 4), 1)
            vx = mm.x + (self.cam_x / max(1, self.zmap.width * tpx)) * mm.w
            vy = mm.y + (self.cam_y / max(1, self.zmap.height * tpx)) * mm.h
            vw = (view_w / max(1, self.zmap.width * tpx)) * mm.w
            vh = (vrect.h / max(1, self.zmap.height * tpx)) * mm.h
            pygame.draw.rect(self.screen, (255, 210, 50), pygame.Rect(int(vx), int(vy), max(8, int(vw)), max(8, int(vh))).clip(mm), 1)

        if self.readonly:
            self.screen.set_clip(None)
            return
        pygame.draw.rect(self.screen, (24, 27, 33), (0, self.win_h - 24, view_w, 24))
        ct = f"Tile: {tpos[0]},{tpos[1]}" if tpos else "Tile: -,-"
        st = self.font.render(f"{ct} | Zoom: {int(self.zoom * 100)}% | Zonas: {len(self.zmap.zones)} | Objs: {len(self.zmap.objects)} | {self.status_msg}", True, (205, 215, 225))
        self.screen.blit(st, (10, self.win_h - 20))
        self.screen.set_clip(None)

    def add_btn(self, rect, text, cb, active=False, bg=(45, 52, 64), tip=""):
        pygame.draw.rect(self.screen, (70, 125, 195) if active else bg, rect, border_radius=4)
        pygame.draw.rect(self.screen, (110, 125, 145), rect, 1, border_radius=4)
        lbl = self.font_bold.render(text, True, (245, 248, 252))
        self.screen.blit(lbl, (rect.x + (rect.w - lbl.get_width()) // 2, rect.y + (rect.h - lbl.get_height()) // 2))
        self.buttons.append((rect, cb))
        if tip and rect.collidepoint(pygame.mouse.get_pos()):
            self._hover_tip = (tip, pygame.mouse.get_pos())

    def draw_ui(self):
        self.buttons.clear()
        self._hover_tip = None
        if self.embed_mode:
            return
        pygame.draw.rect(self.screen, (28, 32, 40), (0, 0, self.win_w, self.top_h))
        pygame.draw.line(self.screen, (65, 75, 90), (0, self.top_h - 1), (self.win_w, self.top_h - 1))

        x = 10
        if not self.readonly:
            self.add_btn(pygame.Rect(x, 7, 68, 30), self.tr("new"), self.dialog_new); x += 74
            self.add_btn(pygame.Rect(x, 7, 68, 30), self.tr("open"), self.dialog_open); x += 74
            self.add_btn(pygame.Rect(x, 7, 74, 30), self.tr("save"), lambda: self.save_map(False), bg=(45, 115, 70)); x += 80
            self.add_btn(pygame.Rect(x, 7, 86, 30), self.tr("saveas"), lambda: self.save_map(True)); x += 94
            self.add_btn(pygame.Rect(x, 7, 58, 30), self.tr("undo"), lambda: self.undo_stack.undo(self.zmap) and self._update_title()); x += 64
            self.add_btn(pygame.Rect(x, 7, 58, 30), self.tr("redo"), lambda: self.undo_stack.redo(self.zmap) and self._update_title()); x += 68
            tools_bar = [
                ("tile", lambda: (setattr(self, "tool", "tile"), setattr(self, "palette_tab", "tiles")), "[1] Pintar Terreno (Esq: pintar | Dir+Arrastar: estender padrao)"),
                ("object", lambda: (setattr(self, "tool", "object"), setattr(self, "palette_tab", "objects")), "[2] Inserir Objetos (Esq: colocar | Dir: remover)"),
                ("zone", lambda: setattr(self, "tool", "zone"), "[3] Criar Zonas Territoriais (Arraste para criar | Dir: apagar)"),
                ("inspect", lambda: (setattr(self, "tool", "inspect"), setattr(self, "palette_tab", "info")), "[4] Inspecionar Tile, Colisao e Objeto"),
                ("select", lambda: setattr(self, "tool", "select"), "[5] Selecao Retangular (Arraste | Ctrl+C Copiar | Ctrl+V Colar)"),
                ("extend", lambda: (setattr(self, "tool", "extend"), setattr(self, "status_msg", "Drag-Extend: segure Botao Direito sobre estrada/rio e arraste.")), "[6] Drag-Extend: clona o quadrado verde ao arrastar (Botao Direito)"),
            ]
            for tk_id, tcb, ttip in tools_bar:
                r_ic = pygame.Rect(x, 7, 34, 30)
                self.add_btn(r_ic, "", tcb, self.tool == tk_id, tip=ttip)
                draw_tool_icon(self.screen, tk_id, r_ic)
                x += 38
        else:
            b = self.font_lg.render(self.tr("ro_badge"), True, (255, 200, 70))
            self.screen.blit(b, (x, 12))
            x += b.get_width() + 24

        self.add_btn(pygame.Rect(x, 7, 62, 30), self.tr("grid"), lambda: setattr(self, "show_grid", not self.show_grid), self.show_grid); x += 68
        self.add_btn(pygame.Rect(x, 7, 62, 30), self.tr("zones"), lambda: setattr(self, "show_zones", not self.show_zones), self.show_zones); x += 68
        self.add_btn(pygame.Rect(x, 7, 62, 30), self.tr("objs"), lambda: setattr(self, "show_objects", not self.show_objects), self.show_objects); x += 68
        self.add_btn(pygame.Rect(x, 7, 68, 30), self.tr("col"), lambda: setattr(self, "show_passability", not self.show_passability), self.show_passability); x += 74
        self.add_btn(pygame.Rect(x, 7, 64, 30), "Validar", self._run_lint, bg=(145, 95, 35), tip="Validar Mapa (Lint): verifica Fortes, Bandeiras nas Zonas e bloqueios"); x += 68
        self.add_btn(pygame.Rect(x, 7, 56, 30), self.tr("help"), self.show_help, bg=(55, 85, 115))

        if self.readonly or self.panel_w <= 0:
            return
        px = self.win_w - self.panel_w
        pygame.draw.rect(self.screen, (25, 29, 36), (px, self.top_h, self.panel_w, self.win_h - self.top_h))
        pygame.draw.line(self.screen, (65, 75, 90), (px, self.top_h), (px, self.win_h))

        ty = self.top_h + 8
        if not self.readonly:
            self.screen.blit(self.font_bold.render(self.tr("layer"), True, (210, 220, 230)), (px + 10, ty + 4))
            layers = [("all", self.tr("l_all")), ("terrain", self.tr("l_terr")), ("objects", self.tr("objs")), ("zones", self.tr("l_zone"))]
            for idx_l, (lk, llbl) in enumerate(layers):
                self.add_btn(pygame.Rect(px + 74 + idx_l * 64, ty, 60, 24), llbl, lambda m=lk: self._set_layer(m), self.active_layer == lk)
            ty += 30
            self.add_btn(pygame.Rect(px + 10, ty, 76, 24), self.tr("copy"), self._copy_selection)
            self.add_btn(pygame.Rect(px + 92, ty, 78, 24), self.tr("paste"), lambda: self._paste_clipboard(int((self.cam_x + (self.win_w - self.panel_w)*0.5)//(16*self.zoom)), int((self.cam_y + (self.win_h - self.top_h)*0.5)//(16*self.zoom))))
            self.add_btn(pygame.Rect(px + 176, ty, 76, 24), self.tr("dup"), self._duplicate_selection)
            self.add_btn(pygame.Rect(px + 258, ty, 72, 24), self.tr("del"), self._delete_selection, bg=(135, 45, 45))
            ty += 32
            self.add_btn(pygame.Rect(px + 10, ty, 74, 28), self.tr("tab_tiles"), lambda: setattr(self, "palette_tab", "tiles"), self.palette_tab == "tiles")
            self.add_btn(pygame.Rect(px + 88, ty, 78, 28), self.tr("tab_objs"), lambda: setattr(self, "palette_tab", "objects"), self.palette_tab == "objects")
            self.add_btn(pygame.Rect(px + 170, ty, 88, 28), self.tr("tab_stamps"), lambda: setattr(self, "palette_tab", "stamps"), self.palette_tab == "stamps")
            self.add_btn(pygame.Rect(px + 262, ty, 68, 28), self.tr("tab_info"), lambda: setattr(self, "palette_tab", "info"), self.palette_tab == "info")
        else:
            self.add_btn(pygame.Rect(px + 10, ty, self.panel_w - 20, 28), "Inspecao do Mapa", lambda: None, True)
        ty += 38

        if self.palette_tab == "tiles" and not self.readonly:
            self.screen.blit(self.font_bold.render(self.tr("brush"), True, (210, 220, 230)), (px + 12, ty + 5))
            for idx, bsz in enumerate([1, 3, 5]):
                self.add_btn(pygame.Rect(px + 80 + idx * 58, ty, 52, 26), f"{bsz}x{bsz}", lambda s=bsz: setattr(self, "brush_size", s), self.brush_size == bsz)
            ty += 32
            self.screen.blit(self.font_bold.render("Ext:", True, (110, 255, 140)), (px + 12, ty + 5))
            for idx, ew in enumerate([1, 2, 3, 4, 6, 8, 10]):
                self.add_btn(pygame.Rect(px + 54 + idx * 39, ty, 36, 24), str(ew), lambda w=ew: (setattr(self, "extend_width", w), setattr(self, "status_msg", f"Drag-Extend (Botao Direito): largura {w} tile(s)")), self.extend_width == ew)
            ty += 30
            self.add_btn(pygame.Rect(px + 10, ty, 102, 24), "Auto:Estrada", lambda: (setattr(self, "auto_tile_mode", None if self.auto_tile_mode == "road" else "road"), setattr(self, "tool", "tile")), self.auto_tile_mode == "road", tip="Pincel Inteligente: pinta estradas com curvas e bordas automaticas")
            self.add_btn(pygame.Rect(px + 118, ty, 96, 24), "Auto:Agua", lambda: (setattr(self, "auto_tile_mode", None if self.auto_tile_mode == "water" else "water"), setattr(self, "tool", "tile")), self.auto_tile_mode == "water", tip="Pincel Inteligente: pinta rios e lagos com margens automaticas")
            self.add_btn(pygame.Rect(px + 220, ty, 110, 24), f"Rand ({len(self.random_tiles)})", lambda: setattr(self, "random_tiles", []), bool(self.random_tiles), tip="Random Brush: segure SHIFT e clique em varios tiles abaixo para variar")
            ty += 30
            cols, cell = 10, 32
            start_idx = self.tile_scroll * cols
            max_rows = (self.win_h - ty - 16) // cell
            for r in range(max_rows):
                for c in range(cols):
                    tid = start_idx + r * cols + c
                    if tid >= len(self.assets.tile_surfs):
                        break
                    rx, ry = px + 10 + c * cell, ty + r * cell
                    rect = pygame.Rect(rx, ry, cell - 2, cell - 2)
                    self.screen.blit(pygame.transform.scale(self.assets.tile_surfs[tid], (cell - 2, cell - 2)), (rx, ry))
                    if tid in getattr(self, "random_tiles", []):
                        pygame.draw.rect(self.screen, (70, 235, 255), rect, 2)
                    elif tid == self.selected_tile and not getattr(self, "auto_tile_mode", None):
                        pygame.draw.rect(self.screen, (255, 220, 50), rect, 2)
                    def _on_pick_tile(t=tid):
                        self.auto_tile_mode = None
                        if pygame.key.get_mods() & pygame.KMOD_SHIFT:
                            if t in self.random_tiles: self.random_tiles.remove(t)
                            else: self.random_tiles.append(t)
                            self.status_msg = f"Random Brush: {len(self.random_tiles)} tile(s) no conjunto."
                        else:
                            self.random_tiles.clear()
                            self.selected_tile = t
                        self.tool = "extend" if self.tool == "extend" else "tile"
                    self.buttons.append((rect, _on_pick_tile))

        elif self.palette_tab == "objects" and not self.readonly:
            self.screen.blit(self.font_bold.render(self.tr("team"), True, (210, 220, 230)), (px + 12, ty + 4))
            for idx, (tid, tname) in enumerate(OWNERS.items()):
                r = pygame.Rect(px + 62 + idx * 53, ty, 49, 26)
                self.add_btn(r, tname[:4].upper(), lambda t=tid: setattr(self, "selected_team", t), self.selected_team == tid)
                pygame.draw.rect(self.screen, TEAM_COLORS[tid], (r.x + 3, r.y + r.h - 4, r.w - 6, 3))
            ty += 34
            self.screen.blit(self.font_bold.render(self.tr("level"), True, (210, 220, 230)), (px + 12, ty + 4))
            for lv in range(6):
                self.add_btn(pygame.Rect(px + 68 + lv * 42, ty, 38, 24), str(lv), lambda l=lv: setattr(self, "selected_blevel", l), self.selected_blevel == lv)
            ty += 34
            visible = (self.win_h - ty - 16) // 30
            for i in range(visible):
                idx = self.obj_scroll + i
                if idx >= len(OBJECT_CATALOG):
                    break
                _, _, label, cat, _ = OBJECT_CATALOG[idx]
                r = pygame.Rect(px + 10, ty + i * 30, self.panel_w - 20, 27)
                self.add_btn(r, f"[{cat[:3]}] {label}", lambda k=idx: (setattr(self, "selected_obj_idx", k), setattr(self, "tool", "object")), self.selected_obj_idx == idx)

        elif self.palette_tab == "stamps" and not self.readonly:
            self.add_btn(pygame.Rect(px + 10, ty, 168, 28), "+ Salvar Carimbo", self._save_selection_as_prefab, bg=(35, 115, 70))
            self.add_btn(pygame.Rect(px + 184, ty, 70, 28), "Inv H (X)", lambda: setattr(self, "active_stamp", mirror_stamp(self.active_stamp, "H")) if self.active_stamp else None)
            self.add_btn(pygame.Rect(px + 260, ty, 70, 28), "Inv V (Y)", lambda: setattr(self, "active_stamp", mirror_stamp(self.active_stamp, "V")) if self.active_stamp else None)
            ty += 36
            all_pfs = [p for p in carregar_prefabs(self.game_dir) if int(p.get("planet_id", -1)) == int(self.zmap.planet_id)]
            for i in range((self.win_h - ty - 16) // 30):
                idx = self.stamp_scroll + i
                if idx >= len(all_pfs): break
                pf = all_pfs[idx]
                r = pygame.Rect(px + 10, ty + i * 30, self.panel_w - 20, 27)
                self.add_btn(r, f"[{pf.get('w')}x{pf.get('h')}] {pf.get('nome', 'Carimbo')}", lambda p=pf, k=idx: (setattr(self, "selected_stamp_idx", k), setattr(self, "active_stamp", p), setattr(self, "tool", "stamp")), self.selected_stamp_idx == idx and self.tool == "stamp")

        else:
            lines = [
                f"Mapa: {self.zmap.name}",
                f"Arquivo: {os.path.basename(self.zmap.filepath) if self.zmap.filepath else '(Nao salvo)'}",
                f"Dimensoes: {self.zmap.width} x {self.zmap.height} tiles",
                f"Planeta: {self.assets.planet_name.upper()} (ID {self.zmap.planet_id})",
                f"Total Zonas: {len(self.zmap.zones)}",
                f"Total Objetos: {len(self.zmap.objects)}",
                "-" * 34,
                "Atalhos:",
                "  Roda Mouse : Zoom no cursor",
                "  Espaco+Arr : Mover camera",
                "  Ctrl+Z / Y : Desfazer / Refazer",
                "  G (Tile)   : Balde preenchimento",
                "  Alt+Clique : Conta-gotas tile",
                "  Tab        : Overlay colisao",
            ]
            if self.inspected_obj:
                o = self.inspected_obj
                lines += [
                    "-" * 34,
                    "Objeto Inspecionado:",
                    f"  {CATALOG_LABELS.get((o.otype, o.oid), 'Objeto')}",
                    f"  Pos: ({o.x}, {o.y}) | Time: {OWNERS.get(o.owner, '?')}",
                    f"  Tipo: {o.otype} | ID: {o.oid} | Nivel: {o.blevel}",
                ]
            for i, ln in enumerate(lines):
                self.screen.blit(self.font.render(ln, True, (215, 222, 232)), (px + 14, ty + i * 22))

        if getattr(self, "_hover_tip", None):
            t_txt, (mx, my) = self._hover_tip
            surf_t = self.font_bold.render(t_txt, True, (255, 235, 130))
            tw, th = surf_t.get_width() + 16, surf_t.get_height() + 10
            bx = max(8, min(self.win_w - tw - 8, mx - tw // 2))
            by = min(self.win_h - th - 28, my + 20)
            pygame.draw.rect(self.screen, (18, 22, 30), (bx, by, tw, th), border_radius=5)
            pygame.draw.rect(self.screen, (240, 200, 70), (bx, by, tw, th), 1, border_radius=5)
            self.screen.blit(surf_t, (bx + 8, by + 5))

    def _poll_state_file(self):
        if not self.state_file or not os.path.exists(self.state_file):
            return
        try:
            txt = open(self.state_file, encoding="utf-8").read().strip()
            if not txt or txt == self._last_state_txt:
                return
            self._last_state_txt = txt
            if txt.startswith("ZOOM:"):
                parts = txt.split(":", 2)
                factor = float(parts[1])
                fit_z = min((self.win_w - 4) / max(1, self.zmap.width * 16), (self.win_h - 4) / max(1, self.zmap.height * 16))
                old_z = self.zoom
                self.zoom = max(fit_z, min(3.0, self.zoom * factor))
                cx, cy = self.win_w * 0.5, self.win_h * 0.5
                wx = (cx + self.cam_x) / max(0.001, old_z)
                wy = (cy + self.cam_y) / max(0.001, old_z)
                mw_px = self.zmap.width * 16 * self.zoom
                mh_px = self.zmap.height * 16 * self.zoom
                if mw_px <= self.win_w:
                    self.cam_x = (mw_px - self.win_w) * 0.5
                else:
                    self.cam_x = max(0.0, min(mw_px - self.win_w, wx * self.zoom - cx))
                if mh_px <= self.win_h:
                    self.cam_y = (mh_px - self.win_h) * 0.5
                else:
                    self.cam_y = max(0.0, min(mh_px - self.win_h, wy * self.zoom - cy))
                return
            if os.path.exists(txt):
                self.load_map(txt)
                fit_z = min((self.win_w - 8) / max(1, self.zmap.width * 16), (self.win_h - 8) / max(1, self.zmap.height * 16))
                self.zoom = max(0.15, min(2.0, fit_z))
                self.cam_x = (self.zmap.width * 16 * self.zoom - self.win_w) * 0.5
                self.cam_y = (self.zmap.height * 16 * self.zoom - self.win_h) * 0.5
        except Exception:
            pass

    def run(self):
        while self.handle_events():
            self._poll_state_file()
            self.draw_viewport()
            self.draw_ui()
            pygame.display.flip()
            self.clock.tick(60)
        pygame.quit()


def main():
    parser = argparse.ArgumentParser(description="Z95 Native Map Editor")
    parser.add_argument("map_file", nargs="?", default=None)
    parser.add_argument("--readonly", action="store_true")
    parser.add_argument("--lang", default="PT-BR")
    parser.add_argument("--game-dir", default=r"E:\z_launcher_v105")
    parser.add_argument("--embed-hwnd", type=int, default=0)
    parser.add_argument("--embed-size", default="244x286")
    parser.add_argument("--state-file", default="")
    args = parser.parse_args()

    if args.embed_hwnd:
        os.environ["SDL_WINDOWID"] = str(args.embed_hwnd)
        os.environ["SDL_VIDEODRIVER"] = "windib"

    game_dir = args.game_dir if os.path.exists(args.game_dir) else os.path.abspath(os.path.join(SCRIPT_DIR, "..", "Z95_Enxuto"))
    ew, eh = [int(x) for x in args.embed_size.lower().split("x")]
    app = MapEditorApp(game_dir=game_dir, map_path=args.map_file, readonly=args.readonly, lang=args.lang, embed_size=(ew, eh) if args.embed_hwnd else None, state_file=args.state_file)
    app.run()


if __name__ == "__main__":
    main()
