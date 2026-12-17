import sys,numpy as np,tifffile; from PIL import Image
L,O=sys.argv[1:3]; im=tifffile.imread(f'{L}/images/img_0130.tif'); Image.fromarray(im).convert('RGB').save(O+'/raw.jpg',quality=94)
col={1:(226,150,40),2:(46,160,80),3:(225,40,50),4:(240,205,30)}
for n,m in(('model','model_2'),('good',sys.argv[3])):
    k=tifffile.imread(f'{L}/masks/{m}/img_0130.tif'); a=np.stack([im]*3,-1).astype(float)
    for c,v in col.items(): a[k==c]=a[k==c]*.55+np.array(v)*.45
    Image.fromarray(a.astype('uint8')).save(O+f'/{n}.jpg',quality=94)
