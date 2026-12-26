"""Codex · 2026-12-26。让 Cycles 优先使用本机可用的计算设备。"""
import bpy,os
pref=bpy.context.preferences.addons['cycles'].preferences
for backend in os.getenv('W14_DEVICE','OPTIX CUDA METAL HIP ONEAPI').split():
    try:
        pref.compute_device_type=backend
        pref.refresh_devices()
    except (TypeError,ValueError,RuntimeError):continue
    if any(d.type==backend for d in pref.devices):
        for device in pref.devices:device.use=device.type==backend
        bpy.context.scene.cycles.device='GPU'
        print('Cycles',backend,[d.name for d in pref.devices if d.use],flush=True)
        break
else:
    bpy.context.scene.cycles.device='CPU'
    print('Cycles CPU',flush=True)
