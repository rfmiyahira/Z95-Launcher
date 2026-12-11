import os
import pygame
from z95_map_core import (
    PLANETS, OWNERS,
    OBJ_BUILDING, OBJ_CANNON, OBJ_VEHICLE, OBJ_ROBOT, OBJ_MAP_ITEM,
)

TEAM_COLORS = {
    0: (190, 190, 190),
    1: (235, 65, 65),
    2: (70, 135, 245),
    3: (65, 205, 95),
    4: (240, 210, 55),
}

OBJECT_CATALOG = [
    (OBJ_BUILDING, 0, "Fort (South)", "Buildings", 0),
    (OBJ_BUILDING, 1, "Fort (North)", "Buildings", 0),
    (OBJ_BUILDING, 2, "Radar", "Buildings", 0),
    (OBJ_BUILDING, 3, "Vehicle Factory", "Buildings", 0),
    (OBJ_BUILDING, 4, "Robot Factory", "Buildings", 0),
    (OBJ_BUILDING, 5, "Repair Station", "Buildings", 0),
    (OBJ_BUILDING, 6, "Bridge (Vert)", "Buildings", 0),
    (OBJ_BUILDING, 7, "Bridge (Horiz)", "Buildings", 0),
    (OBJ_CANNON, 0, "Gatling Cannon", "Cannons", 204),
    (OBJ_CANNON, 1, "Gun Cannon", "Cannons", 204),
    (OBJ_CANNON, 2, "Howitzer", "Cannons", 204),
    (OBJ_CANNON, 3, "Missile Cannon", "Cannons", 204),
    (OBJ_VEHICLE, 0, "Jeep", "Vehicles", 204),
    (OBJ_VEHICLE, 1, "Light Tank", "Vehicles", 204),
    (OBJ_VEHICLE, 2, "Medium Tank", "Vehicles", 204),
    (OBJ_VEHICLE, 3, "Heavy Tank", "Vehicles", 204),
    (OBJ_VEHICLE, 4, "APC", "Vehicles", 204),
    (OBJ_VEHICLE, 5, "Missile Launcher", "Vehicles", 204),
    (OBJ_VEHICLE, 6, "Crane", "Vehicles", 204),
    (OBJ_ROBOT, 0, "Grunt Squad", "Robots", 204),
    (OBJ_ROBOT, 1, "Psycho Squad", "Robots", 204),
    (OBJ_ROBOT, 2, "Sniper Squad", "Robots", 204),
    (OBJ_ROBOT, 3, "Tough Squad", "Robots", 204),
    (OBJ_ROBOT, 4, "Pyro Squad", "Robots", 204),
    (OBJ_ROBOT, 5, "Laser Squad", "Robots", 204),
    (OBJ_MAP_ITEM, 0, "Zone Flag", "Items", 204),
    (OBJ_MAP_ITEM, 1, "Rock / Mountain", "Items", 204),
    (OBJ_MAP_ITEM, 2, "Grenades Box", "Items", 204),
    (OBJ_MAP_ITEM, 3, "Rockets Box", "Items", 204),
    (OBJ_MAP_ITEM, 4, "Planet Hut", "Items", 204),
    (OBJ_MAP_ITEM, 5, "Prop #0 (Cactus/Tree)", "Items", 204),
    (OBJ_MAP_ITEM, 11, "Prop #6", "Items", 204),
    (OBJ_MAP_ITEM, 12, "Prop #7", "Items", 204),
    (OBJ_MAP_ITEM, 13, "Prop #8", "Items", 204),
    (OBJ_MAP_ITEM, 14, "Prop #9", "Items", 204),
    (OBJ_MAP_ITEM, 15, "Prop #10", "Items", 204),
    (OBJ_MAP_ITEM, 20, "Prop #15 (Barrel)", "Items", 204),
    (OBJ_MAP_ITEM, 21, "Prop #16 (Barrel)", "Items", 204),
]

CATALOG_LABELS = {(o[0], o[1]): o[2] for o in OBJECT_CATALOG}
for _i in range(22):
    CATALOG_LABELS.setdefault((OBJ_MAP_ITEM, 5 + _i), f"Map Prop #{_i}")


class AssetBank:
    def __init__(self, game_dir: str):
        self.game_dir = game_dir
        self.planet_id = -1
        self.planet_name = "desert"
        self.tile_surfs = []
        self.tile_passable = []
        self.tile_avg_colors = []
        self.rocks_surf = None
        self.sprites = {}
        self.anim_sprites = {}
        self.bld_overlays = {}
        self.flags = {}
        self.fort_flags = {}
        self._zoom_cache_key = None
        self._tile_scaled = {}

    def _load_png(self, rel_path: str):
        fp = os.path.join(self.game_dir, "assets", *rel_path.split("/"))
        if not os.path.exists(fp):
            return None
        surf = pygame.image.load(fp).convert_alpha()
        px = pygame.PixelArray(surf)
        px.replace((255, 0, 255, 255), (0, 0, 0, 0))
        del px
        return surf

    def _load_seq(self, pattern_fn, count: int):
        frames = []
        for i in range(count):
            s = self._load_png(pattern_fn(i))
            if s:
                frames.append(s)
        return frames
    def ensure_planet(self, planet_id: int):
        if planet_id == self.planet_id and self.tile_surfs:
            return
        self.planet_id = planet_id
        pname = PLANETS.get(planet_id, "desert")
        self.planet_name = pname

        bmp = os.path.join(self.game_dir, "assets", "planets", f"{pname}.bmp")
        if not os.path.exists(bmp):
            bmp = os.path.join(self.game_dir, "assets", "planets", "desert.bmp")
        tileset = pygame.image.load(bmp).convert()

        self.tile_surfs = []
        self.tile_avg_colors = []
        cols = tileset.get_width() // 16
        rows = tileset.get_height() // 16
        for r in range(rows):
            for c in range(cols):
                sub = pygame.Surface((16, 16))
                sub.blit(tileset, (0, 0), (c * 16, r * 16, 16, 16))
                self.tile_surfs.append(sub)
                self.tile_avg_colors.append(pygame.transform.average_color(sub)[:3])

        self.tile_passable = [True] * len(self.tile_surfs)
        ti_path = os.path.join(self.game_dir, "assets", "planets", f"{pname}.tileinfo")
        if os.path.exists(ti_path):
            raw = open(ti_path, "rb").read()
            for idx in range(min(len(self.tile_passable), len(raw) // 12)):
                self.tile_passable[idx] = (raw[idx * 12 + 1] == 0)

        self.rocks_surf = self._load_png(f"planets/rocks_{pname}.png")
        self.sprites = {
            (OBJ_BUILDING, 0): self._load_png(f"buildings/fort/fort_{pname}_front.png") or self._load_png("buildings/fort/fort_desert_front.png"),
            (OBJ_BUILDING, 1): self._load_png(f"buildings/fort/fort_{pname}_back.png") or self._load_png("buildings/fort/fort_desert_back.png"),
            (OBJ_BUILDING, 2): self._load_png(f"buildings/radar/base_{pname}.png"),
            (OBJ_BUILDING, 3): self._load_png(f"buildings/vehicle/base_{pname}.png"),
            (OBJ_BUILDING, 4): self._load_png(f"buildings/robot/base_{pname}.png"),
            (OBJ_BUILDING, 5): self._load_png(f"buildings/repair/base_{pname}.png"),
            (OBJ_BUILDING, 6): (lambda s: s.subsurface((0, 0, 64, 64)) if s and s.get_height() >= 64 else s)(self._load_png(f"planets/bridge_{pname}.png")),
            (OBJ_BUILDING, 7): (lambda s: s.subsurface((0, 128, 64, 64)) if s and s.get_height() >= 192 else s)(self._load_png(f"planets/bridge_{pname}.png")),
            (OBJ_CANNON, 0): self._load_png("units/cannons/gatling/empty_r180.png"),
            (OBJ_CANNON, 1): self._load_png("units/cannons/gun/place_null_n00.png") or self._load_png("units/cannons/gun/equiped_red_r180.png"),
            (OBJ_CANNON, 2): self._load_png("units/cannons/howitzer/empty_r180.png"),
            (OBJ_CANNON, 3): self._load_png("units/cannons/missile_cannon/empty_null.png"),
            (OBJ_MAP_ITEM, 2): self._load_png("other/map_items/grenades.png"),
            (OBJ_MAP_ITEM, 3): self._load_png("other/map_items/rockets.png"),
            (OBJ_MAP_ITEM, 4): self._load_png(f"other/map_items/hut_{pname}.png"),
        }
        for i in range(22):
            s = self._load_png(f"other/map_items/map_object{i}.png")
            if s:
                self.sprites[(OBJ_MAP_ITEM, 5 + i)] = s

        self.anim_sprites = {}
        veh_dirs = {0: "jeep", 1: "light", 2: "medium", 3: "heavy", 4: "apc", 5: "missile_launcher", 6: "crane"}
        empty_map = {
            0: "units/vehicles/jeep/empty_r180.png",
            1: "units/vehicles/light/empty.png",
            2: "units/vehicles/medium/empty_null.png",
            3: "units/vehicles/heavy/empty.png",
            4: "units/vehicles/apc/empty.png",
            5: "units/vehicles/missile_launcher/empty_null.png",
            6: "units/vehicles/crane/empty_null.png",
        }
        angles = ["r000", "r045", "r090", "r135", "r180", "r225", "r270", "r315"]
        self.dir_sprites = {}
        for oid, folder in veh_dirs.items():
            if oid == 0:
                for idx_a, ang in enumerate(angles):
                    sp = self._load_png(f"units/vehicles/jeep/empty_{ang}.png")
                    if sp:
                        self.dir_sprites[(OBJ_VEHICLE, 0, 0, idx_a)] = sp
                if (OBJ_VEHICLE, 0, 0, 4) in self.dir_sprites:
                    self.sprites[(OBJ_VEHICLE, 0, 0)] = self.dir_sprites[(OBJ_VEHICLE, 0, 0, 4)]
                    self.sprites[(OBJ_VEHICLE, 0)] = self.dir_sprites[(OBJ_VEHICLE, 0, 0, 4)]
            else:
                emp = self._load_png(empty_map[oid])
                if emp:
                    self.sprites[(OBJ_VEHICLE, oid, 0)] = emp
                    self.sprites[(OBJ_VEHICLE, oid)] = emp
            for ow_id, ow_name in OWNERS.items():
                if ow_id == 0:
                    continue
                seq = self._load_seq(lambda k, f=folder, c=ow_name: f"units/vehicles/{f}/base_{c}_r180_n{k:02d}.png", 3)
                if seq:
                    self.anim_sprites[(OBJ_VEHICLE, oid, ow_id)] = seq

        for oid in range(6):
            for ow_id, ow_name in OWNERS.items():
                col = "red" if ow_name == "null" else ow_name
                seq = self._load_seq(lambda k, c=col: f"units/robots/look_around_{c}_r180_n{k:02d}.png", 3)
                st = self._load_png(f"units/robots/stand_{col}_r180.png")
                if seq:
                    self.anim_sprites[(OBJ_ROBOT, oid, ow_id)] = seq
                elif st:
                    self.anim_sprites[(OBJ_ROBOT, oid, ow_id)] = [st]

        for ow_id, ow_name in OWNERS.items():
            col = "red" if ow_name == "null" else ow_name
            for cid, cname in [(0, "gatling"), (2, "howitzer"), (3, "missile_cannon")]:
                s = self._load_png(f"units/cannons/{cname}/fire_{col}_r180_n00.png") or self._load_png(f"units/cannons/{cname}/empty_{col}_r180.png")
                if s:
                    self.sprites[(OBJ_CANNON, cid, ow_id)] = s
            g_eq = self._load_png(f"units/cannons/gun/equiped_{col}_r180.png")
            if g_eq:
                self.sprites[(OBJ_CANNON, 1, ow_id)] = g_eq

        # Overlays animados dos predios (radar dish, fabricas spin, oficina chamine, placas de cor)
        self.bld_overlays = {
            "radar_dish": self._load_seq(lambda k: f"buildings/radar/dish_{k}.png", 8),
            "robot_spin": self._load_seq(lambda k: f"buildings/robot/spin_{k}.png", 8),
            "veh_spin": self._load_seq(lambda k: f"buildings/vehicle/spin_{k}.png", 8),
            "rep_smoke": self._load_seq(lambda k: f"buildings/repair/smoke_stack_{k}.png", 5),
            "team_plate": {},
        }
        for ow_id, ow_name in OWNERS.items():
            if ow_name != "null":
                self.bld_overlays["team_plate"][(2, ow_id)] = self._load_png(f"buildings/radar/{ow_name}.png")
                self.bld_overlays["team_plate"][(3, ow_id)] = self._load_png(f"buildings/vehicle/{ow_name}.png")
                self.bld_overlays["team_plate"][(4, ow_id)] = self._load_png(f"buildings/robot/{ow_name}.png")
                self.bld_overlays["team_plate"][(5, ow_id)] = self._load_png(f"buildings/repair/{ow_name}.png")

        self.flags = {k: self._load_seq(lambda i, v=v: f"other/flag_{v}_{i}.png", 4) for k, v in OWNERS.items()}
        self.fort_flags = {k: self._load_seq(lambda i, v=v: f"buildings/fort/flag_{v}_n{i:02d}.png", 4) for k, v in OWNERS.items()}
        self._zoom_cache_key = None

    def get_scaled_tile(self, tid: int, itpx: int):
        if self._zoom_cache_key != (self.planet_id, itpx):
            self._zoom_cache_key = (self.planet_id, itpx)
            self._tile_scaled.clear()
        if tid not in self._tile_scaled:
            if 0 <= tid < len(self.tile_surfs):
                self._tile_scaled[tid] = pygame.transform.scale(self.tile_surfs[tid], (itpx, itpx))
            else:
                self._tile_scaled[tid] = None
        return self._tile_scaled[tid]

    def get_object_sprite(self, otype: int, oid: int, owner: int, tick_ms: int = 0, dir_idx: int = 4):
        frame = (tick_ms // 160)
        if otype == OBJ_MAP_ITEM and oid == 0:
            seq = self.flags.get(owner) or self.flags.get(0) or []
            return seq[frame % len(seq)] if seq else None
        if (otype, oid, owner, dir_idx) in self.dir_sprites:
            return self.dir_sprites[(otype, oid, owner, dir_idx)]
        seq = self.anim_sprites.get((otype, oid, owner)) or self.anim_sprites.get((otype, oid, owner % 5))
        if seq:
            return seq[frame % len(seq)]
        if owner != 0 and (otype, oid, owner % 5) in self.sprites:
            return self.sprites[(otype, oid, owner % 5)]
        if owner != 0 and (otype, oid, owner) in self.sprites:
            return self.sprites[(otype, oid, owner)]
        return self.sprites.get((otype, oid))
