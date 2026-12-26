# 在后台渲染进程中选择可用设备，工程不依赖本机显卡。
p=b.context.preferences.addons['cycles'].preferences
for device in ('OPTIX','CUDA','METAL','HIP','ONEAPI'):
    try:
        p.compute_device_type=device
        p.refresh_devices()
        found=[d for d in p.devices if d.type==device]
        if found:
            for d in p.devices:d.use=d.type==device
            s.cycles.device='GPU'
            print('Cycles',device,found[0].name,flush=True)
            break
    except (TypeError,RuntimeError):
        continue
else:
    s.cycles.device='CPU'
    print('Cycles CPU',flush=True)
