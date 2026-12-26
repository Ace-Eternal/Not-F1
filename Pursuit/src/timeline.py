# Editing decisions use inclusive one-based frames at 24 fps.
edits=[
 ('weave','X01',24),('lock','W11',44),('ignition','W11',72),
 ('shutter','W11',110),('escape','W11',144),
 ('hub','MP421',160),('visor','MP421',181),('forest','RB20',216),
 ('shoulder','RB20',236),('kerb','RB20',255),('pursuit','MP421',288),
 ('vanes','MP421',310),('mercury','MP421',336),('pan','MP421',360),
 ('silver','W11',391),('das','W11',409),('drs','W11',432),
 ('bull','RB20',449),('tunnel','RB20',466),('apex','RB20',488),('titanium','RB20',504),
 ('gold','X01',524),('unlimited','X01',560),('velocity','X01',600),
 ('aerial','X01',632),('grid','X01',662),('pass','X01',684),('signature','title',720)]
cuts={name:(car,edits[i-1][2]+1 if i else 1,end) for i,(name,car,end) in enumerate(edits)}
track='forest shoulder kerb pursuit pan das drs apex titanium velocity aerial grid pass'.split()
group=['aerial','grid','pass']
