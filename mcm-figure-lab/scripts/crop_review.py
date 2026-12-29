"""Compare the centres of unrotated PDF cells with a supplied display matrix.
Input uint8 gray or RGB, first row at top. Points are measured from top left."""
import numpy as np
import pymupdf as pdf

def check(file,expected,rect_pt,*,page=0,scale=4,tolerance=0):
    a=np.asarray(expected)
    if a.dtype!=np.uint8 or a.ndim not in (2,3) or not a.size:
        raise ValueError("Provide a nonempty uint8 display matrix")
    if a.ndim==2:a=np.repeat(a[...,None],3,axis=-1)
    if a.shape[2]!=3:raise ValueError("Expected gray or RGB")
    if not (0<=tolerance<=255 and np.isfinite(scale) and scale>0):
        raise ValueError("Invalid tolerance or raster scale")
    h,w=a.shape[:2]
    with pdf.open(file) as doc:
        p=doc[page];box=pdf.Rect(rect_pt)
        if box.is_empty or not p.rect.contains(box):
            raise ValueError("Patch outside the page")
        if min(box.width/w,box.height/h)*scale<2:
            raise ValueError("Increase scale to separate the sample centres")
        if (np.ceil(box.width*scale)+2)*(np.ceil(box.height*scale)+2)>32000000:
            raise ValueError("Check the matrix in smaller patches")
        px=p.get_pixmap(clip=box,matrix=pdf.Matrix(scale,scale),alpha=False,colorspace=pdf.csRGB)
        view=np.frombuffer(px.samples,dtype=np.uint8).reshape(px.height,px.width,3)
        def centres(base,extent,n,offset):
            return np.floor(scale*(base+extent*(np.arange(n)+.5)/n)).astype(int)-offset
        xs=centres(box.x0,box.width,w,px.x)
        ys=centres(box.y0,box.height,h,px.y)
        observed=view[np.ix_(ys,xs)]
        dif=np.max(np.abs(observed.astype(np.int16)-a),axis=2)
        bad=np.argwhere(dif>tolerance)
        return dict(samples=int(w*h),different=len(bad),max_delta=int(dif.max()),
                    examples=bad[:5].tolist(),scale=scale,tolerance=tolerance)

