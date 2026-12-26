"""Generate seamless PBR fields in metric cylindrical coordinates."""
from artwork import *
def finish(label,col,height,roughness,strength):
    save(raster(col),label)
    save(normal(height,strength),label+'_N')
    save(raster(roughness).convert('RGB'),label+'_R')
def thermal():
    y,x=np.indices((512,1024),dtype='f')
    a=x*2*PI/1024
    rng=np.random.default_rng(44)
    n=rng.normal(0,1,x.shape).astype('f')
    d=y+np.sin(4*a)*5+np.cos(7*a)*3+np.sin(9*a+.5*y/46)*1.6+np.sin(19*a)*1.5+n*.6
    colors=[(0,'969493'),(29,'96897b'),(43,'9b7050'),(66,'754333'),(101,'5b4258'),(111,'4a4354'),(129,'614756'),
         (150,'5b5476'),(174,'444d69'),(186,'564157'),(236,'72584b'),(251,'887257'),(297,'aa8458'),(362,'937553'),(498,'b2a992')]
    ramps=np.array([list(bytes.fromhex(c)) for _,c in colors])
    tint=np.stack([np.interp(d,[v for v,c in colors],channel) for channel in ramps.T],-1)
    turn=np.sin(y*2.3+.35*np.sin(a*6))*.63+np.cos(y*1.17)*.21
    haze=.08*np.sin(9*a+.18*np.sin(y/27))+.025*np.sin(32*a)+.05*np.sin(3*a+y/73)+.025*np.cos(68*a+y/15)
    light=1+haze+.04*turn+.046*n
    finish('Titania',tint*light[:,:,None],n*.025+turn*.05,79+9*turn+5*n-11*haze,.47)
def ceramic():
    # x follows the angle and y crosses the swept radius.
    y,x=np.indices((768,2048),dtype='f')
    a=x*2*PI/2048
    rng=np.random.default_rng(26)
    n=rng.normal(0,1,x.shape).astype('f')
    lap=np.interp(y+.32*np.sin(a*5),np.arange(768),rng.normal(0,1,768))
    burn=(np.cos(7*a+.004*y)+np.sin(11*a+.005*y))*.58
    grooves=np.sin(.84*y+burn*.21)*.4+np.cos(.38*y)*.42+np.cos(2.18*y)*.46
    dust=n*.056+lap*.08+.036*burn+.05*grooves
    pigment=np.stack([83+76*dust+burn*2.0,74+73*dust,69+75*dust-2*burn],-1)
    finish('RotorFace',pigment,lap*.075+grooves*.047+n*.033,124+lap*8+n*6+grooves*7,.56)
if __name__=='__main__':thermal();ceramic()
