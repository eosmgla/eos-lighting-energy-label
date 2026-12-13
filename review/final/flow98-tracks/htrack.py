import cv2, numpy as np, json, sys
FR='/tmp/claude-0/s/309181987735/scratchpad/f98/fr/%04d.png'
def htrack(f0,f1,quad,step=1):
    q=np.float32(quad); out={f0:q.tolist()}
    prev=cv2.cvtColor(cv2.imread(FR%f0),cv2.COLOR_BGR2GRAY)
    for n in range(f0+step,f1+step,step):
        cur=cv2.cvtColor(cv2.imread(FR%n),cv2.COLOR_BGR2GRAY)
        m=np.zeros_like(prev); c=q.mean(0); big=(q-c)*1.15+c
        cv2.fillConvexPoly(m,np.int32(big),255)
        p0=cv2.goodFeaturesToTrack(prev,400,0.003,4,mask=m)
        p1,st,_=cv2.calcOpticalFlowPyrLK(prev,cur,p0,None,winSize=(21,21),maxLevel=3)
        pb,st2,_=cv2.calcOpticalFlowPyrLK(cur,prev,p1,None,winSize=(21,21),maxLevel=3)
        ok=(st[:,0]==1)&(st2[:,0]==1)&(np.linalg.norm((pb-p0).reshape(-1,2),axis=1)<0.7)
        H,inl=cv2.findHomography(p0[ok],p1[ok],cv2.RANSAC,1.5)
        q=cv2.perspectiveTransform(q.reshape(-1,1,2),H).reshape(4,2)
        out[n]=q.tolist(); prev=cur
    return out
if __name__=='__main__':
    f0,f1=int(sys.argv[1]),int(sys.argv[2]); quad=json.loads(sys.argv[3]); name=sys.argv[4]
    step=1 if f1>f0 else -1
    r=htrack(f0,f1,quad,step); json.dump(r,open(f'/tmp/claude-0/s/309181987735/scratchpad/f98/{name}.json','w'))
    ks=sorted(r)[::max(1,len(r)//8)]
    tiles=[]
    for n in ks:
        im=cv2.imread(FR%n); cv2.polylines(im,[np.int32(r[n])],True,(0,0,255),2)
        cv2.putText(im,str(n),(10,40),0,1.2,(0,255,255),2)
        x0=int(min(p[0] for p in r[n]))-80; y0=int(min(p[1] for p in r[n]))-80
        x0=max(0,x0); y0=max(0,y0)
        tiles.append(cv2.resize(im[y0:y0+420,x0:x0+340],(340,420)))
    cv2.imwrite(f'/tmp/claude-0/s/309181987735/scratchpad/f98/{name}.png',np.hstack(tiles))
    print(r[max(r)] if step>0 else r[min(r)])
