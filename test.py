"""Run with python test.py after installing playwright, pillow, numpy and pymupdf."""
from pathlib import Path
from io import BytesIO
import os
import tempfile
import fitz
import numpy as np
from PIL import Image
from playwright.sync_api import sync_playwright

with sync_playwright() as pw, tempfile.TemporaryDirectory() as tmp:
    browser = pw.chromium.launch(executable_path=os.getenv('CHROMIUM'))
    page = browser.new_page(viewport=dict(width=1366, height=900), reduced_motion='reduce')
    errors = []
    page.on('pageerror', lambda err: errors.append(str(err)))
    page.goto(Path('index.html').resolve().as_uri())
    page.wait_for_selector('#dirs button', timeout=3000)
    if os.getenv('PREVIEW'):
        page.screenshot(path=os.environ['PREVIEW'], full_page=True)
    for width in (390, 860, 1366):
        page.set_viewport_size(dict(width=width, height=850))
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
    page.click('#play')
    page.wait_for_function('phase>0')
    page.click('#play')
    page.select_option('#preset', index=1)
    page.select_option('#preset', index=0)
    page.evaluate('choose(0)')
    stream = BytesIO()
    Image.new('RGB', (512, 401), 'red').save(stream, format='PNG')
    with page.expect_file_chooser() as picker:
        page.locator('#frames button').nth(1).click()
    picker.value.set_files(dict(name='red.png',mimeType='image/png',buffer=stream.getvalue()))
    page.wait_for_selector('#undo:enabled')
    assert page.evaluate('ctx.getImageData(10,10,1,1).data.join()') == '255,0,0,255'
    page.click('#undo')
    page.click('#export')
    def download(name):
        with page.expect_download() as event:
            page.click('#'+name)
        path=Path(tmp)/(name+'.png')
        event.value.save_as(path)
        image=Image.open(path)
        assert image.size==(4320,2880)
        return np.array(image.convert('RGBA'))[3::6,3::6].copy()
    base, mask = download('base'), download('mask')
    assert (mask[:,:,:3]==0).all()
    assert (mask[:,:,3]==0).sum()==240*160
    # Independently translate actual exported holes, then read through them.
    seen=set()
    for axis,(dx,dy) in enumerate([(1,0),(0,1),(1,1),(1,-1)]):
        for step in (0,1,2):
            holes=np.roll(mask[:,:,3], (dy*step,dx*step), axis=(0,1))==0
            actual=base[holes]
            seen.add(actual.tobytes())
            expected=page.evaluate(f'imageCanvas(banks[0][{(dx*step)%3+3*((dy*step)%3)}],W,H).toDataURL()')
            import base64
            assert np.array_equal(actual,np.array(Image.open(BytesIO(base64.b64decode(expected.split(",")[1]))).convert("RGBA")).reshape(-1,4))
    assert len(seen)==9
    page.evaluate('window.print=()=>{window.ready=true}; void 0')
    page.click('#paper')
    page.wait_for_function('window.ready===true')
    doc=fitz.open(stream=page.pdf(format='A4'),filetype='pdf')
    assert len(doc)==2
    boxes=[p.get_image_info()[0]['bbox'] for p in doc]
    assert np.allclose(boxes[0],boxes[1],atol=.2)
    x,y,r,b=boxes[0]
    assert np.allclose([(r-x)*25.4/72,(b-y)*25.4/72],[144,96],atol=.3)
    assert not errors,errors
    print('PASS layouts, playback, upload/undo, all 12 mask positions, 9 distinct pictures, two aligned PDF pages')
    browser.close()
