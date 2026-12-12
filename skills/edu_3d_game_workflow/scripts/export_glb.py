"""Blender 批次匯出 glb（用於 Blender 整理過的模型）。

用法：  "<blender.exe>" -b 檔案.blend -P export_glb.py -- <輸出資料夾> [--anim]
規則：每個「頂層物件（Empty／Mesh／Armature）」連同子物件匯出成 <物件名稱小寫>.glb。
      場景需已套用縮放旋轉、+Y 朝上、原點在腳底（見 SKILL 4.1）。
"""
import sys
from pathlib import Path
import bpy

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
out = Path(argv[0] if argv and not argv[0].startswith("--") else "models").resolve()
out.mkdir(parents=True, exist_ok=True)
anim = "--anim" in argv

tops = [o for o in bpy.context.scene.objects if o.parent is None and o.type in {"EMPTY", "MESH", "ARMATURE"}]
for o in tops:
    bpy.ops.object.select_all(action="DESELECT")
    o.select_set(True)
    for c in o.children_recursive:
        c.select_set(True)
    path = out / f"{o.name.lower().replace(' ', '_')}.glb"
    bpy.ops.export_scene.gltf(filepath=str(path), export_format="GLB", use_selection=True,
                              export_apply=True, export_yup=True, export_animations=anim,
                              export_image_format="AUTO", export_texcoords=True, export_normals=True)
    print(f"exported {path.name}: {path.stat().st_size / 1024:.0f} KB")
