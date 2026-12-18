from readings import V
import play,sys
from PIL import Image,ImageDraw
play.data()
w=288
play.make_cast(reuse_maps=True)
play.open_stage(w,0)
nums=[int(n) for n in sys.argv[1:]] or [(s["start"]+s["end"])//2 for s in play.shots]
for i in range(0,len(nums),10):
    sheet=Image.new("RGB",(w*5,512*2))
    for j,f in enumerate(nums[i:i+10]):
        im=play.render(f)
        im.save(V/f"preview-{f}.png")
        ImageDraw.Draw(im).text((4,4),str(f))
        sheet.paste(im,(j%5*w,j//5*512))
    sheet.save(V/f"grid{i//10}.jpg",quality=92)
print("PASS",len(nums))
