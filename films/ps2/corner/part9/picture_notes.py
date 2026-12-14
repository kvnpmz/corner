"""Bound notes made only from the native frames decoded from the verified movie."""
from pathlib import Path
import json
from PIL import Image, ImageDraw, ImageFont
from sound import digest

base = Path('out/part9')
frames = base / 'detail'
sha = digest('out/part9.mp4')
assert sha == json.load(open(frames / 'frames.json'))['sha256']
assert sha == json.load(open(base / 'verification/checks.json'))['sha256']
pages = [
    ('Villa Rosa', '0000–0289', [(20,'The walk'),(62,'Two gifts'),(223,'The collar')],
     'The pink car anchors the bottom of the first shot. The path through the flowers leads to the covered terrace. The cut to the front of the men makes the bag, the loose single and the fourth burger readable before anyone speaks.',
     'Watch 0085–0124 for the guest in coral and her partner. Gus gets only two words before the camera finds one more handsome man. The white collar finishes the joke.'),
    ('What Marv sees', '0290–0927', [(323,'The veil'),(703,'A listener'),(840,'Forever')],
     'Destiny has a job to do. She reaches across the flowers to adjust her sister’s veil, then checks it again. Marv reads a whole future into an ordinary moment.',
     'The declaration crosses four shots. Hold on Gus for part of the thought, then return to Destiny before coming close for the last words. The quiet after frame 0864 is part of the reading.'),
    ('The handoff', '0928–1137', [(953,'An offer'),(1043,'Shared grip'),(1096,'You remembered')],
     'Marv has separated one regular cheeseburger from the bag. Destiny takes it without surrendering the bouquet. Their fingers share the load on 1037–1049. She has the parcel to herself from 1050.',
     'Look at the paper edge and the contact of thumb and fingers. The wrapper label follows its surface. The remaining two singles stay in the bag. Compare the three alternate camera views in grip.png.'),
    ('Our ex', '1138–1488', [(1180,'The seat'),(1345,'Two bottom buns'),(1458,'A familiar answer')],
     'Destiny has saved Gus a seat beside her ex. His small correction connects all three histories. The girlfriend is already signing the book.',
     'Gus checks the plum lapel with his free hand. He still holds the separate double. Marv’s answer recalls the fitting in Part 7. The last line ends before the camera looks across the terrace.'),
    ('Across the terrace', '1489–1695', [(1515,'The axis'),(1567,'At the book'),(1695,'Across the cut')],
     'The view over Gus’s shoulder puts the signing table across the garden. Look for the woman in blue beside the ivory suit. A moving guest briefly interrupts the sightline.',
     'Gus looks screen right. The man in ivory looks left. His blink breaks the push toward his face. The last visible angle is within one degree of the line to Gus.'),
    ('The first look', '1696–1710', [(1696,'The reverse'),(1704,'Contact'),(1710,'Cut')],
     'A small faceted heart rises from the plum lapel as the corners of Gus’s mouth lift. It turns in the light. The camera stays with him for fifteen frames.',
     'The eye targets coincide on 1704–1710. The two men remain about 4.88 metres apart. End on the first shared look. Gus keeps the burger and the man gives no answer.'),
]


def font(name,n):
    return ImageFont.truetype('/usr/share/fonts/TTF/DejaVu'+name+'.ttf',n)


paper='#fcf6eb'
ink='#113336'
rose='#96353e'
sheets=[]
for index,(title,span,views,line1,line2) in enumerate(pages,1):
    page=Image.new('RGB',(1536,1860),paper)
    d=ImageDraw.Draw(page)
    d.rectangle((0,0,1535,254),ink)
    d.text((66,48),'THE CORNER    /    09     •     LIKE YOU ALWAYS DO',font=font('Sans-Bold',27),fill='#ffcf89')
    d.text((1468,48),span,anchor='ra',font=font('SansMono',27),fill=paper)
    d.text((60,110),title,font=font('Serif-Bold',77),fill=paper)
    for i,(f,label) in enumerate(views):
        x=63+i*480
        with Image.open(frames/f'{f:04}.png') as im:
            assert im.size==(720,1280)
            page.paste(im.resize((450,800),Image.Resampling.LANCZOS),(x,306))
        d.text((x,1130),f'{f:04}',font=font('SansMono-Bold',26),fill=rose)
        d.text((x+98,1130),label,font=font('Sans-Bold',26),fill=ink)
    y=1225
    for block in [line1,line2]:
        ft=font('Serif',35)
        text=''
        for word in block.split():
            if d.textlength(text+' '+word,font=ft)>1390:
                d.text((64,y),text,font=ft,fill=ink)
                text=''
                y+=51
            text=(text+' '+word).strip()
        d.text((64,y),text,font=ft,fill=ink)
        y+=81
    assert y < 1750, (index,y)
    d.line((64,1746,1471,1746),fill=rose,width=2)
    d.text((64,1774),'SHA-256  '+sha,font=font('SansMono',23),fill=ink)
    d.text((1470,1774),f'PICTURE NOTES    {index:02d} / 06',font=font('Sans-Bold',23),anchor='ra',fill=rose)
    sheets.append(page)
sheets[0].save(base/'Picture-notes.pdf',save_all=True,append_images=sheets[1:],resolution=160,quality=94,
               title='The Corner • Like You Always Do • Picture notes')
