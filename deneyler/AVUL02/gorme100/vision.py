"""AVUL sensor model: opaque RGB8 data only across the perception boundary.
NumPy + Python stdlib. An image file is never executed or fetched.
"""
import math
import numpy as np

WIDTH = 64
N_FEATURES = 16
FEATURE_NAMES = ("red", "green", "blue", "area_scale", "rms_radius", "width", "height",
                 "third_harmonic", "fourth_harmonic", "compact_second", "compact_fourth",
                 "anisotropy", "skew", "horizontal", "vertical", "contrast")
_Y, _X = np.mgrid[:WIDTH,:WIDTH].astype(np.float32)
_X -= 31.5
_Y -= 31.5

def _blur(x):
    """Three-tap separable approximation to an optical point spread."""
    z = x.copy()
    z[:,1:-1] = .25*(x[:,:-2] + 2*x[:,1:-1] + x[:,2:])
    x = z.copy()
    x[1:-1] = .25*(z[:-2] + 2*z[1:-1] + z[2:])
    return x

def render(shape:int, color:int, near:int, seed:int, hard=False):
    """A simulated equal-area colored cutout, projected onto an RGB sensor."""
    if shape not in (0,1,2) or color not in (0,1,2) or near not in (0,1):
        raise ValueError("shape/color: 0..2, near: 0..1")
    g = np.random.default_rng(seed)
    # Radius is the radius of a circle with the projected area, in pixels.
    radius = (14. if near else 8.)*g.uniform(*((.84,1.12) if hard else (.94,1.06)))
    shift = g.uniform(-1.,1.,2)*(6.0 if hard else 3.8)
    theta = g.uniform(-1.,1.)*(math.pi if hard else .28)
    cs,sn = math.cos(theta),math.sin(theta)
    u,v = _X-shift[0],_Y-shift[1]
    x,y = cs*u-sn*v,sn*u+cs*v
    if shape==0:
        d = radius - np.sqrt(x*x+y*y)
    elif shape==1:
        d = radius*math.sqrt(math.pi)/2 - np.maximum(abs(x),abs(y))
    else:
        d = radius*math.sqrt(math.pi/(3*math.sqrt(3))) - np.maximum(y,.8660254*abs(x)-.5*y)
    cover = np.clip(d+.5,0.,1.)
    if hard or g.random()<.55:
        cover = _blur(cover)
    if hard and g.random()<.65:
        cover = _blur(cover)
    albedo = g.uniform(.027,.06,3).astype(np.float32)
    albedo[int(color)] = g.uniform(.53,.85)
    base = g.uniform(.055,.18)
    field = base + cover[:,:,None]*(albedo-base)
    # Vary radiance and illumination without tying them to the class.
    gains = g.uniform(*((.69,1.31) if hard else (.93,1.07)),3).astype(np.float32)
    light = g.uniform(*((.38,1.45) if hard else (.85,1.1)))
    gradient = (g.uniform(-1,1)*_X+g.uniform(-1,1)*_Y)*(.006 if hard else .0016)
    radiance = field*gains*(light*(1+gradient[:,:,None]))
    # Poisson shot noise, Gaussian read noise, saturation, quantization.
    electrons = 360. if hard else 1900.
    measured = g.poisson(np.maximum(0.,radiance)*electrons).astype(np.float32)
    measured += g.standard_normal(measured.shape,dtype=np.float32)*(3.5 if hard else 1.6)
    raw = np.rint(np.clip(measured/electrons,0.,1.)*1023.)/1023.
    return np.rint(255.*raw**(1/2.2)).astype(np.uint8)

def encode(rgb):
    """Encode a raw RGB8 camera frame in binary PPM P6."""
    a = np.asarray(rgb)
    if a.ndim!=3 or a.shape[2]!=3 or a.dtype!=np.uint8 or not min(a.shape[:2]):
        raise ValueError("An H x W x 3 RGB8 array is required")
    h,w = a.shape[:2]
    return f"P6\n{w} {h}\n255\n".encode("ascii")+a.tobytes()

def decode(data):
    """Decode one binary PPM P6 (8-bit channels) from bytes, with size checks."""
    if not isinstance(data,(bytes,bytearray,memoryview)):raise TypeError("binary PPM required")
    data=memoryview(data).cast('B')
    # Never strip leading whitespace from binary pixels.
    # A single delimiter/trailing CRLF is required after 255.
    p=0; tokens=[]
    for _ in range(4):
        while p<len(data) and p<4096:
            if data[p] in b' \r\n\t':p+=1;continue
            if data[p]==35:
                while p<len(data) and p<4096 and data[p] not in b'\r\n':p+=1
                continue
            break
        start=p
        while p<len(data) and p<4096 and data[p] not in b' \r\n\t#':p+=1
        if start==p or p>=4096:raise ValueError("Invalid PPM header")
        tokens.append(bytes(data[start:p]))
    if tokens[0]!=b'P6' or tokens[3]!=b'255' or not all(i.isdigit() and len(i)<=6 for i in tokens[1:3]):
        raise ValueError('Expected binary PPM P6, maxval 255')
    if p>=len(data) or data[p] not in b' \r\n\t':raise ValueError('Missing delimiter')
    w,h=map(int,tokens[1:3])
    n=h*w*3
    p+=2 if bytes(data[p:p+2])==b'\r\n' and len(data)-p-2==n else 1
    if not 0<w*h<=16_777_216 or len(data)-p!=n:raise ValueError('PPM payload size')
    return np.frombuffer(data,offset=p,dtype=np.uint8).reshape(h,w,3).copy()

def feature(rgb):
    """16 bounded descriptors of *pixels*, no object labels or camera metadata.
    A color-contrast region against the border is assumed. For real images,
    supply a square RGB8 crop around one object when possible.
    """
    a=np.asarray(rgb)
    if a.ndim!=3 or a.shape[2]!=3 or a.dtype!=np.uint8 or min(a.shape[:2])<4:
        raise ValueError('An H x W x 3 uint8 RGB frame is required')
    if a.shape[:2]!=(64,64):
        h,w=a.shape[:2]; side=min(h,w)
        idx=((np.arange(64)+.5)*side/64).astype(int)
        a=a[(h-side)//2+idx[:,None],(w-side)//2+idx[None,:]]
    pixels=a.astype(np.float32)/255.
    # Estimate camera/background color from the outer two pixels.
    border=np.concatenate((pixels[:2],pixels[-2:],pixels[:,:2].transpose(1,0,2),pixels[:,-2:].transpose(1,0,2)))
    d=pixels-border.mean((0,1))
    r,g,b=d.transpose(2,0,1)
    contrast=np.sqrt(((r-g)**2+(g-b)**2+(b-r)**2)*.5)
    contrast=_blur(contrast)
    top=float(np.partition(contrast.ravel(),-36)[-36])
    if top<.02:return np.zeros(N_FEATURES)
    strength=np.clip((contrast/top-.35)*4.,0.,1.)
    mass=float(strength.sum())
    weight=strength/mass
    rgbdev=np.array([(weight*q).sum() for q in (r,g,b)],dtype=float)
    rgbdev-=rgbdev.min()
    rgbdev/=max(rgbdev.sum(),1e-8)
    cx=float((_X*weight).sum());cy=float((_Y*weight).sum())
    x=_X-cx;y=_Y-cy
    xx=x*x;yy=y*y;xy=x*y;rad2=xx+yy
    def avg(q):return float((q*weight).sum())
    m2=max(avg(rad2),1.e-7); m4=max(avg(rad2*rad2),1.e-7)
    c3=math.hypot(avg(x*(xx-3*yy)),avg(y*(3*xx-yy)))/(m2**1.5)
    c4=math.hypot(avg((xx-yy)**2-4*xy*xy),avg(4*xy*(xx-yy)))/m4
    a2=math.hypot(avg(xx-yy),2*avg(xy))/m2
    skew=math.hypot(avg(x*rad2),avg(y*rad2))/(m2**1.5)
    return np.clip(np.array([*rgbdev,math.sqrt(mass/math.pi)/19.,math.sqrt(m2)/14.,
            math.sqrt(avg(xx))/10.,math.sqrt(avg(yy))/10.,c3*1.55,c4*2.,
            (2*math.pi*m2/mass-.96)*3.5,(m4/(m2*m2)-1.28)*2.5,
            a2,skew,(cx+32)/64.,(cy+32)/64.,top],float),0.,1.)
