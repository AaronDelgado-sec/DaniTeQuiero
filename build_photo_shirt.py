"""Rectify mirrored reference print, remove photographed necklace to avoid duplicate 3D accessory.
Usage: python build_photo_shirt.py /path/to/elevator-reference.png
Coordinates are calibrated to the supplied 945x2048 reference, not a generic extractor.
"""
import sys,cv2,numpy as np
from pathlib import Path
from PIL import Image
R=Path(__file__).parent
im=np.array(Image.open(sys.argv[1]).convert('RGB'))
assert im.shape[:2]==(2048,945), 'Reference dimensions changed; recalibrate crop.'
quad=np.float32([[334,874],[538,861],[555,1196],[368,1216]])
M=cv2.getPerspectiveTransform(quad,np.float32([[0,0],[419,0],[419,639],[0,639]]))
art=cv2.warpPerspective(im,M,(420,640))[:,::-1].copy()
mask=np.zeros((640,420),np.uint8)
cv2.polylines(mask,[np.array([[123,0],[142,48],[165,91],[205,42],[236,0]],np.int32)],False,255,9)
cv2.line(mask,(165,87),(164,149),255,12);cv2.line(mask,(143,122),(181,119),255,13)
art=cv2.inpaint(art,mask,5,cv2.INPAINT_TELEA)
Image.fromarray(art).save(R/'assets/shirt-print.jpg',quality=96)
