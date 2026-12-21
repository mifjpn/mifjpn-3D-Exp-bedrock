from pathlib import Path
import numpy as np
from PIL import Image

from exp_solver import fbm_2d, height_to_normal_dx, save_pbr_triplet, write_json_nobom

def build_3d_exp_textures(pack_root: Path):
    # 1. Vanilla fallback override: textures/entity/experience_orb.png (4x4 grid of 11 distinct pulsing emerald-gold crystal orbs = 256x256, 64x64 per tile)
    ent_dir = pack_root / "textures" / "entity"
    grid = 4
    tile = 64
    sz = grid * tile
    atlas_rgb = np.zeros((sz, sz, 3), dtype=np.float32)
    atlas_a = np.zeros((sz, sz), dtype=np.uint8)
    atlas_h = np.zeros((sz, sz), dtype=np.float32)
    atlas_e = np.zeros((sz, sz), dtype=np.uint8)
    atlas_r = np.full((sz, sz), 36, dtype=np.uint8)

    yy, xx = np.meshgrid(np.linspace(-1.0, 1.0, tile, dtype=np.float32), np.linspace(-1.0, 1.0, tile, dtype=np.float32), indexing="ij")

    for idx in range(16):
        ph = (idx / 11.0) * 2.0 * np.pi
        # Positional & angular jitter per frame
        jx = 0.04 * np.sin(ph + 0.7)
        jy = 0.04 * np.cos(ph * 1.3 - 0.4)
        px, py = xx - jx, yy - jy
        rad = np.sqrt(px * px + py * py)
        ang = np.arctan2(py, px)

        # Faceted octagonal gem envelope + micro-noise perturbation
        facet = np.cos(4.0 * ang + ph * 0.5) * 0.045
        n_turb = fbm_2d((px + 2.0) * 5.5, (py + 2.0) * 5.5, octaves=4, seed=101 + idx * 17)
        eff_r = rad + facet + (n_turb - 0.5) * 0.055

        in_gem = eff_r <= 0.76
        dome = np.sqrt(np.clip(1.0 - (eff_r / 0.76) ** 2, 0.0, 1.0))
        halo = np.exp(-(rad ** 2) * 3.1)

        # Dynamic emerald <-> lime-gold chromatic shift across vanilla orb cycle
        hue_mix = 0.5 + 0.5 * np.sin(ph)
        c_emerald = np.array([0.16, 0.96, 0.42], np.float32)
        c_gold = np.array([0.84, 1.00, 0.22], np.float32)
        base_col = c_emerald * (1.0 - hue_mix) + c_gold * hue_mix

        ridge = np.abs(np.sin(4.0 * ang + rad * 6.0))
        core_glow = np.exp(-(rad ** 2) * 9.5)
        c_tile = base_col * (0.55 + 0.55 * dome[..., None] + 0.25 * ridge[..., None]) + np.array([0.95, 1.0, 0.85], np.float32) * (core_glow[..., None] * 0.85)
        c_tile = np.where(in_gem[..., None], np.clip(c_tile, 0.0, 1.0), base_col * (halo[..., None] * 0.65))

        a_tile = np.where(in_gem, np.clip(0.86 + 0.14 * dome, 0.0, 1.0), np.clip(halo * 0.55, 0.0, 0.52))
        h_tile = np.where(in_gem, 0.35 + dome * 0.52 + ridge * 0.13, halo * 0.15)
        e_tile = np.clip(np.rint((np.where(in_gem, 175.0 + core_glow * 80.0, halo * 120.0))), 0, 255).astype(np.uint8)
        r_tile = np.where(in_gem, 22, 90).astype(np.uint8)

        gr, gc = idx // grid, idx % grid
        y0, y1 = gr * tile, (gr + 1) * tile
        x0, x1 = gc * tile, (gc + 1) * tile
        atlas_rgb[y0:y1, x0:x1] = c_tile
        atlas_a[y0:y1, x0:x1] = np.clip(np.rint(a_tile * 255.0), 0, 255).astype(np.uint8)
        atlas_h[y0:y1, x0:x1] = h_tile
        atlas_e[y0:y1, x0:x1] = e_tile
        atlas_r[y0:y1, x0:x1] = r_tile

    orb_rgba = np.concatenate([np.clip(np.rint(atlas_rgb * 255.0), 0, 255).astype(np.uint8), atlas_a[..., None]], axis=-1)
    orb_norm = height_to_normal_dx(atlas_h, strength=3.8)
    orb_mer = np.stack([np.zeros((sz, sz), dtype=np.uint8), atlas_e, atlas_r, np.full((sz, sz), 255, dtype=np.uint8)], axis=-1)
    save_pbr_triplet(ent_dir, "experience_orb", orb_rgba, orb_norm, orb_mer)

    # 2. Dedicated 128x128 3D Crystal UV Atlas for custom 3D Experience Orb Geometry (textures/entity/mifjpn_exp/exp_crystal_3d.png)
    # TL (0..64, 0..64): Outer translucent emerald-crystal shell
    # TR (64..128, 0..64): Incandescent golden-lime inner energy nucleus
    # BL (0..64, 64..128): Orbiting starlight / rune shards
    # BR (64..128, 64..128): Equator prism ring facets
    cs = 128
    cy, cx = np.meshgrid(np.linspace(0.0, 1.0, cs, endpoint=False, dtype=np.float32), np.linspace(0.0, 1.0, cs, endpoint=False, dtype=np.float32), indexing="ij")
    cn = fbm_2d(cx * 16.0, cy * 16.0, octaves=5, seed=313)
    cn2 = fbm_2d(cx * 32.0 + 4.2, cy * 32.0 - 1.9, octaves=4, seed=359)

    c_rgb = np.zeros((cs, cs, 3), dtype=np.float32)
    c_a = np.full((cs, cs), 255, dtype=np.uint8)
    c_h = np.zeros((cs, cs), dtype=np.float32)
    c_m = np.zeros((cs, cs), dtype=np.uint8)
    c_e = np.zeros((cs, cs), dtype=np.uint8)
    c_r = np.full((cs, cs), 26, dtype=np.uint8)

    # TL: Translucent faceted beryl-emerald crystal shell
    tl = (cx < 0.5) & (cy < 0.5)
    fx = np.abs((cx * 4.0) % 1.0 - 0.5) * 2.0
    fy = np.abs((cy * 4.0) % 1.0 - 0.5) * 2.0
    bevel = np.maximum(fx, fy)
    diag = np.abs(fx - fy)
    shell_col = (
        np.array([0.14, 0.88, 0.44], np.float32) * (0.62 + 0.45 * cn[..., None])
        + np.array([0.72, 1.00, 0.56], np.float32) * np.power(bevel, 2.4)[..., None] * 0.68
        + np.array([0.45, 0.98, 0.75], np.float32) * np.exp(-((diag) ** 2) / 0.04)[..., None] * 0.25
    )
    c_rgb = np.where(tl[..., None], np.clip(shell_col, 0.0, 1.0), c_rgb)
    c_a = np.where(tl, np.clip(np.rint((0.52 + 0.40 * (bevel ** 1.8)) * 255.0), 110, 242), c_a).astype(np.uint8)
    c_h = np.where(tl, 0.72 - 0.28 * (bevel ** 2) + cn2 * 0.08, c_h)
    c_e = np.where(tl, np.clip(np.rint(155.0 + bevel * 75.0), 130, 240), c_e).astype(np.uint8)
    c_r = np.where(tl, 18, c_r)

    # TR: Blazing golden-chartreuse plasma core
    tr = (cx >= 0.5) & (cy < 0.5)
    tx_c = (cx - 0.75) * 4.0
    ty_c = (cy - 0.25) * 4.0
    tr_r = np.sqrt(tx_c * tx_c + ty_c * ty_c)
    core_col = (
        np.array([0.82, 1.00, 0.28], np.float32) * (0.75 + 0.35 * cn2[..., None])
        + np.array([1.00, 1.00, 0.88], np.float32) * np.exp(-(tr_r ** 2) * 1.8)[..., None] * 0.65
    )
    c_rgb = np.where(tr[..., None], np.clip(core_col, 0.0, 1.0), c_rgb)
    c_a = np.where(tr, 252, c_a).astype(np.uint8)
    c_h = np.where(tr, 0.85 - tr_r * 0.20 + cn * 0.12, c_h)
    c_e = np.where(tr, 252, c_e).astype(np.uint8)
    c_r = np.where(tr, 14, c_r)

    # BL: Orbiting energy satellite shards (gold-emerald metallic crystal)
    bl = (cx < 0.5) & (cy >= 0.5)
    bx_c = np.abs((cx * 8.0) % 1.0 - 0.5) * 2.0
    by_c = np.abs((cy * 8.0) % 1.0 - 0.5) * 2.0
    shard_b = np.maximum(bx_c, by_c)
    shard_col = np.array([0.94, 0.86, 0.26], np.float32) * (0.68 + 0.42 * (1.0 - shard_b)[..., None]) + np.array([0.35, 1.0, 0.55], np.float32) * (shard_b[..., None] * 0.38)
    c_rgb = np.where(bl[..., None], np.clip(shard_col, 0.0, 1.0), c_rgb)
    c_a = np.where(bl, 238, c_a).astype(np.uint8)
    c_h = np.where(bl, 0.55 + (1.0 - shard_b) * 0.38, c_h)
    c_m = np.where(bl, 185, c_m).astype(np.uint8)
    c_e = np.where(bl, 225, c_e).astype(np.uint8)
    c_r = np.where(bl, 28, c_r)

    # BR: Gyroscopic prism ring band
    br = (cx >= 0.5) & (cy >= 0.5)
    stripe = 0.5 + 0.5 * np.sin((cx + cy) * np.pi * 16.0)
    ring_col = np.array([0.28, 0.96, 0.66], np.float32) * (0.65 + 0.42 * stripe[..., None])
    c_rgb = np.where(br[..., None], np.clip(ring_col, 0.0, 1.0), c_rgb)
    c_a = np.where(br, 210, c_a).astype(np.uint8)
    c_h = np.where(br, 0.50 + stripe * 0.32, c_h)
    c_m = np.where(br, 140, c_m).astype(np.uint8)
    c_e = np.where(br, 210, c_e).astype(np.uint8)
    c_r = np.where(br, 24, c_r)

    c_rgba = np.concatenate([np.clip(np.rint(c_rgb * 255.0), 0, 255).astype(np.uint8), c_a[..., None]], axis=-1)
    c_norm = height_to_normal_dx(c_h, strength=3.8)
    c_mer = np.stack([c_m, c_e, c_r, np.full((cs, cs), 255, dtype=np.uint8)], axis=-1)
    save_pbr_triplet(ent_dir / "mifjpn_exp", "exp_crystal_3d", c_rgba, c_norm, c_mer)

def build_3d_exp_geometry_and_entity(pack_root: Path):
    # Custom Clean-Room 3D Polyhedral Crystal Geometry with positional & angular offsets ("jittered" bone origins/rotations)
    # Structure:
    # - root -> float_rig (3-axis Lissajous positional bobbing + wobble)
    #   - core_nucleus (4.2x4.2x4.2 inner incandescent cube + 45-deg rotated dual octahedron cross)
    #   - outer_crystal_a & outer_crystal_b (intersecting tilted polyhedral emerald cages, offset pivots)
    #   - gyro_ring (tilted prism collar)
    #   - satellite_1, satellite_2, satellite_3 (asymmetric off-axis orbiting micro-shards at jittered radii/heights)
    write_json_nobom(pack_root / "models" / "entity" / "mifjpn_xp_orb_3d.geo.json", {
        "format_version": "1.12.0",
        "minecraft:geometry": [{
            "description": {
                "identifier": "geometry.mifjpn.xp_orb_3d",
                "texture_width": 128,
                "texture_height": 128,
                "visible_bounds_width": 2,
                "visible_bounds_height": 2,
                "visible_bounds_offset": [0, 0.35, 0]
            },
            "bones": [
                {
                    "name": "float_rig",
                    "pivot": [0.0, 4.2, 0.0]
                },
                {
                    "name": "core_nucleus",
                    "parent": "float_rig",
                    "pivot": [0.15, 4.25, -0.12],
                    "rotation": [18.5, 32.0, -14.0],
                    "cubes": [
                        {"origin": [-1.45, 2.65, -1.72], "size": [3.2, 3.2, 3.2], "uv": [64, 0]}
                    ]
                },
                {
                    "name": "outer_crystal_a",
                    "parent": "float_rig",
                    "pivot": [-0.12, 4.18, 0.14],
                    "rotation": [35.2, 45.0, 12.5],
                    "cubes": [
                        {"origin": [-2.72, 1.58, -2.46], "size": [5.2, 5.2, 5.2], "uv": [0, 0]}
                    ]
                },
                {
                    "name": "outer_crystal_b",
                    "parent": "float_rig",
                    "pivot": [0.14, 4.24, -0.10],
                    "rotation": [-28.5, -37.0, 41.5],
                    "cubes": [
                        {"origin": [-2.36, 1.74, -2.60], "size": [5.0, 5.0, 5.0], "uv": [0, 0]}
                    ]
                },
                {
                    "name": "gyro_ring",
                    "parent": "float_rig",
                    "pivot": [0.0, 4.2, 0.0],
                    "rotation": [16.0, 12.0, -22.0],
                    "cubes": [
                        {"origin": [-3.6, 3.75, -3.6], "size": [7.2, 0.9, 7.2], "uv": [64, 64]}
                    ]
                },
                {
                    "name": "orbit_hub",
                    "parent": "float_rig",
                    "pivot": [0.0, 4.2, 0.0]
                },
                {
                    "name": "satellite_1",
                    "parent": "orbit_hub",
                    "pivot": [4.35, 5.35, 0.45],
                    "rotation": [24.0, 15.0, 38.0],
                    "cubes": [
                        {"origin": [3.65, 4.65, -0.25], "size": [1.4, 1.4, 1.4], "uv": [0, 64]}
                    ]
                },
                {
                    "name": "satellite_2",
                    "parent": "orbit_hub",
                    "pivot": [-2.55, 3.05, 3.72],
                    "rotation": [-31.0, 42.0, -19.0],
                    "cubes": [
                        {"origin": [-3.15, 2.45, 3.12], "size": [1.2, 1.2, 1.2], "uv": [0, 64]}
                    ]
                },
                {
                    "name": "satellite_3",
                    "parent": "orbit_hub",
                    "pivot": [-2.18, 4.85, -3.95],
                    "rotation": [41.0, -26.0, 17.0],
                    "cubes": [
                        {"origin": [-2.83, 4.20, -4.60], "size": [1.3, 1.3, 1.3], "uv": [0, 64]}
                    ]
                }
            ]
        }]
    })

    # 3-Axis Lissajous positional sway + counter-rotating polyhedral shells + gyroscopic satellites
    write_json_nobom(pack_root / "animations" / "mifjpn_xp_orb_3d.animation.json", {
        "format_version": "1.8.0",
        "animations": {
            "animation.mifjpn.xp_orb_3d.float_spin": {
                "loop": True,
                "bones": {
                    "float_rig": {
                        "position": [
                            "math.sin(query.life_time * 145.0 + query.Variant * 37.0) * 0.65",
                            "math.sin(query.life_time * 210.0 + query.Variant * 53.0) * 1.15 + 0.55",
                            "math.cos(query.life_time * 162.0 + query.Variant * 29.0) * 0.65"
                        ],
                        "scale": "0.86 + math.sin(query.life_time * 260.0) * 0.06"
                    },
                    "core_nucleus": {
                        "rotation": [
                            "query.life_time * -195.0",
                            "query.life_time * 240.0",
                            "query.life_time * 130.0"
                        ],
                        "scale": "0.94 + math.sin(query.life_time * 420.0) * 0.10"
                    },
                    "outer_crystal_a": {
                        "rotation": [
                            "query.life_time * 110.0",
                            "query.life_time * 155.0",
                            "math.sin(query.life_time * 180.0) * 18.0"
                        ]
                    },
                    "outer_crystal_b": {
                        "rotation": [
                            "query.life_time * -125.0",
                            "query.life_time * -140.0",
                            "math.cos(query.life_time * 170.0) * 20.0"
                        ]
                    },
                    "gyro_ring": {
                        "rotation": [
                            "math.sin(query.life_time * 140.0) * 28.0",
                            "query.life_time * -220.0",
                            "math.cos(query.life_time * 135.0) * 24.0"
                        ]
                    },
                    "orbit_hub": {
                        "rotation": [
                            "math.sin(query.life_time * 95.0) * 16.0",
                            "query.life_time * 275.0",
                            "math.cos(query.life_time * 110.0) * 16.0"
                        ]
                    }
                }
            }
        }
    })

    write_json_nobom(pack_root / "render_controllers" / "mifjpn_xp_orb_3d.render_controllers.json", {
        "format_version": "1.8.0",
        "render_controllers": {
            "controller.render.mifjpn.xp_orb_3d": {
                "geometry": "Geometry.default",
                "materials": [{"*": "Material.default"}],
                "textures": ["Texture.default"],
                "ignore_lighting": True
            }
        }
    })

    write_json_nobom(pack_root / "entity" / "xp_orb.entity.json", {
        "format_version": "1.10.0",
        "minecraft:client_entity": {
            "description": {
                "identifier": "minecraft:xp_orb",
                "materials": {
                    "default": "entity_alphablend"
                },
                "textures": {
                    "default": "textures/entity/mifjpn_exp/exp_crystal_3d"
                },
                "geometry": {
                    "default": "geometry.mifjpn.xp_orb_3d"
                },
                "animations": {
                    "float_spin": "animation.mifjpn.xp_orb_3d.float_spin"
                },
                "scripts": {
                    "animate": ["float_spin"]
                },
                "render_controllers": ["controller.render.mifjpn.xp_orb_3d"]
            }
        }
    })

def build_pack_icon(dst_png: Path):
    # Procedural 128x128 3D polyhedral emerald-gold XP crystal emblem with orbiting shards (zero external png)
    res = 128
    yy, xx = np.meshgrid(np.linspace(-1.0, 1.0, res, dtype=np.float32), np.linspace(-1.0, 1.0, res, dtype=np.float32), indexing="ij")
    r = np.sqrt(xx * xx + yy * yy)

    # Deep nocturnal obsidian-indigo backdrop with emerald radial bloom
    bg = (
        np.array([0.04, 0.08, 0.12], np.float32) * (1.0 - np.clip(r * 0.55, 0.0, 0.7))[..., None]
        + np.array([0.10, 0.46, 0.28], np.float32) * np.exp(-(r ** 2) * 2.3)[..., None] * 0.72
        + np.array([0.65, 0.92, 0.24], np.float32) * np.exp(-(r ** 2) * 7.5)[..., None] * 0.45
    )

    # Ray-projected octahedral 3D crystal silhouette (|x|*a + |y|*b <= R) with rotated dual facets
    a1 = 0.34
    rx1 = xx * np.cos(a1) - yy * np.sin(a1)
    ry1 = xx * np.sin(a1) + yy * np.cos(a1)
    oct1 = np.abs(rx1) * 1.05 + np.abs(ry1) * 0.88

    a2 = -0.44
    rx2 = xx * np.cos(a2) - yy * np.sin(a2)
    ry2 = xx * np.sin(a2) + yy * np.cos(a2)
    oct2 = np.abs(rx2) * 0.94 + np.abs(ry2) * 1.08

    in_c1 = oct1 <= 0.58
    in_c2 = oct2 <= 0.54
    in_gem = in_c1 | in_c2

    facet_light1 = np.where(rx1 * ry1 >= 0.0, 0.92, 0.62) * np.where(ry1 < 0.0, 1.15, 0.82)
    facet_light2 = np.where(rx2 < 0.0, 1.08, 0.74)
    ridge = np.exp(-((np.abs(rx1) * 18.0) ** 2)) + np.exp(-((np.abs(ry1) * 18.0) ** 2))
    core = np.exp(-(r ** 2) * 14.0)

    gem_col = (
        np.array([0.15, 0.92, 0.44], np.float32) * facet_light1[..., None] * 0.68
        + np.array([0.52, 0.98, 0.25], np.float32) * facet_light2[..., None] * 0.38
        + np.array([0.85, 1.00, 0.68], np.float32) * np.clip(ridge, 0.0, 1.0)[..., None] * 0.42
        + np.array([1.00, 1.00, 0.86], np.float32) * core[..., None] * 0.90
    )

    out = np.where(in_gem[..., None], np.clip(gem_col, 0.0, 1.0), bg)

    # Three orbiting golden-lime satellite shards at jittered positions
    for sx, sy, sr in [(-0.62, -0.44, 0.12), (0.64, -0.28, 0.10), (0.48, 0.56, 0.11)]:
        sd = np.abs(xx - sx) + np.abs(yy - sy)
        s_halo = np.exp(-(((xx - sx) ** 2 + (yy - sy) ** 2)) / (sr * sr * 1.8))
        out = out + np.array([0.75, 1.0, 0.32], np.float32) * s_halo[..., None] * 0.38
        out = np.where((sd <= sr)[..., None], np.array([0.98, 0.96, 0.52], np.float32), out)

    border = ((np.abs(xx) > 0.92) | (np.abs(yy) > 0.92)) & ((np.abs(xx) < 0.97) & (np.abs(yy) < 0.97))
    out = np.where(border[..., None], np.array([0.38, 0.94, 0.48], np.float32), out)

    u8 = np.concatenate([np.clip(np.rint(np.clip(out, 0.0, 1.0) * 255.0), 0, 255).astype(np.uint8), np.full((res, res, 1), 255, dtype=np.uint8)], axis=-1)
    dst_png.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(u8, mode="RGBA").save(dst_png, format="PNG", compress_level=5)
