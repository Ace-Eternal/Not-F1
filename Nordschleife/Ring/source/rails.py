"""Fit the Ring's Armco and catch fencing to the RLP point-cloud corridor.

Use the reference strip for the station frame only. Rail caps are separate
tracks of near-vertical returns over the local DGM, with an independent
orthophoto/DOM prior where laser coverage is sparse. XY, Z are in local ENU
metres. The renderer and tyre queries share the very same installation breaks.

© GeoBasis-DE / LVermGeoRP 2026, dl-de/by-2-0, www.lvermgeo.rlp.de
[Daten bearbeitet]. Alignment © OpenStreetMap contributors, ODbL 1.0.
"""
from __future__ import annotations

import argparse
import os
from pathlib import Path
import json
import numpy as np
from scipy.ndimage import gaussian_filter, gaussian_filter1d, median_filter
from scipy.spatial import cKDTree

from route import kar, ko, root, work, track_length, unit, station, raster

DATA = work / 'structures'
TOTAL = int(track_length)
# Bits apply to the interval starting at a sample, including the seam at T13.
BEAM, NET, AMBER, WHITE, CONCRETE = 1, 2, 4, 8, 32
AXIS = np.arange(TOTAL, dtype=float)
OFFSET = np.arange(3.5, 24.6, .2)
DZ = .2
HAND = (('inner', -1), ('outer', +1))


def smooth(a, radius):
    return gaussian_filter1d(a, radius, axis=0, mode='wrap')


def wrap(a):
    return (a + TOTAL/2) % TOTAL - TOTAL/2


def lerp(x, stations, points):
    if points.ndim == 1:
        return np.interp(x, stations, points)
    return np.stack([np.interp(x, stations, axis) for axis in points.T], axis=-1)


def runs(flags):
    """Inclusive start and exclusive end of each nonempty True run."""
    return np.flatnonzero(np.diff(np.r_[False, flags, False])).reshape(-1, 2)


def logger(*args):
    print('[steel]', *args, flush=True)


class Ribbon:
    def __init__(self, file):
        with np.load(file) as road:
            self.s, self.d, self.v = (road[k].astype(float, copy=False) for k in ('s','d','v'))
            self.q = road['q'] if 'q' in road else self.s
            self.left, self.right, self.joints = road['left'], road['right'], road['joints']
        self.n = unit(self.v[:, -1, :2] - self.v[:, 0, :2])
        self.xy = self.v[:, 0, :2] - self.d[:, :1] * self.n
        self.t = self.n[:, ::-1] * [-1, 1]
        self.z = np.array([np.interp(0., d, v[:,2]) for d, v in zip(self.d,self.v)])
        self.tree = cKDTree(self.xy[:-1])
        assert self.s[0] == 0 and self.s[-1] == TOTAL
        self.ground = self.crown = self.ortho = None
        # Read the same centimetre terrain cache used to seat the vegetation.
        # Support rebuilding steel directly from the raw tiles as well.
        import ring_survey as survey
        for key, stem in [('ground','ground'),('crown','crown'),('ortho','ortho')]:
            path = survey.LAND / (stem+'-v1-'+survey.stamp(root/'source/manifests/rlp.csv')[:10]+'.npy')
            if path.exists():
                setattr(self, key, np.load(path,mmap_mode='r'))
        self.sample = survey.sample
        self.axis_xy, self.axis_n = self.at(AXIS, self.xy), unit(self.at(AXIS, self.n))
        self.axis_z = self.at(AXIS, self.z)
        self.old = {k:v+ko for k,v in np.load(kar/'work/rails.npz').items()}
        self.ways = source_ways(self)
        self.extent = self.project(self.old['outer'][:, :2], refine=3)[0][[0,-1]]

    def height(self, p):
        return self.sample(self.ground,p)*.01 if self.ground is not None else raster(p,'dgm1')

    def cover(self, p):
        if self.crown is not None:
            return self.sample(self.crown,p)*.2
        return raster(p,'dom1') - self.height(p)

    def at(self, st, a):
        return lerp(np.asarray(st)%TOTAL, self.s, a)

    def project(self, xy, refine=0):
        """Solve the transverse projection, including offset/curvature effects."""
        ind = self.tree.query(xy, workers=3 if len(xy)>50000 else 1)[1]
        delta = xy - self.xy[ind]
        at = self.s[ind] + np.einsum('ij,ij->i', self.t[ind], delta)
        d = np.einsum('ij,ij->i', self.n[ind], delta)
        for _ in range(refine):
            at %= TOTAL
            j = np.searchsorted(self.s, at, 'right')-1
            step = self.s[j+1]-self.s[j]
            u = ((at-self.s[j])/step)[:,None]
            dc = self.xy[j+1]-self.xy[j]
            dn = self.n[j+1]-self.n[j]
            n = unit(self.n[j]+dn*u)
            t = n[:,::-1] * [-1,1]
            e = xy - (self.xy[j]+dc*u)
            d = np.sum(e*n, axis=1)
            deriv = np.sum((dc + dn*d[:,None])*t,axis=1)/step
            at += np.clip(np.sum(e*t,axis=1)/np.clip(deriv,.08,2.),-2.,2.)
        return at%TOTAL,d



def source_ways(road):
    from route import tr, origin
    table = json.loads((root/'source/manifests/armco.json').read_text())
    ways = []
    for row in table['ways']:
        coords = np.asarray(row['coordinates'])
        points = np.array(tr.transform(*coords.T)).T-origin[:2]
        s,d = road.project(points,refine=1)
        at = s[0]+wrap(s-s[0])
        if at[0]>at[-1]:
            points,at,d = points[::-1],at[::-1],d[::-1]
        ways.append(dict(row,xy=points,at=at,d=d))
    return ways


def reference_barriers(road,sign):
    prior = np.full(TOTAL,np.inf)
    candidates = []
    for w in road.ways:
        if w['type'] not in ('guard_rail','wall'):continue
        at,d = w['at'],w['d']*sign
        if np.median(d)<2 or at[-1]-at[0]<7:continue
        if np.min(d)>24:continue
        idx = np.arange(np.ceil(at[0]),np.floor(at[-1])+1,dtype='i')
        # Interpolate in station space. A straight chord between two widely
        # spaced OSM points cuts through the inside of a tight bend.
        order = np.argsort(at)
        off = np.interp(idx,at[order],d[order])
        sel = (off>3.2)&(off<24.)
        pos = idx[sel]%TOTAL
        prior[pos] = np.minimum(prior[pos],off[sel])
        if at[-1]-at[0]>22 and w['type']=='guard_rail':
            candidates.append((at[0]%TOTAL,at[-1]%TOTAL,d[0],d[-1],w['id']))
    openings = []
    for start,end,x,y,identifier in candidates:
        # The two Armco ends at a maintenance road are normally staggered,
        # one recessed several metres from the line of the other.
        choices = [(abs(wrap(end-a)),a,b,c,d,ident)
                   for a,b,c,d,ident in candidates
                   if ident!=identifier and c-y>=2.45 and 3.<y<19 and c<23]
        if not choices:continue
        ds,a,b,c,d,ident = min(choices)
        if ds>17 or (road.extent[0]-20<end<road.extent[1]+20):continue
        if any(abs(wrap(t-end))<28 for t,_,_,_ in openings):continue
        if min(end,TOTAL-end)<200:continue
        openings.append((end,a,y,c))
    return prior,openings


def finalise_openings(road,audit,sign,xyz,base,flags,paths):
    """Join adjacent measured runs with separate ends at OSM service ways.

    No artificial wall closes the access mouth. A recessed segment beyond a
    navigable opening represents the closed service gate in the game. Steel
    paths, including their z coordinates, also generate the physics lines.
    """
    for a,b,x,y in audit['openings']:
        first = np.searchsorted(road.s,min(a,b)-8.5)
        end = np.searchsorted(road.s,max(a,b)+11.5)
        if first<1 or end>=len(road.s)-1:continue
        if not np.all(flags[first:end]&BEAM):continue
        width = np.linalg.norm(xyz[[first,end],:2]-road.xy[[first,end]],axis=1)
        # Use the nearest actual approach line at each side to adapt dated
        # OSM endpoints to local changes in the road and verge position.
        x = np.clip(x,width[0]-2,width[0]+1.9)
        y = np.clip(y,width[1]-.25,width[1]+5.0)
        if y-x<2.45:y=x+2.65
        def section(s0,s1,d0,d1,row,reverse=False):
            st = np.linspace(s0,s1,max(2,round(abs(s0-s1)/.77)+1))
            u = (st-s0)/(s1-s0)
            d = d0+u*(d1-d0)
            # Fit local caps where the laser ridge follows this specific tip.
            rid = np.interp(st,AXIS,audit['fit'],period=TOTAL)
            d += np.clip(rid-d,-.52,.52)*np.sin(np.pi*u)*.7
            edge = sign*road.at(st,road.d[:,0 if sign<0 else -1])
            d = np.maximum(d,edge+.068)
            p = road.at(st,road.xy) + sign*road.at(st,road.n)*d[:,None]
            land = road.height(p)
            ref = road.at(st,base)
            dz = np.clip(land-ref,-.32,.4)
            h = ref+1.083+dz
            h = gaussian_filter1d(h,1.35,mode='nearest')
            k = -1 if reverse else 0
            h += (u if reverse else 1.-u)**2*(xyz[row,2]-h[k])
            out = np.column_stack((p,h))
            out[k] = xyz[row]
            return out
        A = section(road.s[first],a,width[0],x,first)
        B = section(b,road.s[end],y,width[1],end,True)
        if np.linalg.norm(B[0,:2]-A[-1,:2])<2.35:continue
        paths.extend([(A,sign,0),(B,sign,AMBER)])
        # Keep a maintenance opening in the foreground and seat a safety
        # return behind it. Its transition stays on the surveyed shoulder.
        rear = max(x,y)+1.5
        back = section(min(a,b)-3.5,max(a,b)+3.5,rear,rear,first)
        st = np.linspace(min(a,b)-3.5,max(a,b)+3.5,len(back))
        back[:,:2] = road.at(st,road.xy)+sign*road.at(st,road.n)*rear
        back[:,2] = road.at(st,base) + 1.068 + np.clip(road.height(back[:,:2])-road.at(st,base),-.4,.65)
        back[:,2] = gaussian_filter1d(back[:,2],1.25,mode='nearest')
        paths.append((back,sign,0))
        flags[first:end] &= np.uint8(255-BEAM)


def linefit(score, edge, preference, weight=.012):
    """Maximise continuous return density with a quadratic lateral step cost.

    States are 20 cm apart and evaluated every metre. Duplicating neighbouring
    stations at each end keeps the T13 seam away from the boundary conditions.
    """
    n = len(OFFSET)
    j = np.arange(n)[:,None]
    lag = np.arange(-3,4)
    idx = np.clip(j+lag,0,n-1)
    transition = np.array([.55,.205,.055,0.,.055,.205,.55],dtype='f')
    dist = np.abs(OFFSET[None,:]-np.asarray(preference)[:,None])
    loss = (-score + weight*dist + 1.5*np.maximum(0, edge[:,None]-OFFSET[None,:])**2).astype('f')
    pad = 180
    path = np.empty((len(AXIS)+2*pad,n), dtype='u1')
    cost = np.zeros(n,dtype='f')
    for k,row in enumerate(np.pad(loss,((pad,pad),(0,0)),mode='wrap')):
        c = cost[idx]+transition
        best = c.argmin(axis=1)
        cost = c[j[:,0],best]+row
        path[k] = idx[j[:,0],best]
    j = cost.argmin()
    selected = np.empty(len(path), dtype='i')
    for k in range(len(path)-1,-1,-1):
        selected[k],j = j,path[k,j]
    return selected[pad:-pad]


def mast_candidates(xyz,h):
    """Select isolated vertical groups, excluding taller trees and buildings."""
    if not len(xyz):return []
    from scipy.ndimage import maximum_filter,uniform_filter
    start=np.floor(xyz[:,:2].min(axis=0))
    key=np.floor(xyz[:,:2]-start).astype('i')
    size=tuple(key.max(axis=0)+1)
    maxz=np.zeros(size,'f')
    mask=h>3.75
    src=key[mask]
    count=np.bincount(src[:,0]*size[1]+src[:,1],minlength=int(np.prod(size))).reshape(size)
    np.maximum.at(maxz,tuple(src.T),h[mask])
    near=maximum_filter(maxz,3)
    thick=uniform_filter(count.astype('f'),3)*9
    valid=(maxz>=6.35)&(maxz<8.48)&(near<11.)&(thick<60.)&(thick>2.6)
    seeds=np.argwhere(valid)+start+.5
    sample=maximum_filter(valid,3)[tuple(key.T)]&(h>.32)
    if not sample.any():return []
    pts=xyz[sample];height=h[sample]
    tree=cKDTree(pts[:,:2])
    positions=[]
    for center in seeds:
        j=tree.query_ball_point(center,1.)
        top=pts[j,:2][height[j]>4.6]
        if len(top)<3:continue
        at=np.median(top,axis=0)
        j=tree.query_ball_point(at,.59)
        branch=tree.query_ball_point(at,1.45)
        if np.count_nonzero(height[branch]>3.98)-np.count_nonzero(height[j]>3.98)>7:continue
        v=height[j]
        if len(v)<5 or v.max()<6.45:continue
        q=pts[j,:2][v>3.8]
        if len(q)<3:continue
        span=np.linalg.norm(np.ptp(q,axis=0))
        hits=len(np.unique((v/.9).astype('i')))
        focus=np.std(q,axis=0).sum()
        if span>1.04 or hits<4 or focus>.458:continue
        ground=np.median(pts[j,2]-v)
        positions.append((at[0],at[1],ground,v.max(),span,hits,len(j),focus))
    return positions


def low_returns(road):
    """Discard canopy above the mesh and terrain below the post sockets.

    Cache each cropped tile independently. The cache only stores survey
    coordinates, so refining the centre line does not invalidate the crop.
    """
    files = sorted((work/'corridor').glob('*.npz'))
    tables = []
    fixtures = []
    for file in files:
        target = DATA / ('returns-v2-'+file.stem+'.npy')
        posts = DATA / ('mast-v1-'+file.stem+'.npy')
        if not target.exists() or not posts.exists() or file.stat().st_mtime>target.stat().st_mtime:
            with np.load(file) as f:
                p = f['xyz']
                ok = f['cls'] != 2
                intensity = f['intensity'][ok]
                p = p[ok]
            dz = p[:,2] - road.height(p[:,:2])
            keep = (dz>.25)&(dz<3.85)
            cloud = np.column_stack((p[keep],dz[keep],intensity[keep])).astype('f')
            np.save(target,cloud)
            np.save(posts,np.array(mast_candidates(p,dz),'f').reshape(-1,8))
            del p,ok,dz,keep
        fixtures.append(np.load(posts))
        cloud = np.load(target,mmap_mode='r')
        s,d = road.project(cloud[:,:2])
        mask = (np.abs(d)>2.5)&(np.abs(d)<25.)
        tables.append(np.column_stack((s[mask],d[mask],cloud[mask,2:])).astype('f'))
    road.equipment = np.vstack(fixtures) if fixtures else np.zeros((0,8),'f')
    logger(len(files),'corridor tiles,',sum(map(len,tables)),'low returns')
    return np.vstack(tables) if tables else np.zeros((0,5),'f')


def measurements(road, cloud, sign):
    sel = cloud[:,1]*sign > 0
    s,d,z,h,intensity = cloud[sel].T
    d *= sign
    rows = np.rint(s).astype('i')%TOTAL
    col = np.clip(np.rint((d-OFFSET[0])/DZ).astype('i'),0,len(OFFSET)-1)
    flat = rows*len(OFFSET)+col
    size = (TOTAL,len(OFFSET))
    def hist(value):
        counts = np.bincount(flat, weights=value, minlength=np.prod(size))
        return gaussian_filter(counts.reshape(size).astype('f'),(1.0,.92), mode=('wrap','constant'))
    # Separate sparse steel and narrow high-wire returns from vegetation,
    # which continues well above the W profile and covers a much wider band.
    reflect = .65 + .35*np.clip((intensity-350.)/800,0.,1.)
    cap = np.maximum(0,1.-np.abs(h-1.025)*2.75)
    low = hist(((h<1.32)&(h>.33)) * (.37+1.1*cap)*reflect)
    high = hist((h>1.42)&(h<3.68))
    broad = gaussian_filter(low,(0,4.4))
    points = road.axis_xy[:,None] + sign*road.axis_n[:,None]*OFFSET[None,:,None]
    rise = road.cover(points)
    bare = np.clip((3.9-rise)*.61,.0,1.)
    # DOM1 often misses the rail crest in a 1 m pixel. Use it to seed
    # continuity, never as an exact substitute for the cap returns.
    prior = np.clip(1.-np.abs(rise-.945)/.805,0.,1.)
    if road.ortho is not None:
        rgb = road.sample(road.ortho,points)
        gray = np.clip((rgb.min(axis=-1)-53)/97,0,1) * np.clip(1.-np.ptp(rgb,axis=-1)/51,0,1)
        prior = prior*.78 + .27*gray
    steer = np.clip(low-.4*broad,0.,4.)
    score = (steer/(steer+.54+high*.41))*(.84+.16*bare)+prior*.125
    rail_min = sign * road.at(AXIS,road.d[:,0 if sign<0 else -1])
    nominal = sign * road.at(AXIS,road.left if sign<0 else road.right)
    # A panel normally sits beyond the pavement apron. At bridges the
    # transverse projection is constrained to the actual deck edge.
    guess = np.maximum(nominal+2.5,rail_min+.18)
    mapped, openings = reference_barriers(road,sign)
    valid = np.isfinite(mapped)
    distance = np.abs(OFFSET[None,:]-mapped[:,None])
    score += .166*np.maximum(0,1.-distance/2.85)
    guess[valid] = np.maximum(nominal[valid]+.52,mapped[valid])
    idx = linefit(score,nominal+.43,guess)
    rough = OFFSET[idx]
    # Estimate the centroid of cap returns normal to the ridge in two passes.
    # Shift each observation along the local rail slope before aggregating.
    weight = ((h<1.32)&(h>.35))*(.7+.56*cap)*reflect
    def accum(values, radius):
        return smooth(np.bincount(rows, weights=values, minlength=TOTAL), radius)
    def at_points(offset):
        adjacent = np.roll(offset,-1)-np.roll(offset,1)
        return offset[rows]+.5*adjacent[rows]*wrap(s-rows)
    offset = rough
    for radius,sigma in [(.53,1.04),(.29,1.38)]:
        delta = d-at_points(offset)
        w = weight*np.maximum(0.,1.-(delta/radius)**2)
        cover = accum(w, sigma)
        offset = offset + accum(w*delta,sigma)/np.maximum(cover,.25)
    offset = smooth(offset,1.62)
    measured = np.abs(d-at_points(offset))<.29
    rail = measured & (h<1.32)&(h>.38)
    cnt = accum(rail,2.45)
    # Enforce a smooth lower bound if the shoulder surface is wider than
    # the returns. The Karussell installation is spliced in separately.
    offset = np.maximum(offset,rail_min+.07)
    xy = road.axis_xy+road.axis_n*(offset*sign)[:,None]
    land = road.height(xy)
    zedge = road.at(AXIS,road.v[:,0 if sign<0 else -1,2])
    room = np.maximum(offset-rail_min,.0)
    lower,upper = -.135-.24*room,.155+.32*room
    foot = smooth(zedge+np.clip(land-zedge,lower,upper),1.55)
    # Per-metre crest, slope compensated against the fitted road profile.
    # A neighbourhood median rejects individual branches above the beam.
    crest = np.zeros(TOTAL)
    relative = z-at_points(foot)
    np.maximum.at(crest,rows[rail],relative[rail])
    top = np.where((crest>.81)&(crest<1.34), crest, 1.095)
    top = smooth(median_filter(top, size=5, mode='wrap'),2.3)
    top = smooth(foot + np.clip(top,.995,1.205),1.05)
    # Fit fence independently of the steel. A partial wire return can be
    # much further back on the embankment than the barrier itself.
    fence_prior = np.clip(1.-np.abs(rise-2.78)/1.75,0.,1.)
    fine = np.maximum(0.,high-.74*gaussian_filter(high,(0,5.)))
    wire_score = fine/(fine+.55+low*.30) * np.clip((6.7-rise)*.36,.12,1.) + .12*fence_prior
    fi = linefit(wire_score,offset+.52,offset+2.7,.009)
    fence = smooth(np.maximum(OFFSET[fi], offset+.7),1.8)
    density = wire_score[np.arange(TOTAL),fi]
    # Defined fence where a track of returns is sustained. Short portal
    # interruptions are restored, individual bushes are not treated as mesh.
    present = (smooth((density>.18).astype(float), 7.)>.46)
    for a,b in runs(present):
        if b-a < 26:
            present[a:b] = False
    for a,b in runs(~present):
        if b-a < 13:
            present[a:b] = True
    audit = dict(openings=np.array(openings),mapped=mapped,rough=rough,fit=offset,foot=foot,top=top,density=cnt,
                 fence=fence,fence_score=density,fenced=present,nominal=nominal,
                 guard_min=rail_min,signal=score,wire_signal=wire_score)
    return audit


def reference_q(road, target):
    """q is tied to the provisional OSM trace, s starts at surveyed T13."""
    relative = (road.q-road.q[0]) % TOTAL
    relative[-1] = TOTAL
    return np.interp((np.asarray(target)-road.q[0]) % TOTAL,relative,road.s)


def interval(road, begin, end):
    width = (end-begin)%TOTAL
    return (road.q-begin)%TOTAL < width


def old_ground(road, pts):
    from scipy.ndimage import map_coordinates
    source = kar/'work/ground.npz'
    if not source.is_file():
        return np.clip(road.height(pts[:,:2]),pts[:,2]-1.22,pts[:,2]-.96)
    height = np.load(source)['H']
    uv = (pts[:,:2]-ko[:2]+140.) * (len(height)/320.) - .5
    return map_coordinates(height,uv.T[::-1],order=1,mode='nearest')+ko[2]


def splice(road, rail, flags, key, sign, paths):
    """Join the preserved 506 m installation at its survey limits.

    The two tips on the inside of the carousel overlap in road station by
    nearly 2 m. A single offset function cannot represent that opening. The
    flagged gap instead uses both original tips as explicit return segments
    (in the same table as the renderable paths and physics capsules).
    """
    s = road.s
    src = road.old[key]
    st,off = road.project(src[:,:2],refine=4)
    assert np.all(np.diff(st)>0),key
    # Keep the central infield contour regular for transverse terrain.
    # The separate rendered tips remain at their exact measured coordinates.
    cap = np.column_stack((off*sign,src[:,2],old_ground(road,src)))
    a,b = np.searchsorted(s,[st[0],st[-1]],'left')
    if key == 'entry':
        b = np.searchsorted(s,st[-1]-6.)
    if key == 'exit':
        a = np.searchsorted(s,st[0]+19.)
    close = lerp(s[a:b],st,cap)
    if key != 'exit':
        diff = close[0]-rail[a]
        w = np.clip((s[:a]-s[a]+23.)/23.,0.,1.)
        rail[:a] += (w*w*(3-2*w))[:,None]*diff
    if key != 'entry':
        diff = close[-1]-rail[b-1]
        w = np.clip((s[b-1]+23.-s[b:])/23.,0.,1.)
        rail[b:] += (w*w*(3-2*w))[:,None]*diff
    rail[a:b] = close
    flags[a:b] = BEAM
    arc = station(src[:,:2])
    if key == 'outer':
        offset = np.interp(s[a:b],st,arc)
        for x,y in [(196,204),(232,236),(260,264),(292,300),(324,328),(368,384)]:
            flags[a:b][(offset>=x)&(offset<y)] |= WHITE
    else:
        cut = b-1 if key=='entry' else a
        p = np.r_[road.xy[cut]+sign*road.n[cut]*rail[cut,0],rail[cut,1]]
        if key=='entry':
            first = np.searchsorted(st,s[cut]+.075)
            path = np.vstack((p,src[first:]))
            offset = np.interp(s[a:b],st,arc)
            flags[a:b][offset>=arc[-1]-4.] |= AMBER
        else:
            last = np.searchsorted(st,s[cut]-.075)
            path = np.vstack((src[:last],p))
        paths.append((path,-1,AMBER if key=='entry' else 0))
        return cut



def fixed_areas(road,rail,flags,sign,edge,audit):
    """Independent timing site, visitor-lane and bridge deck constraints."""
    from route import stories,to_q
    q=wrap(road.q)
    measured=rail[:,0].copy()
    def side_at(profile,fade):
        stations,d=np.asarray(profile,float).T
        enter=np.minimum(wrap(road.q-stations[0]),wrap(stations[-1]-road.q))
        u=np.clip(enter/fade,0.,1.)
        w=u*u*(3.-2.*u)
        aim=np.interp(wrap(road.q-stations[0])+stations[0],stations,d)
        desired=np.maximum(edge+.085,aim)
        changed=road.xy+road.n*sign*desired[:,None]
        bed=road.height(changed)
        rim=road.v[:,0 if sign<0 else -1,2]
        tolerance=np.maximum(.14,(desired-edge)*.24)
        foot=np.clip(bed,rim-tolerance,rim+tolerance)
        for j,column in enumerate([desired,foot+1.097,foot]):
            rail[:,j]+=w*(column-rail[:,j])
    if sign<0:
        # Behind the two GP links lies a narrow green triangle edged by
        # a long, straight guard. Its ends sweep back to the main loop.
        side_at([(-135,8.4),(-110,8.2),(-95,8.6),(-89,11.4),(-83,17.2),
                 (-78,22.4),(-69,24.6),(-35,23.9),(-5,23.5),(11,23.4),
                 (20,22.1),(28,18.6),(40,12.3),(51,10.7),(72,9.9),(94,9.)],14.)
    else:
        # T13 pit wall follows the 2023 image. The longer guard beyond its
        # far end is on the OUTSIDE of the pit exit lane.
        side_at([(-211,10.),(-195,9.4),(-181,4.98),(-170,4.72),(-130,4.47),
                 (-109,4.3),(-93,4.1),(-84,4.42),(-68,4.66),(-26,4.85),
                 (20,4.95),(62,4.67),(82,4.52),(88,5.4),(100,8.58),(129,8.25),
                 (149,8.23),(171,9.49),(197,12.48)],12.)
        # The new fly-over contains both sides of the pit separator; select
        # only the front crest at this stage. Interpolate the short portion
        # above the underpass where the lower roadway supplies the DGM.
        confidence=np.interp(road.s,AXIS,audit['density'],period=TOTAL)
        amplitude=np.clip(np.minimum(q+181.,84.-q)/4.,0.,1.)
        match=np.clip((confidence-.4)/1.45,0.,1.)*np.clip((1.62-np.abs(measured-rail[:,0]))/.55,0.,1.)
        rail[:,0]+=amplitude*match*(measured-rail[:,0])
        flags[interval(road,-93.,84.)]|=CONCRETE
        # A low concrete wall biases the 1 m elevation raster upward.
        # Match the paved same-level pit separator to the measured edge.
        blend=np.clip(np.minimum(q+194.,95.-q)/12.,0.,1.)
        blend=blend*blend*(3.-2.*blend)
        foot=road.v[:,-1,2]+np.clip((rail[:,0]-edge)*.012,-.024,.035)
        rail[:,2]+=blend*(foot-rail[:,2])
        rail[:,1]+=blend*(foot+1.079-rail[:,1])
        # A divider leaves a dedicated lane for arrivals and departures.
        side_at([(19108,9.28),(19148.5,6.87),(19168,8.9),(19251,9.11),
                 (19290,9.12),(19333,9.22),(19357,10.74),(19399,10.53)],17.)
    for way in stories:
        if not way['bridge']:continue
        a,b=to_q([way['begin'],way['end']])
        delta=np.maximum(0,np.maximum(wrap(a-road.q),wrap(road.q-b)))
        # A road bridge projects onto the lower road in DGM1. Anchor each
        # parapet to the corresponding deck edge and ease at both abutments.
        fade=np.clip((10.-delta)/8.,0.,1.)
        fade*=fade*(3.-2.*fade)
        deck=road.v[:,0 if sign<0 else -1,2]-.026
        rail[:,2]+=fade*(deck-rail[:,2])
        rail[:,1]+=fade*(deck+1.097-rail[:,1])


def visitor_openings(road,cap,base,flags,paths):
    for start,end in [(19148.5,19172.5),(19337.,19357.)]:
        a,b=np.searchsorted(road.s,reference_q(road,[start,end]))
        if b<=a:continue
        flags[a:b] &= np.uint8(255-BEAM)
        # The run behind each lane leaves the front opening clear. Place
        # these at the outside of the local paved apron.
        st=reference_q(road,np.arange(start-3.,end+3.01,1.))
        p=road.at(st,road.xy)+14.15*road.at(st,road.n)
        h=road.at(st,base)
        z=h+np.clip(road.height(p)-h,-.41,.48)+1.08
        path=np.column_stack((p,gaussian_filter1d(z,1.44)))
        paths.append((path,1,0))
        flags[max(0,a-3):a] |= AMBER



def wide_verges(road,rail,flags,sign,audit,paths):
    """Recover lines beyond the 25 m corridor at two wide hairpins.

    At a small radius several track normals hit the *same* point on a
    barrier. Cutting that short fold out of the ribbon topology and carrying
    a separate rail here avoids creating duplicate panels or false contacts.
    The service array remains one strictly transverse sample per road row.
    """
    from scipy.interpolate import CubicSpline
    zones=([(371652188,143.,271.), (682477843,5130.,5355.)] if sign<0
           else [(472070092,5160.,5425.)])
    for source,begin,end in zones:
        way=next(w for w in road.ways if w['id']==source)
        src=way['xy']
        arc=station(src)
        u=np.arange(0.,arc[-1],.22)
        ref=CubicSpline(arc,src)(u)
        idx=np.flatnonzero(interval(road,begin,end))
        if not len(idx):continue
        width=np.full(len(idx),np.nan)
        address=width.copy()
        for k,i in enumerate(idx):
            delta=ref-road.xy[i]
            x,y=delta@road.t[i],(delta@road.n[i])*sign
            crossing=np.flatnonzero((x[1:]*x[:-1]<=0)&(y[:-1]>3.)&(y[:-1]<48.))
            if not len(crossing):continue
            j=crossing[np.argmin(y[crossing])]
            f=x[j]/(x[j]-x[j+1])
            width[k]=y[j]+(y[j+1]-y[j])*f
            address[k]=u[j]+f*.22
        if not np.isfinite(width).all():continue
        reliable=np.interp(road.s[idx],AXIS,audit['density'],period=TOTAL)
        w=np.clip(np.minimum(road.q[idx]-begin,end-road.q[idx])/18.,0,1)
        # Retain clear laser seams within the corridor. The broad grass
        # run-off beyond it is independently visible on the orthophoto.
        weight=np.clip(1.-reliable*.53,.0,1.)
        weight=np.where((width>23.5)|(width-rail[idx,0]>5.5),1.,weight)
        w=w*w*(3.-2.*w)*gaussian_filter1d(weight,2.3)
        width=np.maximum(width,sign*road.d[idx,0 if sign<0 else -1]+.085)
        rail[idx,0]+=(width-rail[idx,0])*w
        xy=road.xy[idx]+(sign*rail[idx,:1])*road.n[idx]
        foot=gaussian_filter1d(road.height(xy),1.65)
        rail[idx,2]+=w*(foot-rail[idx,2])
        rail[idx,1]+=w*(foot+1.095-rail[idx,1])
        rev=np.flatnonzero(np.diff(address)<0.)
        if not len(rev):continue
        a,b=max(0,int(rev.min())-18),min(len(idx)-1,int(rev.max())+19)
        start,end=idx[a],idx[b]
        d0,d1=address[a],address[b]
        if d1-d0<1.0:continue
        arc=np.linspace(d0,d1,max(3,round((d1-d0)/.86)+1))
        pts=lerp(arc,u,ref)
        fraction=((arc-d0)/(d1-d0))[:,None]
        pts+=(1.-fraction)**3*(xy[a]-pts[0])+fraction**3*(xy[b]-pts[-1])
        z=gaussian_filter1d(road.height(pts),1.4)+1.095
        z+=(1.-fraction[:,0])**2*(rail[start,1]-z[0])+fraction[:,0]**2*(rail[end,1]-z[-1])
        flags[start:end]&=np.uint8(255-BEAM)
        paths.append((np.column_stack((pts,z)),sign,0))


def make_side(road, audit, name, sign, paths):
    def from_axis(value):
        return np.interp(road.s,AXIS,value,period=TOTAL)
    rail = np.column_stack(tuple(from_axis(audit[k]) for k in ('fit','top','foot')))
    edge = sign * road.d[:,0 if sign<0 else -1]
    rail[:,0] = np.maximum(rail[:,0],edge+.054)
    flags = np.full(len(road.s),BEAM,'u1')
    fixed_areas(road,rail,flags,sign,edge,audit)
    wide_verges(road,rail,flags,sign,audit,paths)
    if name=='outer':
        splice(road, rail, flags, 'outer',sign,paths)
    else:
        a = splice(road, rail, flags, 'entry',sign,paths)
        b = splice(road, rail, flags, 'exit',sign,paths)
        rail[a:b+1] = lerp(road.s[a:b+1],road.s[[a,b]],rail[[a,b]])
        flags[a:b] = 0
    # The ordinary steel must stay clear of the reconstructed verge apron.
    outside = (road.s<road.extent[0]) | (road.s>road.extent[1])
    rail[outside,0] = np.maximum(rail[outside,0],edge[outside]+.054)
    cap_xy = road.xy+sign*road.n*rail[:,:1]
    xyz = np.column_stack((cap_xy,rail[:,1]))
    base = rail[:,2]
    finalise_openings(road,audit,sign,xyz,base,flags,paths)
    if sign>0:
        visitor_openings(road,xyz,base,flags,paths)
        # 2025 secondary line, 1.37 m behind the first cap. The rear face
        # points towards the pit apron. Do not bridge the two pit entries.
        q=np.arange(-87.,84.1,.95)
        st=reference_q(road,q)
        extra=road.at(st,xyz)
        setback=np.interp(q,[-87.,-79.,-60.,-15.,30.,79.,84.],[.36,1.43,1.42,1.39,1.37,1.35,.87])
        extra[:,:2]+=road.at(st,road.n)*setback[:,None]
        extra[:,2]=road.at(st,base)+1.048
        paths.append((extra,-1,0))
    for item in (xyz,base,flags):
        item[-1] = item[0]
    return xyz,base,flags


def path_samples(p, spacing):
    arc = station(p[:,:2])
    return lerp(np.linspace(0.,arc[-1],max(1,round(arc[-1]/spacing))+1),arc,p)


def fences(road, audit, rail, sign, flags):
    # Fit an independent post line and sample its own foundation height.
    # Cover public areas where the mesh is faint in the oblique laser swath.
    present = audit['fenced'].copy()
    radius = audit['fence'].copy()
    crowded = [(-170.,87.),(438.,848.),(911.,1230.),(1768.,2280.),
               (3750.,4040.),(5105.,5440.),(7140.,7500.),(7780.,8280.),
               (8850.,9190.),(11540.,11850.),(13245.,13460.),(13780.,14670.),
               (14970.,15770.),(16320.,16900.),(18490.,19250.)]
    cover = smooth(audit['density'],12.)
    for x,y in crowded:
        a,b = reference_q(road,[x,y])
        zone = ((AXIS-a)%TOTAL)<((b-a)%TOTAL)
        present |= zone & (cover<.2)
    if sign<0:
        present[(AXIS>road.extent[0]-4)&(AXIS<road.extent[1]+4)] = False
    # Stay clear of the pit building and the two traffic gates.
    for x,y in ([(-215.,173.),(18739.,18830.),(19100.,19215.)] if sign>0
                else [(-105.,56.)]):
        a,b = reference_q(road,[x,y])
        present[((AXIS-a)%TOTAL)<((b-a)%TOTAL)] = False
    # Bridge headwalls occupy these lanes; end the net at the abutment.
    for q in (4004.,19794.):
        present[np.abs(wrap(AXIS-reference_q(road,q)))<5.2]=False
    rail_points = road.at(AXIS,rail)
    min_width = np.linalg.norm(rail_points[:,:2]-road.axis_xy,axis=1)
    radius = np.maximum(radius,min_width+.84)
    p = road.axis_xy + sign*road.axis_n*radius[:,None]
    base = road.height(p)
    envelope = np.maximum(0.,radius-min_width)*.56
    expected = rail_points[:,2]-1.105
    base = smooth(np.clip(base,expected-envelope,expected+envelope),1.35)
    paths = []
    for a,b in runs(present):
        if b-a<15:continue
        hi = min(TOTAL,b+1)
        sub = np.column_stack((p[a:hi],base[a:hi]))
        paths.append((path_samples(sub,2.5),sign,False))
        flags[(road.s>=a)&(road.s<b)] |= NET
    flags[-1]=flags[0]
    if sign<0:
        paths.append((path_samples(road.old['wire'],2.45),sign,True))
    return paths


def collision_returns(road,paths):
    result = []
    for p,_,_ in paths:
        q = p[:,[0,2,1]]*[1,1,-1]
        s = road.project(p[:-1,:2],refine=3)[0]
        result.append(np.column_stack((s,q[:-1],q[1:])))
    return np.vstack(result).astype('f').ravel() if result else np.empty(0,'f')


def build(file,output):
    from landmarks import structures
    DATA.mkdir(exist_ok=True)
    road = Ribbon(file)
    points = low_returns(road)
    steel, mesh, fields, reports = [], [], {}, {}
    for name,sign in HAND:
        audit = measurements(road,points,sign)
        xyz,base,flags = make_side(road,audit,name,sign,steel)
        mesh += fences(road,audit,xyz,sign,flags)
        fields[name] = xyz.astype('f')
        fields[name+'Base'] = base.astype('f')
        fields[name+'Flags'] = flags
        np.savez(DATA/(name+'-fit.npz'),**audit)
        reports[name] = dict(observed_m=int(np.sum(audit['density']>.35)),
                             total_m=TOTAL,
                             fence_m=round(sum(station(p[:,:2])[-1] for p,s,_ in mesh if s==sign),1),
                             off_m=np.round(np.percentile(audit['fit'],[5,50,95]),2).tolist(),
                             retained_tips=sum(s==sign for p,s,t in steel))
        logger(name,reports[name])
    data,table = structures(road,fields,steel,mesh)
    fields.update(structFloat=data,structIndex=table,railReturns=collision_returns(road,steel))
    for key,a in fields.items():
        assert np.isfinite(a).all(),key
        if key.startswith(('inner','outer')):
            assert np.array_equal(a[0],a[-1]),key
    (DATA/'coverage.json').write_text(json.dumps(reports,indent=2)+'\n')
    tmp = output.with_name(f'.{output.stem}.{os.getpid()}.npz')
    np.savez(tmp,**fields)
    tmp.replace(output)
    logger('Saved',output.name,round(output.stat().st_size/1e6,2),'MB')
    return fields


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--road',type=Path,default=Path(os.environ.get('RING_ROAD',work/'ribbon.npz')))
    parser.add_argument('--out',type=Path,default=work/'rails.npz')
    args=parser.parse_args()
    build(args.road,args.out)
