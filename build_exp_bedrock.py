import uuid
import time
import shutil
import zipfile
from pathlib import Path

from exp_solver import write_json_nobom
from exp_assets import (
    build_3d_exp_textures,
    build_3d_exp_geometry_and_entity,
    build_pack_icon,
)

BASE_DIR = Path.cwd()
PACK_DIR = BASE_DIR / "Mifjpn-3D-Exp-Bedrock"
MCPACK_PATH = BASE_DIR / "Mifjpn-3D-Exp-Bedrock.mcpack"

def package_mcpack(src_dir: Path, mcpack_path: Path):
    if mcpack_path.exists():
        mcpack_path.unlink()
    with zipfile.ZipFile(mcpack_path, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as zf:
        for fp in sorted(src_dir.rglob("*")):
            if fp.is_file():
                zf.write(fp, fp.relative_to(src_dir).as_posix())

def main():
    t0 = time.perf_counter()
    if PACK_DIR.exists():
        shutil.rmtree(PACK_DIR)
    PACK_DIR.mkdir(parents=True, exist_ok=True)

    print("[1/3] Synthesizing 3D polyhedral XP crystal PBR UV atlas & 16-tile experience_orb PBR fallback...")
    build_3d_exp_textures(PACK_DIR)

    print("[2/3] Generating Lissajous-jittered 3D polyhedral xp_orb geometry, counter-spin animations & pack_icon.png...")
    build_3d_exp_geometry_and_entity(PACK_DIR)
    build_pack_icon(PACK_DIR / "pack_icon.png")

    print("[3/3] Writing manifest.json (min_engine_version: [1, 26, 0]) & packaging Mifjpn-3D-Exp-Bedrock.mcpack...")
    write_json_nobom(PACK_DIR / "manifest.json", {
        "format_version": 2,
        "header": {
            "name": "Mifjpn 3D Experience Orbs PBR (Bedrock)",
            "description": "3D Polyhedral Emerald-Gold XP Crystals, Lissajous Orbital Sway & Emissive PBR Cores for Bedrock 26.0+",
            "uuid": str(uuid.uuid5(uuid.NAMESPACE_DNS, "mifjpn.3d.exp.bedrock.pbr.header.v1")),
            "version": [1, 0, 0],
            "min_engine_version": [1, 26, 0]
        },
        "modules": [{
            "type": "resources",
            "uuid": str(uuid.uuid5(uuid.NAMESPACE_DNS, "mifjpn.3d.exp.bedrock.pbr.module.v1")),
            "version": [1, 0, 0]
        }],
        "capabilities": ["pbr"]
    })

    package_mcpack(PACK_DIR, MCPACK_PATH)
    elapsed = time.perf_counter() - t0
    print(f"[OK] Built {PACK_DIR.name} in {elapsed:.2f}s -> {MCPACK_PATH.name} ({MCPACK_PATH.stat().st_size / 1024:.1f} KB)")

if __name__ == "__main__":
    main()
