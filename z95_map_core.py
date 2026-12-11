import os
import struct
import copy
from dataclasses import dataclass, field
from typing import List, Tuple, Optional

PLANETS = {0: "desert", 1: "volcanic", 2: "arctic", 3: "jungle", 4: "city"}
OWNERS = {0: "null", 1: "red", 2: "blue", 3: "green", 4: "yellow"}

OBJ_BUILDING = 2
OBJ_CANNON = 3
OBJ_VEHICLE = 4
OBJ_ROBOT = 5
OBJ_MAP_ITEM = 7


@dataclass
class ZoneRect:
    x: int
    y: int
    w: int
    h: int


@dataclass
class MapObject:
    x: int
    y: int
    owner: int = 0
    otype: int = OBJ_BUILDING
    oid: int = 0
    blevel: int = 1
    extra1: int = 0xCCCCCCCC
    extra2: int = 100


@dataclass
class ZodMap:
    width: int = 64
    height: int = 86
    name: str = "New Map"
    planet_id: int = 0
    zones: List[ZoneRect] = field(default_factory=list)
    objects: List[MapObject] = field(default_factory=list)
    tiles: List[int] = field(default_factory=list)
    filepath: Optional[str] = None
    dirty: bool = False

    def __post_init__(self):
        if not self.tiles or len(self.tiles) != self.width * self.height:
            self.tiles = [0] * (self.width * self.height)

    @classmethod
    def load(cls, path: str) -> "ZodMap":
        with open(path, "rb") as f:
            data = f.read()
        if len(data) < 62:
            raise ValueError(f"Arquivo .map invalido: {path}")

        w, h = struct.unpack_from("<HH", data, 0)
        raw_name = data[4:54]
        end_idx = len(raw_name)
        for i, b in enumerate(raw_name):
            if b in (0x00, 0xCC):
                end_idx = i
                break
        name = raw_name[:end_idx].decode("ascii", errors="replace").strip() or os.path.splitext(os.path.basename(path))[0]

        obj_count = struct.unpack_from("<H", data, 56)[0]
        planet_id = data[58] if data[58] in PLANETS else 0
        zone_count = struct.unpack_from("<H", data, 60)[0]

        tiles_bytes = w * h * 2
        tiles_off = len(data) - tiles_bytes
        obj_off = tiles_off - (obj_count * 16)

        zones: List[ZoneRect] = []
        z_pos = 62
        for _ in range(zone_count):
            if z_pos + 8 > obj_off:
                break
            zx, zy, zw, zh = struct.unpack_from("<HHHH", data, z_pos)
            zones.append(ZoneRect(zx, zy, zw, zh))
            z_pos += 8

        objects: List[MapObject] = []
        for i in range(obj_count):
            p0 = obj_off + i * 16
            if p0 + 16 > tiles_off:
                break
            ox, oy, owner, otype, oid, blevel, ex1, ex2 = struct.unpack_from("<HHBBBBII", data, p0)
            objects.append(MapObject(ox, oy, owner, otype, oid, blevel, ex1, ex2))

        tiles = list(struct.unpack_from(f"<{w * h}H", data, tiles_off))
        return cls(
            width=w, height=h, name=name, planet_id=planet_id,
            zones=zones, objects=objects, tiles=tiles, filepath=path, dirty=False
        )

    @classmethod
    def new_from_blank(cls, game_dir: str, planet_id: int = 0, width: int = 64, height: int = 86, name: str = "Custom Map") -> "ZodMap":
        blank_dir = os.path.join(game_dir, "blank_maps")
        best_match = None
        if os.path.isdir(blank_dir):
            for fn in sorted(os.listdir(blank_dir)):
                if not fn.lower().endswith(".map"):
                    continue
                fp = os.path.join(blank_dir, fn)
                with open(fp, "rb") as f:
                    hdr = f.read(60)
                if len(hdr) >= 59:
                    bw, bh = struct.unpack_from("<HH", hdr, 0)
                    bpl = hdr[58]
                    if bpl == planet_id and bw == width and bh == height:
                        best_match = fp
                        break
                    if best_match is None and bpl == planet_id:
                        best_match = fp

        if best_match:
            m = cls.load(best_match)
            if m.width != width or m.height != height:
                base_tile = m.tiles[0] if m.tiles else 0
                m.width = width
                m.height = height
                m.tiles = [base_tile] * (width * height)
            m.name = name
            m.filepath = None
            m.dirty = True
            return m

        return cls(width=width, height=height, name=name, planet_id=planet_id, dirty=True)


    @classmethod
    def _aprender_tiles_planeta(cls, game_dir: str, planet_id: int):
        import glob
        from collections import Counter
        pname = PLANETS.get(planet_id, "desert")
        ti_path = os.path.join(game_dir, "assets", "planets", f"{pname}.tileinfo")
        passable = [True] * 512
        if os.path.exists(ti_path):
            raw = open(ti_path, "rb").read()
            for idx in range(min(512, len(raw) // 12)):
                passable[idx] = (raw[idx * 12 + 1] == 0)

        pass_cnt, block_cnt = Counter(), Counter()
        for mp in glob.glob(os.path.join(game_dir, "maps", "p02_bb_orig*.map")):
            try:
                zm = cls.load(mp)
                if zm.planet_id != planet_id: continue
                for t in zm.tiles:
                    if t < len(passable) and passable[t]: pass_cnt[t] += 1
                    else: block_cnt[t] += 1
            except Exception:
                pass

        comuns_pass = [t for t, _ in pass_cnt.most_common(12)]
        ground = comuns_pass[0] if comuns_pass else 0
        road = comuns_pass[1] if len(comuns_pass) > 1 else ground
        water = block_cnt.most_common(1)[0][0] if block_cnt else next((i for i, ok in enumerate(passable) if not ok), ground)
        return ground, road, water

    @classmethod
    def generate_skirmish(cls, game_dir: str, planet_id: int = 0, width: int = 80, height: int = 100, enemies: int = 1, tech: int = 3, seed: int = 12345, lagos: bool = True, estradas: bool = True) -> "ZodMap":
        import random
        rng = random.Random(seed)
        m = cls.new_from_blank(game_dir, planet_id, width, height, f"SKIRMISH_{seed}")
        ground_t, road_t, water_t = cls._aprender_tiles_planeta(game_dir, planet_id)
        m.tiles = [ground_t] * (width * height)
        m.zones.clear()
        m.objects.clear()

        teams = [1, 2, 3, 4][:max(2, min(4, enemies + 1))]
        spawns = [
            (8, height - 12, 0),
            (width - 14, 6, 1),
            (8, 6, 1),
            (width - 14, height - 12, 0),
        ]

        # 1. Lagos / Rios (antes das estradas para permitir pontes nos cruzamentos)
        river_y = height // 2 + rng.randint(-6, 6)
        if lagos:
            # Rio sinuoso cruzando o centro
            for x in range(width):
                ry = river_y + int(3.0 * __import__("math").sin(x * 0.14 + seed))
                for dy in range(-1, 2):
                    if 4 <= ry + dy < height - 4:
                        m.set_tile(x, ry + dy, water_t)
            # 2 a 4 lagos organicos nas laterais
            for _ in range(rng.randint(2, 4)):
                lx = rng.randint(12, max(14, width - 14))
                ly = rng.randint(14, max(16, height - 16))
                if any(abs(lx - sx) < 16 and abs(ly - sy) < 16 for sx, sy, _ in spawns[:len(teams)]):
                    continue
                rad_x, rad_y = rng.randint(3, 6), rng.randint(3, 5)
                for dy in range(-rad_y, rad_y + 1):
                    for dx in range(-rad_x, rad_x + 1):
                        if (dx * dx) / max(1, rad_x * rad_x) + (dy * dy) / max(1, rad_y * rad_y) <= 1.0:
                            m.set_tile(lx + dx, ly + dy, water_t)

        # 2. Zonas territoriais e pontos estrategicos
        cols_z = 3 if width >= 80 else 2
        rows_z = 4 if height >= 90 else 3
        zw, zh = width // cols_z, height // rows_z
        centros = []
        for rz in range(rows_z):
            for cz in range(cols_z):
                zx, zy = cz * zw, rz * zh
                w_cur = width - zx if cz == cols_z - 1 else zw
                h_cur = height - zy if rz == rows_z - 1 else zh
                m.zones.append(ZoneRect(zx, zy, w_cur, h_cur))
                centros.append((zx + w_cur // 2, zy + h_cur // 2, rz, cz))

        # 3. Estradas conectando Fortes e Zonas + Pontes automaticas sobre rios
        if estradas:
            pontos_rota = [(sx + 2, sy + 2) for sx, sy, _ in spawns[:len(teams)]] + [(cx, cy) for cx, cy, _, _ in centros]
            pontes_colocadas = set()
            for i in range(len(pontos_rota) - 1):
                x0, y0 = pontos_rota[i]
                x1, y1 = pontos_rota[i + 1]
                cx, cy = x0, y0
                while cx != x1 or cy != y1:
                    if cx != x1: cx += 1 if x1 > cx else -1
                    elif cy != y1: cy += 1 if y1 > cy else -1
                    for ox in (0, 1):
                        tx, ty = min(width - 1, cx + ox), cy
                        if m.get_tile(tx, ty) == water_t and lagos:
                            bx = (cx // 4) * 4
                            if (bx, river_y) not in pontes_colocadas and 4 < bx < width - 6:
                                pontes_colocadas.add((bx, river_y))
                                m.objects.append(MapObject(bx, river_y - 2, 0, OBJ_BUILDING, 6, 0))
                        else:
                            m.set_tile(tx, ty, road_t)

        # 4. Fortes, esquadroes iniciais, bandeiras, fabricas e cadeias de montanhas
        for idx, tm in enumerate(teams):
            fx, fy, f_oid = spawns[idx]
            for py in range(max(0, fy - 2), min(height, fy + 6)):
                for px in range(max(0, fx - 2), min(width, fx + 6)):
                    m.set_tile(px, py, ground_t)
            m.objects.append(MapObject(fx, fy, tm, OBJ_BUILDING, f_oid, 1))
            m.objects.append(MapObject(fx + 2, fy + (5 if f_oid == 1 else -2), tm, OBJ_ROBOT, 0, 0))
            m.objects.append(MapObject(fx + 5, fy + (5 if f_oid == 1 else -2), tm, OBJ_VEHICLE, 0, 0))

        blds = [2, 3, 4, 5]
        for cx, cy, rz, cz in centros:
            perto_spawn = any(abs(cx - sx) < 14 and abs(cy - sy) < 14 for sx, sy, _ in spawns[:len(teams)])
            if perto_spawn: continue
            if m.get_tile(cx, cy) == water_t:
                for dy in range(-2, 3):
                    for dx in range(-2, 3):
                        m.set_tile(cx + dx, cy + dy, ground_t)
            m.objects.append(MapObject(cx, cy, 0, OBJ_MAP_ITEM, 0, 0))
            if tech > 0 and rng.random() < 0.80:
                b_oid = blds[(rz + cz) % len(blds)]
                bx = min(width - 6, max(2, cx + rng.choice([-5, 3])))
                by = min(height - 6, max(2, cy + rng.choice([-4, 2])))
                for dy in range(4):
                    for dx in range(4):
                        m.set_tile(min(width - 1, bx + dx), min(height - 1, by + dy), ground_t)
                m.objects.append(MapObject(bx, by, 0, OBJ_BUILDING, b_oid, min(5, max(1, tech))))
            # Cadeia de montanhas agrupada (2 a 4 rochas conectadas)
            rx = min(width - 6, max(3, cx + rng.choice([-8, 6])))
            ry = min(height - 6, max(3, cy + rng.choice([-6, 5])))
            for step in range(rng.randint(2, 4)):
                if m.get_tile(rx + step, ry) != water_t and m.get_tile(rx + step, ry) != road_t:
                    m.objects.append(MapObject(rx + step, ry, 0, OBJ_MAP_ITEM, 1, 0))

        m.dirty = True
        return m

    def save(self, path: Optional[str] = None) -> str:
        target = path or self.filepath
        if not target:
            raise ValueError("Nenhum caminho especificado.")

        name_bytes = self.name.encode("ascii", errors="replace")[:49]
        name_field = name_bytes + b"\x00" + (b"\xcc" * (49 - len(name_bytes)))

        header = bytearray(62)
        struct.pack_into("<HH", header, 0, self.width, self.height)
        header[4:54] = name_field
        header[54] = 0x02
        header[55] = 0xCC
        struct.pack_into("<H", header, 56, len(self.objects))
        header[58] = self.planet_id & 0xFF
        header[59] = 0xCC
        struct.pack_into("<H", header, 60, len(self.zones))

        zones_buf = bytearray()
        for z in self.zones:
            zones_buf += struct.pack("<HHHH", max(0, z.x), max(0, z.y), max(1, z.w), max(1, z.h))

        objs_buf = bytearray()
        for o in self.objects:
            objs_buf += struct.pack(
                "<HHBBBBII",
                max(0, min(self.width - 1, o.x)),
                max(0, min(self.height - 1, o.y)),
                o.owner & 0xFF, o.otype & 0xFF, o.oid & 0xFF, o.blevel & 0xFF,
                o.extra1 & 0xFFFFFFFF, o.extra2 & 0xFFFFFFFF,
            )

        tiles_buf = struct.pack(f"<{self.width * self.height}H", *self.tiles)
        os.makedirs(os.path.dirname(os.path.abspath(target)), exist_ok=True)
        with open(target, "wb") as f:
            f.write(header)
            f.write(zones_buf)
            f.write(objs_buf)
            f.write(tiles_buf)

        self.filepath = target
        self.dirty = False
        return target

    def get_tile(self, tx: int, ty: int) -> int:
        if 0 <= tx < self.width and 0 <= ty < self.height:
            return self.tiles[ty * self.width + tx]
        return 0

    def set_tile(self, tx: int, ty: int, tile_id: int) -> bool:
        if 0 <= tx < self.width and 0 <= ty < self.height:
            idx = ty * self.width + tx
            if self.tiles[idx] != tile_id:
                self.tiles[idx] = tile_id
                self.dirty = True
                return True
        return False

    def flood_fill(self, start_x: int, start_y: int, new_tile: int) -> bool:
        if not (0 <= start_x < self.width and 0 <= start_y < self.height):
            return False
        target_tile = self.get_tile(start_x, start_y)
        if target_tile == new_tile:
            return False
        stack = [(start_x, start_y)]
        visited = set()
        changed = False
        while stack:
            cx, cy = stack.pop()
            if (cx, cy) in visited:
                continue
            visited.add((cx, cy))
            if self.get_tile(cx, cy) == target_tile:
                self.tiles[cy * self.width + cx] = new_tile
                changed = True
                if cx > 0: stack.append((cx - 1, cy))
                if cx + 1 < self.width: stack.append((cx + 1, cy))
                if cy > 0: stack.append((cx, cy - 1))
                if cy + 1 < self.height: stack.append((cx, cy + 1))
        if changed:
            self.dirty = True
        return changed


class UndoStack:
    def __init__(self, max_steps: int = 50):
        self.max_steps = max_steps
        self._undo: List[Tuple[bytes, List[MapObject], List[ZoneRect]]] = []
        self._redo: List[Tuple[bytes, List[MapObject], List[ZoneRect]]] = []

    def _snapshot(self, zmap: ZodMap):
        return (struct.pack(f"<{len(zmap.tiles)}H", *zmap.tiles), copy.deepcopy(zmap.objects), copy.deepcopy(zmap.zones))

    def _restore(self, zmap: ZodMap, snap):
        t_bytes, objs, zones = snap
        zmap.tiles = list(struct.unpack(f"<{zmap.width * zmap.height}H", t_bytes))
        zmap.objects = copy.deepcopy(objs)
        zmap.zones = copy.deepcopy(zones)
        zmap.dirty = True

    def push(self, zmap: ZodMap):
        self._undo.append(self._snapshot(zmap))
        if len(self._undo) > self.max_steps:
            self._undo.pop(0)
        self._redo.clear()

    def undo(self, zmap: ZodMap) -> bool:
        if not self._undo:
            return False
        self._redo.append(self._snapshot(zmap))
        self._restore(zmap, self._undo.pop())
        return True

    def redo(self, zmap: ZodMap) -> bool:
        if not self._redo:
            return False
        self._undo.append(self._snapshot(zmap))
        self._restore(zmap, self._redo.pop())
        return True


def render_map_pil(game_dir: str, map_path: str):
    from PIL import Image
    m = ZodMap.load(map_path)
    pname = PLANETS.get(m.planet_id, "desert")
    bmp = os.path.join(game_dir, "assets", "planets", f"{pname}.bmp")
    if not os.path.exists(bmp):
        bmp = os.path.join(game_dir, "assets", "planets", "desert.bmp")
    ts = Image.open(bmp).convert("RGBA")
    cols = ts.width // 16
    tile_imgs = [ts.crop(((i % cols) * 16, (i // cols) * 16, (i % cols + 1) * 16, (i // cols + 1) * 16)) for i in range(cols * (ts.height // 16))]

    canvas = Image.new("RGBA", (m.width * 16, m.height * 16), (0, 0, 0, 255))
    for r in range(m.height):
        for c in range(m.width):
            tid = m.tiles[r * m.width + c]
            if 0 <= tid < len(tile_imgs):
                canvas.paste(tile_imgs[tid], (c * 16, r * 16))

    def _load_rgba(rel):
        fp = os.path.join(game_dir, "assets", *rel.split("/"))
        if not os.path.exists(fp):
            return None
        im = Image.open(fp).convert("RGBA")
        px = im.load()
        for y in range(im.height):
            for x in range(im.width):
                if px[x, y][:3] == (255, 0, 255):
                    px[x, y] = (0, 0, 0, 0)
        return im

    rock_set = {(o.x, o.y) for o in m.objects if o.otype == OBJ_MAP_ITEM and o.oid == 1}
    rk = _load_rgba(f"planets/rocks_{pname}.png")
    if rk and rock_set:
        ordered = sorted(rock_set, key=lambda p: (p[1], p[0]))
        for (rx, ry) in ordered:
            if (rx, ry + 1) not in rock_set:
                w_, e = (rx - 1, ry) in rock_set, (rx + 1, ry) in rock_set
                tc = 3 if (not w_ and not e) else (0 if not w_ else (2 if not e else 1))
                canvas.alpha_composite(rk.crop((tc * 16, 48, tc * 16 + 16, 64)), (rx * 16, (ry + 1) * 16))
                if (rx, ry + 2) not in rock_set and ry + 2 < m.height:
                    canvas.alpha_composite(rk.crop((tc * 16, 64, tc * 16 + 16, 80)), (rx * 16, (ry + 2) * 16))
        for (rx, ry) in ordered:
            n, s = (rx, ry - 1) in rock_set, (rx, ry + 1) in rock_set
            w_, e = (rx - 1, ry) in rock_set, (rx + 1, ry) in rock_set
            tc = 3 if (not w_ and not e) else (0 if not w_ else (2 if not e else 1))
            tr = 2 if (not n and not s) else (0 if not n else (2 if not s else 1))
            canvas.alpha_composite(rk.crop((tc * 16, tr * 16, tc * 16 + 16, tr * 16 + 16)), (rx * 16, ry * 16))

    spr_cache = {}
    for o in sorted(m.objects, key=lambda item: (item.y, item.x)):
        if o.otype == OBJ_MAP_ITEM and o.oid == 1:
            continue
        ow_name = OWNERS.get(o.owner % 5, "null")
        key = (o.otype, o.oid, ow_name)
        if key not in spr_cache:
            rel = None
            if o.otype == OBJ_BUILDING:
                bmap = {0: f"buildings/fort/fort_{pname}_front.png", 1: f"buildings/fort/fort_{pname}_back.png",
                        2: f"buildings/radar/base_{pname}.png", 3: f"buildings/vehicle/base_{pname}.png",
                        4: f"buildings/robot/base_{pname}.png", 5: f"buildings/repair/base_{pname}.png"}
                rel = bmap.get(o.oid)
            elif o.otype == OBJ_MAP_ITEM:
                rel = f"other/flag_{ow_name}_0.png" if o.oid == 0 else ("other/map_items/grenades.png" if o.oid == 2 else (f"other/map_items/hut_{pname}.png" if o.oid == 4 else f"other/map_items/map_object{o.oid - 5}.png"))
            elif o.otype == OBJ_VEHICLE:
                vdirs = {0: "jeep", 1: "light", 2: "medium", 3: "heavy", 4: "apc", 5: "missile_launcher", 6: "crane"}
                fd = vdirs.get(o.oid, "jeep")
                rel = ("units/vehicles/jeep/empty_r180.png" if o.oid == 0 else f"units/vehicles/{fd}/empty.png") if o.owner == 0 else f"units/vehicles/{fd}/base_{ow_name}_r180_n00.png"
            elif o.otype == OBJ_ROBOT:
                rel = f"units/robots/stand_{'red' if ow_name == 'null' else ow_name}_r180.png"
            spr_cache[key] = _load_rgba(rel) if rel else None
        sp = spr_cache[key]
        if sp:
            px_x, px_y = o.x * 16, o.y * 16
            if o.otype != OBJ_BUILDING and not (o.otype == OBJ_MAP_ITEM and o.oid >= 4):
                px_x -= (sp.width - 16) // 2
                px_y -= (sp.height - 16) // 2
            canvas.alpha_composite(sp, (max(0, px_x), max(0, px_y)))
            if o.otype == OBJ_BUILDING and o.oid in (0, 1):
                ff = _load_rgba(f"buildings/fort/flag_{ow_name}_n00.png")
                if ff:
                    canvas.alpha_composite(ff, (max(0, px_x + 64), max(0, px_y + (18 if o.oid == 0 else 6))))
    return canvas.convert("RGB")
