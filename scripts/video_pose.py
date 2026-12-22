"""Local single-subject video -> timed MediaPipe landmarks. Optional fixed crop in source pixels."""
import argparse, hashlib, json, sys
from pathlib import Path
import numpy as np
import cv2
import mediapipe as mp
from mediapipe.tasks.python import vision

def digest(file):
    with file.open('rb') as stream:return hashlib.file_digest(stream,'sha256').hexdigest()

def extract(args):
    src=cv2.VideoCapture(str(args.video))
    if not src.isOpened():raise ValueError('Unreadable video')
    width,height=[int(src.get(k)) for k in (cv2.CAP_PROP_FRAME_WIDTH,cv2.CAP_PROP_FRAME_HEIGHT)]
    x,y,w,h=args.crop or (0,0,width,height)
    if not(0<=x<x+w<=width and 0<=y<y+h<=height and 0<=args.start<args.end):raise ValueError('Bad frame bounds')
    if args.anchor:
        ax,ay,aw,ah=args.anchor
        if not(0<=ax<ax+aw<=width and 0<=ay<ay+ah<=height):raise ValueError('Bad anchor bounds')
    options=vision.PoseLandmarkerOptions(base_options=mp.tasks.BaseOptions(model_asset_path=str(args.model.resolve())),
        running_mode=vision.RunningMode.VIDEO,num_poses=1,min_pose_detection_confidence=.45,min_pose_presence_confidence=.45)
    result=dict(file=args.video.name,sha256=digest(args.video),model_sha256=digest(args.model),dimensions=[width,height],
        crop=[x,y,w,h],anchor=args.anchor,fps=src.get(cv2.CAP_PROP_FPS),columns=['x_px','y_px','visibility','presence','world_x','world_y','world_z'],frames=[])
    if args.start>1:src.set(cv2.CAP_PROP_POS_MSEC,(args.start-1)*1000)
    last=-1
    template=None
    with vision.PoseLandmarker.create_from_options(options) as tracker:
        while True:
            ok,bgr=src.read()
            if not ok:break
            ms=round(src.get(cv2.CAP_PROP_POS_MSEC))
            if ms<round(args.start*1000):continue
            if ms>round(args.end*1000):break
            if ms<=last:raise ValueError('Decoder does not supply increasing timestamps')
            last=ms
            offset=[0,0]
            if args.anchor:
                ax,ay,aw,ah=args.anchor
                gray=cv2.cvtColor(bgr,cv2.COLOR_BGR2GRAY)
                if template is None:
                    template=gray[ay:ay+ah,ax:ax+aw].copy()
                    if template.std()<3:raise ValueError('Choose a textured background anchor')
                score=cv2.matchTemplate(gray,template,cv2.TM_CCOEFF_NORMED)
                _,quality,_,best=cv2.minMaxLoc(score)
                if quality<.75:raise ValueError('Background anchor lost, choose a fixed object')
                offset=[best[0]-ax,best[1]-ay]
            rgb=cv2.cvtColor(bgr[y:y+h,x:x+w],cv2.COLOR_BGR2RGB)
            im=mp.Image(image_format=mp.ImageFormat.SRGB,data=np.ascontiguousarray(rgb))
            detection=tracker.detect_for_video(im,ms)
            points=[]
            if detection.pose_landmarks:
                for p,q in zip(detection.pose_landmarks[0],detection.pose_world_landmarks[0]):
                    points.append([round(float(i),5) for i in (x+p.x*w,y+p.y*h,p.visibility,p.presence,q.x,q.y,q.z)])
            result['frames'].append(dict(ms=ms,points=points,camera_px=offset))
    src.release()
    count=sum(bool(f['points']) for f in result['frames'])
    if not count:raise ValueError('No human pose detected. Check crop or use a human reference. For a rigged model, sample its bones directly.')
    args.out.write_text(json.dumps(result,separators=(',',':')),encoding='utf8')
    print(count,'/',len(result['frames']),'detected',args.out)
if __name__=='__main__':
    a=argparse.ArgumentParser()
    for k in ('video','model','out'):a.add_argument(k,type=Path)
    a.add_argument('--start',type=float,default=0)
    a.add_argument('--end',type=float,required=True)
    a.add_argument('--crop',type=int,nargs=4)
    a.add_argument('--anchor',type=int,nargs=4,help='fixed background rectangle x y w h to track camera pan')
    extract(a.parse_args())
