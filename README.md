# Mifjpn 3D Experience Orbs PBR — Bedrock Edition

![Bedrock](https://img.shields.io/badge/Bedrock_Edition-26.0%2B-0078D4?style=flat-square)
![Engine](https://img.shields.io/badge/min__engine__version-1.26.0-1f6feb?style=flat-square)
![Entity](https://img.shields.io/badge/3D_Entity-minecraft%3Axp__orb-10b981?style=flat-square)
![Pipeline](https://img.shields.io/badge/RenderDragon-Vibrant_Visuals_PBR-8957e5?style=flat-square)
![License](https://img.shields.io/badge/License-MIT-2ea043?style=flat-square)

Procedural **3D Polyhedral Experience Crystal Entity & Emissive PBR Overlay (`Mifjpn-3D-Exp-Bedrock.mcpack`)** engineered for **Minecraft Bedrock Edition 26.0+** (`min_engine_version: 1.26.0`, RenderDragon / Vibrant Visuals).

外部画像や第三者モデルを使用せず、3軸リサージュ浮遊揺らぎ＋逆回転する多面体エメラルド結晶ケージ・白熱コア・非対称衛星シャードで構成された統合版ネイティブ `minecraft:xp_orb` 3Dジオメトリと、立体法線（`_normal`）・高輝度発光（`_mer`）テクスチャ一式を `NumPy` + `Pillow` から完全自動合成する立体経験値オーブ PBR パック（MITライセンス）です。

---

## Key Features / 技術仕様

* **3D Polyhedral Crystal & Asymmetric Orbiting Shards (`entity/xp_orb.entity.json`)**
  * Replaces flat 2D `minecraft:xp_orb` billboards with an intersecting dual-cage emerald polyhedron, incandescent chartreuse-gold inner nucleus, tilted gyroscopic prism collar, and 3 off-axis orbiting micro-shards.
* **3-Axis Lissajous Positional Sway & Counter-Spin Kinematics (`animations/`)**
  * Variant-phase-shifted 3D floating bobbing (`float_rig`) combined with independent counter-rotation across inner core, dual outer crystal shells, gyro ring, and satellite hub.
* **RenderDragon Refractive & Emissive PBR (`_normal` + `_mer` + `.texture_set.json`)**
  * DirectX (`-Y`) beveled crystal facet normals (`R=14..28`), metallic gold-emerald shard accents (`M=185`), and high-energy emissive plasma channels (`E=155..252`), plus a 256x256 (16-tile) faceted `experience_orb.png` fallback atlas.

---

## Architecture / モジュール構成

| Path | Description |
| :--- | :--- |
| **`Mifjpn-3D-Exp-Bedrock.mcpack`** | Compiled Bedrock 26.0+ 3D polyhedral experience orb PBR resource pack |
| `Mifjpn-3D-Exp-Bedrock/` | Unpacked 3D `.geo.json`, `xp_orb.entity.json`, animations, render controller, PBR textures & `pack_icon.png` |
| `exp_solver.py` | Noise perturbation, Gaussian kernel & DirectX (`-Y`) normal/MER serializer |
| `exp_assets.py` | 3D crystal UV atlas, 16-tile fallback orb sheet, jittered polyhedral `.geo.json` & procedural `pack_icon.png` |
| `build_exp_bedrock.py` | Clean build & `.mcpack` packager |

---

## Installation & Load Order / 導入と推奨ロード順

Import `Mifjpn-3D-Exp-Bedrock.mcpack` into Minecraft Bedrock Edition 26.0+ and place it **above** your base texture pack in **Active Resource Packs**:
（`.mcpack` を開くと、統合版へのインポートができます。リソースパック画面でベーステクスチャより**上**に配置してください）

1. **[`Mifjpn-PT-Clouds-Refurbish-Bedrock-Shader.mcpack`](https://github.com/mifjpn/mifjpn-pt-clouds-refurbish-addon)** *(or Clouds / Standard PT shader)*
2. **`Mifjpn-3D-Exp-Bedrock.mcpack`** — *3D polyhedral experience crystals & Lissajous orbital PBR*
3. **[`Mifjpn-3D-Bottles-Bedrock.mcpack`](https://github.com/mifjpn/Mifjpn-3D-bottols-bedrock)** *(3D attachable flasks & 128x refractive PBR bottles)*
4. **[`Mifjpn-Bow-Arrow-Bedrock.mcpack`](https://github.com/mifjpn/Mifjpn-Bow-Arrow-betrock)** *(128x 3D-relief bow & arrow PBR overlay)*
5. **[`Mifjpn-Fire3D-Bedrock.mcpack`](https://github.com/mifjpn/Mifjpn-Fire3D-bedrock)** *(3D-relief fire & campfire PBR overlay)*
6. **[`Mifjpn-x128-FastLeaves.mcpack`](https://github.com/mifjpn/Mifjpn-x128-bedrock-texture)** *(Optional opaque foliage overlay)*
7. **[`Mifjpn-x128-Texture.mcpack`](https://github.com/mifjpn/Mifjpn-x128-bedrock-texture)** *(Base 128x128 PBR material pack)*

---

## License

MIT License
