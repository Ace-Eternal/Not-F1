import bpy, sys, json
from pathlib import Path

data = bpy.data
s = bpy.context.scene
linked = [i.filepath for i in data.libraries]
missing = [i.name for i in data.images if i.source == "FILE" and not i.packed_file]
warnings = bpy.ops.file.report_missing_files()
assert not linked and not missing
status = {
    "packed_images": sum(bool(i.packed_file) for i in data.images),
    "external_libraries": linked,
    "unpacked_images": missing,
    "source_records": len([o for o in data.objects if o.library_weak_reference]),
    "camera_count": len(data.cameras),
    "meters_per_blender_unit": s.unit_settings.scale_length,
    "views": [m.camera.name for m in s.timeline_markers],
}
print(status)
Path("checks/packed.json").write_text(json.dumps(status, ensure_ascii=False, indent=2))
