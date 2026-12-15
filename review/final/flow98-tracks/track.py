import cv2, numpy as np, sys, json
FR='/tmp/claude-0/s/309181987735/scratchpad/f98/fr/%04d.png'
def quad_from_mask(m):
    cs,_=cv2.findContours(m,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)
    c=max(cs,key=cv2.contourArea); h=cv2.convexHull(c)
    per=cv2.arcLength(h,True)
    for e in np.linspace(0.01,0.1,40):
        a=cv2.approxPolyDP(h,e*per,True)
        if len(a)<=4: break
    if len(a)!=4: return None, cv2.contourArea(c)
    p=a.reshape(4,2).astype(float)
    # order TL,TR,BR,BL
    s=p.sum(1); d=p[:,0]-p[:,1]
    o=np.array([p[np.argmin(s)],p[np.argmax(d)],p[np.argmax(s)],p[np.argmin(d)]])
    return o, cv2.contourArea(c)
def track(f0,f1,seed,tol=18):
    out={}; sx,sy=seed
    for n in range(f0,f1+1):
        im=cv2.imread(FR%n); g=cv2.GaussianBlur(im,(5,5),0)
        m=np.zeros((im.shape[0]+2,im.shape[1]+2),np.uint8)
        cv2.floodFill(g.copy(),m,(int(sx),int(sy)),0,(tol,)*3,(tol,)*3,4|cv2.FLOODFILL_FIXED_RANGE|cv2.FLOODFILL_MASK_ONLY|(255<<8))
        m=m[1:-1,1:-1]
        m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((9,9),np.uint8))
        q,a=quad_from_mask(m)
        out[n]=None if q is None else q.tolist()
        ys,xs=np.nonzero(m); sx,sy=xs.mean(),ys.mean()
    return out
if __name__=='__main__':
    f0,f1,sx,sy,tol,name=int(sys.argv[1]),int(sys.argv[2]),float(sys.argv[3]),float(sys.argv[4]),float(sys.argv[5]),sys.argv[6]
    r=track(f0,f1,(sx,sy),tol); json.dump(r,open(f'/tmp/claude-0/s/309181987735/scratchpad/f98/{name}.json','w'))
    # overlay sheet
    ks=list(range(f0,f1+1,max(1,(f1-f0)//9)))
    tiles=[]
    for n in ks:
        im=cv2.imread(FR%n)
        if r[n]: cv2.polylines(im,[np.int32(r[n])],True,(0,0,255),2)
        cv2.putText(im,str(n),(10,40),0,1.2,(0,255,255),2)
        tiles.append(cv2.resize(im,(240,427)))
    cv2.imwrite(f'/tmp/claude-0/s/309181987735/scratchpad/f98/{name}.png',np.hstack(tiles))
    print(sum(v is None for v in r.values()),'misses')
