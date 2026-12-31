"""Dò khớp cơ thể và mốc khuôn mặt trên ảnh gốc bằng MediaPipe (Apache-2.0, chạy CPU).
Ghi rig/find.json; điểm sai được chỉnh tay trong rig/fix.json."""
import os,sys,json
from pathlib import Path
import numpy as np,cv2,mediapipe as mp
from mediapipe.tasks import python as mpt
from mediapipe.tasks.python import vision as V
from prep import ROOT,MODELS,CACHE
J={'nose':0,'shoulderL':11,'shoulderR':12,'elbowL':13,'elbowR':14,'wristL':15,'wristR':16,'fingerL':19,'fingerR':20,'hipL':23,'hipR':24,'kneeL':25,'kneeR':26,'ankleL':27,'ankleR':28,'heelL':29,'heelR':30,'toeL':31,'toeR':32}
def main(ids):
    pose=V.PoseLandmarker.create_from_options(V.PoseLandmarkerOptions(base_options=mpt.BaseOptions(model_asset_path=str(MODELS/'pose.task')),min_pose_detection_confidence=.2))
    face=V.FaceLandmarker.create_from_options(V.FaceLandmarkerOptions(base_options=mpt.BaseOptions(model_asset_path=str(MODELS/'face_landmarker.task')),min_face_detection_confidence=.15,min_face_presence_confidence=.15,output_face_blendshapes=False))
    f=ROOT/'rig/find.json';f.parent.mkdir(exist_ok=True);db=json.loads(f.read_text()) if f.exists() else {}
    for n in ids:
        im=cv2.imread(str(CACHE/f'cast/{n}.png'),-1).astype(np.float32);a=im[...,3:]/255
        rgb=(im[...,2::-1]*a+150*(1-a)).astype(np.uint8).copy();H,W=rgb.shape[:2]
        s=cv2.resize(rgb,(W//2,H//2),interpolation=cv2.INTER_AREA)
        r=pose.detect(mp.Image(image_format=mp.ImageFormat.SRGB,data=s.copy()));e={'size':[W//4,H//4]}
        if r.pose_landmarks:
            p=r.pose_landmarks[0];e['pose']={k:[round(p[i].x*W/4,1),round(p[i].y*H/4,1),round(p[i].z*W/4,1),round(p[i].visibility,2)] for k,i in J.items()}
        cx,cy=(np.array(e['pose']['nose'][:2])*4 if 'pose' in e else (W/2,H*.15));best=None
        for half in (int(W*.18),int(W*.25),int(W*.36),int(W*.5)):
            x0,y0=int(max(0,cx-half)),int(max(0,cy-half));x1,y1=int(min(W,cx+half)),int(min(H,cy+half))
            c=rgb[y0:y1,x0:x1].copy()
            q=face.detect(mp.Image(image_format=mp.ImageFormat.SRGB,data=c))
            if q.face_landmarks:
                L=q.face_landmarks[0];best=[[round((x0+l.x*c.shape[1])/4,2),round((y0+l.y*c.shape[0])/4,2),round(l.z*c.shape[1]/4,2)] for l in L];break
        if best:e['face']=best
        db[n]=e;print(n,'pose' in e,'face' in e,flush=True)
    f.write_text(json.dumps(db,separators=(',',':')))
if __name__=='__main__':main(sys.argv[1:] or [p.stem for p in sorted((CACHE/'cast').glob('*.png'))])
