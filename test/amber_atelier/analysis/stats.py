import cv2, numpy as np, sys

paths = {
 'frag1': '/workspace/test/amber_atelier/analysis/refs/frag1_full.png',
 'frag2': '/workspace/test/amber_atelier/analysis/refs/frag2_full.png',
 'proud1': '/workspace/test/amber_atelier/analysis/refs/proud1_full.png',
 'proud2': '/workspace/test/amber_atelier/analysis/refs/proud2_full.png',
 'amberlift': '/workspace/test/amber_atelier/analysis/refs/amberlift_25.png',
 'part12': '/workspace/test/amber_atelier/analysis/part12/p12_25.png',
}
for n,p in paths.items():
    im = cv2.imread(p)[:,:,::-1].astype(np.float32)/255
    hsv = cv2.cvtColor((im*255).astype(np.uint8), cv2.COLOR_RGB2HSV).astype(np.float32)
    lum = im @ [0.299,0.587,0.114]
    sat = hsv[:,:,1]/255; val=hsv[:,:,2]/255
    g = cv2.cvtColor((im*255).astype(np.uint8), cv2.COLOR_RGB2GRAY).astype(np.float32)/255
    gx = cv2.Sobel(g, cv2.CV_32F,1,0,ksize=3); gy=cv2.Sobel(g,cv2.CV_32F,0,1,ksize=3)
    edge = np.sqrt(gx*gx+gy*gy).mean()
    lap = cv2.Laplacian(g, cv2.CV_32F).var()
    # local contrast / std at 8px blocks
    bh, bw = g.shape[0]//32, g.shape[1]//32
    blocks = g[:bh*32,:bw*32].reshape(bh,32,bw,32)
    local_std = blocks.std(axis=(1,3)).mean()
    # mean saturation weighted by val
    print(f"{n:10s} lum={lum.mean():.3f} std={lum.std():.3f} p5={np.percentile(lum,5):.2f} p95={np.percentile(lum,95):.2f} sat={sat.mean():.3f} val={val.mean():.3f} edge={edge:.4f} lapvar={lap:.5f} localstd={local_std:.3f}")
    # dominant hues
    hist = np.histogram(hsv[:,:,0], bins=12, range=(0,180), weights=sat)[0]
    hist = hist/hist.sum()
    print('   hue hist:', ' '.join(f'{v:.2f}' for v in hist))
    # top colors quantized
    q = (im*255//32*32+16).astype(np.uint8).reshape(-1,3)
    # end
