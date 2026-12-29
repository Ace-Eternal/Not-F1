"""2018 cockpit materials independent of the other car's sponsor artwork."""
material("RB14 ice","91ddf5",.08,.34)
material("RB14 green","00b968",.07,.34)
material("RB14 controls","ffffff",.048,.375,coat=.145)
texture("RB14 controls",art/"RB14-controls.png")
material("Telemetry","ffffff",.025,.271,coat=.083)
texture("Telemetry",art/f"lcd-{number}.png")
bs=shader("Telemetry")
bs.id_data.links.new(bs.inputs["Base Color"].links[0].from_socket,bs.inputs["Emission Color"])
bs.inputs["Emission Strength"].default_value=.81
bs.inputs["Specular IOR Level"].default_value=.185
root["RPM"]=3800.
root.id_properties_ui("RPM").update(min=0.,max=15000.,description="Shift-light test, revolutions per minute")
root["Clutch"]=0.
root.id_properties_ui("Clutch").update(min=0.,max=1.,description="Pull clutch paddles")

