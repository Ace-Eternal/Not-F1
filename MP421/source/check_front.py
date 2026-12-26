"""Check visible landmarks in the public studio view against the supplied photo.

All measurements are in the original 900 x 600 frame. No registration, fitting
or scaling of the car is performed here. These checks constrain the framing and
outline, not the physical dimensions of hidden components.
"""
from pathlib import Path
import numpy as np
from PIL import Image

images = Path(__file__).resolve().parents[1] / 'previews'


def landmarks(filename):
    with Image.open(images / filename) as image:
        scale = image.width / 900
        assert image.height == 600 * scale and scale.is_integer()
        pixels = np.asarray(image.convert('RGB'), dtype=np.float32)
    r, g, b = pixels.transpose(2, 0, 1)
    light = (r + g + b) / 3

    def extent(mask, x1, y1, x2, y2):
        x1, y1, x2, y2 = (int(n * scale) for n in (x1, y1, x2, y2))
        ys, xs = np.nonzero(mask[y1:y2, x1:x2])
        assert len(ys) > 12 * scale ** 2, (filename, x1, y1)
        return np.array([xs.min() + x1, xs.max() + x1 + 1,
                         ys.min() + y1, ys.max() + y1 + 1]) / scale

    red = r - g > 82
    return {
        'Rear wing, outer red edges': extent(red, 310, 60, 590, 136)[:2],
        'Front wing, outer red edges': extent(red, 207, 352, 690, 456)[:2],
        'Front tyre, left silhouette': extent(light < 66, 115, 320, 215, 392)[:1],
        'Front tyre, right silhouette': extent(light < 66, 681, 320, 780, 392)[1:2],
        'Pitot cap, vertical limits': extent(g - r > 47, 419, 200, 480, 261)[2:],
        'SAP, vertical limits': extent(light < 93, 427, 276, 470, 297)[2:],
        'Nose port, vertical limits': extent(light < 29, 438, 444, 462, 461)[2:],
    }


def red_profiles(filename):
    """Vertical stations across both printed flaps in reference-pixel units."""
    with Image.open(filename) as image:
        factor=image.height / 600
        a=np.asarray(image.convert('RGB'),dtype=np.float32)
    out=[]
    for side in (-1,1):
        candidates = []
        for column in range(64,169,4):
            x=int((450+side*column)*factor)
            radius=round(1.4*factor)
            r,g,b=np.median(a[:,x-radius:x+radius+1],axis=1).T
            y=(np.arange(len(r))+.5)/factor
            red=(r-g>43)&(r-b>36)&(y>350)&(y<459)
            idx=np.flatnonzero(red)
            assert len(idx)>12*factor
            edge,base=y[idx[0]],y[idx[-1]]
            # Search between the drop shadow of the letterforms and the
            # highlight on the next element, using the same rule per image.
            zone=(y>edge+.375*(base-edge))&(y<edge+.730*(base-edge))
            signal=r+.19*g
            candidates.append((edge,y[zone],base,signal[zone]))
        # The lettering casts its own short dark strokes. Track a continuous
        # seam across the flap, not isolated minima from those strokes.
        choices = []
        cost = candidates[0][3]
        for i in range(1, len(candidates)):
            delta = np.abs(candidates[i-1][1][:, None]-candidates[i][1][None, :])
            # Stations are 4 px apart. Allow a 3 px change for the broad
            # central slope before charging a cost for discontinuities.
            step = cost[:, None] + 24*np.maximum(0., delta-3.)**2
            choices.append(step.argmin(axis=0))
            cost = candidates[i][3] + step.min(axis=0)
        route = [cost.argmin()]
        for links in reversed(choices):
            route.append(links[route[-1]])
        for (edge, pos, base, _), k in zip(candidates, reversed(route)):
            out.append((edge, pos[k], base))
    return np.asarray(out)


def shoulder_edges(filename):
    """Outer highlight against the dark tyre, in the original photo frame.

    Use the same fixed windows on the two untouched images. The right
    shoulder sits four rows lower because of the camera roll. This tests
    the projected outline of the step only, not its 3D wall thickness.
    """
    with Image.open(filename) as image:
        factor=image.width//900
        assert image.size==(900*factor,600*factor) and factor>=1
        pixels=np.asarray(image.convert('RGB'),dtype=np.float32)
    offset=(np.arange(pixels.shape[1])+.5)/factor-450.
    data=[]
    for sign,first in ((-1,366),(1,370)):
        x=offset*sign
        rows=[]
        for y in range(first,first+17):
            r,g,b=pixels[y*factor:(y+1)*factor].mean(0).T
            light=.25*r+.55*g+.20*b
            silver=(light>99.)&(r-g<77.)&(x>158.)&(x<218.)
            assert np.any(silver),(filename,sign,y)
            rows.append(x[silver].max())
        data.append(rows)
    return np.asarray(data)


def middle_seams(filename):
    """Follow the narrow crease between direct paint and its reflection.

    The input crops share the original 1156 × 344 grid. Compare contrast
    with the local background so that a broad highlight cannot be mistaken
    for a joint. Trace each side continuously from the printed flap to the
    lower flange, allowing up to two pixels of outward motion per row.
    """
    with Image.open(filename) as image:
        assert image.size==(1156,344),filename
        red=np.asarray(image.convert('RGB'),dtype=float)[:,:,0]
    out=[]
    for side,first in ((-1,104),(1,109)):
        cols=577+side*np.arange(355,404)
        trace=red[first:first+35,cols]
        def mean(offset):
            return sum(trace[:,8+offset+k:-8+offset+k] for k in (-1,0,1))/3.
        cost=mean(0)-.5*(mean(-5)+mean(5))
        col=np.arange(cost.shape[1])
        delta=col[:,None]-col[None,:]
        turns=np.where((delta>=0)&(delta<=2),2.*(delta-.45)**2,np.inf)
        prev=cost[0]
        route=[]
        for row in cost[1:]:
            choices=prev[None,:]+turns
            route.append(choices.argmin(1))
            prev=choices.min(1)+row
        path=[prev.argmin()]
        for step in reversed(route):
            path.append(step[path[-1]])
        out.append(cols[8+np.asarray(path[::-1])])
    return np.asarray(out)


if __name__ == '__main__':
    reference = landmarks('reference.png')
    model = landmarks('studio-front.jpg')
    for label, target in reference.items():
        delta = model[label] - target
        print(label, 'photo', target, 'game', model[label], 'delta (px)', delta)
        assert np.abs(delta).max() <= 8, label

    error = np.abs(red_profiles(images / 'reference.png') -
                   red_profiles(images / 'studio-front.jpg'))
    print(len(error), 'flap stations, mean absolute difference in reference pixels')
    for column, label in enumerate(('Upper edge', 'Slot estimate', 'Lower edge')):
        values = error[:, column]
        print(label, 'mean', round(values.mean(), 2), '90th percentile',
              round(np.percentile(values, 90), 2), 'peak', round(values.max(), 2))
        # A dark letter shadow can locally dominate the narrow inter-foil
        # shadow in the photo. Use all samples including these outliers.
        assert values.mean() < 3. and np.percentile(values, 90) < 5., label

    shoulder=np.abs(shoulder_edges(images / 'reference.png')-
                    shoulder_edges(images / 'studio-front.jpg'))
    print(shoulder.size,'shoulder edges (px), mean',round(shoulder.mean(),2),
          'peak',round(shoulder.max(),2))
    assert np.all(shoulder.mean(1)<2.) and shoulder.max()<4.

    seams=np.abs(middle_seams(images/'reference-wing.png')-
                 middle_seams(images/'wing-match.png'))
    print(seams.size,'middle flap joint estimates in close-up pixels, mean',
          round(seams.mean(),2),'peak',seams.max())
    assert np.all(seams.mean(1)<2.) and seams.max()<6
