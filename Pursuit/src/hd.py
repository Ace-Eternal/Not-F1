# The 2.39:1 camera gate is matted into the HD master during finishing.
def hd(s,name):
 s.render.resolution_x=1920;s.render.resolution_y=804;s.render.resolution_percentage=100
 if name in ['aerial','grid','pass']:
  s.render.use_simplify=True;s.cycles.texture_limit_render='2048'
 if name=='signature':
  s.cycles.use_denoising=True;s.cycles.adaptive_threshold=.035;s.cycles.adaptive_min_samples=8
