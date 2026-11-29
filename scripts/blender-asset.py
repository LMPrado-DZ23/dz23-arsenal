"""blender-asset.py -- gera e valida um asset 3D no Blender headless (T6.2).

Roda **dentro** do Blender: `blender.exe --background --factory-startup --python <este arquivo> -- <dir>`

O que faz, e por que assim:
- cria um asset simples e determinístico (bloco chanfrado) — sem depender de asset de terceiro;
- aplica material com cor dos tokens de design (design/tokens.json), ligando 3D ao design system;
- exporta GLB (formato de troca) e renderiza um preview PNG em WORKBENCH, que usa pouca VRAM —
  o §28 fixa teto de 3,5 GiB na T600 e um render pesado não provaria nada além de estouro;
- imprime um JSON com vértices, faces, bbox, tempo e engine, para validação fora do Blender.

Nada aqui baixa, instala ou executa código de terceiro.
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import bpy


def main() -> int:
    argv = sys.argv
    destino = Path(argv[argv.index("--") + 1]) if "--" in argv else Path.cwd()
    destino.mkdir(parents=True, exist_ok=True)
    inicio = time.time()

    # cena limpa
    bpy.ops.wm.read_factory_settings(use_empty=True)

    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0, 0, 0.5))
    bloco = bpy.context.active_object
    bloco.name = "dz23-bloco"

    chanfro = bloco.modifiers.new(name="chanfro", type="BEVEL")
    chanfro.width = 0.06
    chanfro.segments = 2
    bpy.ops.object.modifier_apply(modifier=chanfro.name)

    malha = bloco.data
    xs = [v.co.x for v in malha.vertices]
    ys = [v.co.y for v in malha.vertices]
    zs = [v.co.z for v in malha.vertices]

    # material com a cor primária dos tokens
    cor = (0.184, 0.506, 0.969, 1.0)  # #2F81F7 em linear aproximado
    tokens = Path("design/tokens.json")
    if tokens.is_file():
        try:
            hexa = json.loads(tokens.read_text(encoding="utf-8"))["paleta"]["cor-primaria"].lstrip("#")
            srgb = [int(hexa[i:i + 2], 16) / 255 for i in (0, 2, 4)]
            cor = tuple((c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4) for c in srgb) + (1.0,)
        except (KeyError, ValueError, json.JSONDecodeError):
            pass
    material = bpy.data.materials.new("dz23-material")
    material.use_nodes = True
    bsdf = next(n for n in material.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Base Color"].default_value = cor
    bsdf.inputs["Roughness"].default_value = 0.4
    bloco.data.materials.append(material)

    glb = destino / "dz23-bloco.glb"
    bpy.ops.export_scene.gltf(filepath=str(glb), export_format="GLB", use_selection=True)

    # luz e câmera mínimas para o preview
    bpy.ops.object.light_add(type="SUN", location=(2, -3, 4))
    bpy.context.active_object.data.energy = 4.0
    bpy.ops.object.camera_add(location=(2.4, -2.4, 1.9), rotation=(1.15, 0.0, 0.78))
    bpy.context.scene.camera = bpy.context.active_object

    cena = bpy.context.scene
    # G3: preferência por engine de GPU e degradação explícita para CPU, com o motivo registrado.
    # --forcar-cpu simula ambiente sem GPU (o host tem T600, então a ausência precisa ser simulada).
    forcar_cpu = "--forcar-cpu" in argv
    escolhido, motivo = "BLENDER_WORKBENCH", "cpu_por_escolha"
    if not forcar_cpu:
        try:
            cena.render.engine = "BLENDER_EEVEE_NEXT"
            escolhido, motivo = "BLENDER_EEVEE_NEXT", "gpu_preferida"
        except TypeError:
            escolhido, motivo = "BLENDER_WORKBENCH", "engine de GPU indisponível nesta build"
    else:
        motivo = "gpu_ausente_simulada_por_flag"
    cena.render.engine = escolhido
    cena.render.resolution_x = 320
    cena.render.resolution_y = 240
    cena.render.filepath = str(destino / "preview.png")
    bpy.ops.render.render(write_still=True)

    saida = {
        "asset": bloco.name,
        "vertices": len(malha.vertices),
        "faces": len(malha.polygons),
        "triangulos_estimados": sum(len(p.vertices) - 2 for p in malha.polygons),
        "bbox": {"x": round(max(xs) - min(xs), 3), "y": round(max(ys) - min(ys), 3), "z": round(max(zs) - min(zs), 3)},
        "materiais": len(bloco.data.materials),
        "engine_render": cena.render.engine,
        "degradacao": {"engine_escolhido": escolhido, "motivo": motivo, "forcar_cpu": forcar_cpu},
        "resolucao": f"{cena.render.resolution_x}x{cena.render.resolution_y}",
        "glb_bytes": glb.stat().st_size if glb.is_file() else None,
        "preview_bytes": (destino / "preview.png").stat().st_size if (destino / "preview.png").is_file() else None,
        "duracao_s": round(time.time() - inicio, 2),
        "blender": bpy.app.version_string,
    }
    print("DZ23_3D=" + json.dumps(saida, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
