"""Shared light and capture settings for trackside cameras and reflection probes."""

from studio import math, make, plug, devices, daylight_air


def daylight(s, haze=True):
    # Keep the bearing and the elevation used by daylight.py. The HDR sun has
    # already been replaced by one sampled disc. Preserve detail on sunlit
    # clouds without letting the bright spot illuminate the road twice.
    devices()
    for n in s.world.node_tree.nodes:
        if n.type == "BACKGROUND":
            n.inputs["Strength"].default_value = 1.31
        elif n.type == "VECT_MATH" and n.operation == "MINIMUM":
            n.inputs[1].default_value = (8.4, 8.4, 8.4)
        elif n.type == "MIX_RGB":
            n.inputs[2].default_value = (0.93, 0.982, 1.054, 1)
    for ob in s.objects:
        if ob.type == "LIGHT" and ob.data.type == "SUN":
            ob.data.energy = 5.32
            ob.data.angle = math.radians(0.81)
            ob.data.color = (1.0, 0.899, 0.776)
    s.cycles.max_bounces = 8
    s.cycles.transparent_max_bounces = 24
    s.cycles.glossy_bounces = 4
    s.cycles.diffuse_bounces = 4
    s.cycles.transmission_bounces = 6
    s.cycles.sample_clamp_indirect = 6.5
    s.cycles.sample_clamp_direct = 50.0
    s.cycles.filter_width = 1.14
    s.cycles.use_denoising = True
    s.cycles.denoising_input_passes = "RGB_ALBEDO_NORMAL"
    s.cycles.denoising_prefilter = "ACCURATE"
    s.view_settings.view_transform = "AgX"
    s.view_settings.look = "AgX - Medium High Contrast"
    s.view_settings.exposure = -0.31
    s.render.image_settings.color_mode = "RGB"
    s.render.image_settings.file_format = "PNG"
    s.render.image_settings.color_depth = "16"
    s.render.image_settings.compression = 20
    if haze:
        daylight_air()
        t = s.compositing_node_group
        t.name = "Eifel   /   daylight & optical diffusion"
        # Resolve the distant haze first. Real aperture blur and panning
        # motion are integrated by Cycles in 3D, not in the compositor.
        t.nodes["Path length in air"].inputs[1].default_value = 0.237
        haze = t.nodes["Veiling light"]
        haze.inputs[7].default_value = (0.38, 0.473, 0.55, 1.0)
        out = next(n for n in t.nodes if n.type == "GROUP_OUTPUT")
        glare = make(t, "CompositorNodeGlare", 150, 130, "Coated lens • highlight diffusion")
        glare.inputs["Type"].default_value = "Fog Glow"
        glare.inputs["Strength"].default_value = 0.062
        glare.inputs["Size"].default_value = 0.26
        glare.inputs["Smoothness"].default_value = 0.25
        glare.inputs["Quality"].default_value = "High"
        glare.inputs["Threshold"].default_value = 1.4
        out.location.x = 460
        plug(t, haze.outputs[2], glare.inputs[0])
        plug(t, glare.outputs[0], out.inputs[0])
