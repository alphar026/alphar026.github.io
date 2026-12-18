from playwright.sync_api import sync_playwright
from pathlib import Path
import os,sys
p=Path(sys.argv[1]).resolve()
with sync_playwright() as w:
 b=w.chromium.launch(executable_path=os.environ.get('CHROMIUM_EXECUTABLE'),args=['--no-sandbox'])
 page=b.new_page(viewport={'width':1440,'height':1000},device_scale_factor=1)
 errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
 page.goto(p.as_uri())
 assert page.locator('.hero-photo button').count()==0,'unexpected playback buttons'
 def wait(i,c):
  page.wait_for_function(f"document.querySelector('#atlas').dataset.state==='{i}' && document.querySelector('#atlas').dataset.cycle==='{c}'",timeout=30000)
  assert page.locator('#atlas').get_attribute('data-memory-layers')==str(i-1)
 for c in range(2):
  for i,n in enumerate([5,12,21,30],1):
   wait(i,c);assert f'{n} entries' in page.locator('#atlas-count').inner_text()
   if c==1 and i==1:
    assert page.locator('#atlas').get_attribute('data-transition')=='return'
    page.wait_for_timeout(500)
    page.locator('#atlas').screenshot(path=str(p.with_name('continuous-dissolve.png')))
   if c==0 and i==4:
    page.wait_for_timeout(650)
    page.screenshot(path=str(p.with_name('continuous-present.png')),full_page=True)
    x=page.locator('#atlas').screenshot();page.wait_for_timeout(400);assert x!=page.locator('#atlas').screenshot()
 # Another automatic restart; user never needed a button.
 wait(1,2)
 # Scrub to middle; the loop automatically resumes, retaining no future layers.
 page.locator('#atlas-time').evaluate('(e)=>{e.value=2;e.dispatchEvent(new Event("input"))}')
 wait(2,2);wait(3,2);wait(4,2);wait(1,3)
 assert not errors,errors
 mobile=b.new_page(viewport={'width':390,'height':844},is_mobile=True,has_touch=True,reduced_motion='reduce')
 mobile.goto(p.as_uri());mobile.wait_for_function("document.querySelector('#atlas').dataset.state==='4'",timeout=30000)
 assert mobile.locator('#atlas').get_attribute('data-memory-layers')=='3'
 assert mobile.locator('.hero-photo button').count()==0
 assert mobile.evaluate("document.documentElement.scrollWidth <= innerWidth")
 a=mobile.locator('#atlas').screenshot();mobile.wait_for_timeout(1000);assert a==mobile.locator('#atlas').screenshot()
 mobile.screenshot(path=str(p.with_name('continuous-mobile.png')),full_page=True)
 print('PASS: two complete unattended loops, smooth return, layer accumulation/reset, manual timeline resumes, static reduced-motion, no playback buttons, no overflow, no JS errors')
 b.close()
