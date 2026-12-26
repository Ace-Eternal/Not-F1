# Editing decisions use inclusive one-based frames at 24 fps.
edits=[
 ('weave','X01',24),('lock','W11',44),('ignition','W11',72),
 ('shutter','serra',110),('escape','serra',144),
 ('hub','veloce',160),('rosso','veloce',181),('forest','veloce',216),
 ('shoulder','f97',236),('kerb','f97',255),('pursuit','f97',288),
 ('vanes','MP421',310),('mercury','MP421',336),('pan','MP421',360),
 ('silver','W11',391),('das','W11',409),('drs','W11',432),
 ('bull','RB20',449),('tunnel','RB20',466),('apex','RB20',488),('titanium','RB20',504),
 ('gold','X01',524),('unlimited','X01',560),('velocity','X01',600),
 ('aerial','X01',632),('grid','X01',662),('pass','X01',684),('signature','title',720)]
cuts={name:(car,edits[i-1][2]+1 if i else 1,end) for i,(name,car,end) in enumerate(edits)}
track='forest shoulder kerb pursuit pan das drs apex titanium velocity aerial grid pass'.split()
group=['aerial','grid','pass']
