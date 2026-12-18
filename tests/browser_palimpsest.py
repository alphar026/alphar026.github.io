from playwright.sync_api import sync_playwright
from pathlib import Path
import os,sys,time,hashlib
p=Path(sys.argv[1]).resolve()
with sync_playwright() as w:
 b=w.chromium.launch(executable_path=os.environ.get('CHROMIUM_EXECUTABLE'),args=['--no-sandbox'])
 page=b.new_page(viewport={'width':1440,'height':1000},device_scale_factor=1)
 errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
 page.goto(p.as_uri())
 observed=[]
 for i,n in enumerate([5,12,21,30],1):
  page.wait_for_function(f"document.querySelector('#atlas').dataset.state==='{i}'",timeout=30000)
  assert f'{n} entries' in page.locator('#atlas-count').inner_text()
  assert page.locator('#atlas').get_attribute('data-memory-layers')==str(i-1)
  observed.append(n)
  if i==1: page.locator('#atlas').screenshot(path=str(p.with_name('palimpsest-origin.png')))
  if i==2: page.wait_for_timeout(750);page.locator('#atlas').screenshot(path=str(p.with_name('palimpsest-past.png')))
 page.wait_for_timeout(700)
 page.screenshot(path=str(p.with_name('palimpsest-present.png')),full_page=True)
 assert page.locator('#atlas').get_attribute('data-replaying')=='false'
 a=page.locator('#atlas').screenshot();page.wait_for_timeout(500);c=page.locator('#atlas').screenshot();assert a!=c,'present motion frozen'
 page.locator('#atlas-pause').click();a=page.locator('#atlas').screenshot();page.wait_for_timeout(400);assert a==page.locator('#atlas').screenshot(),'pause failed'
 page.locator('#atlas-time').evaluate('(e)=>{e.value=2;e.dispatchEvent(new Event("input"))}')
 page.wait_for_function("document.querySelector('#atlas').dataset.state==='2'")
 assert page.locator('#atlas').get_attribute('data-memory-layers')=='1'
 page.locator('#atlas-live').click();page.wait_for_function("document.querySelector('#atlas').dataset.state==='4'")
 assert page.locator('#atlas').get_attribute('data-memory-layers')=='3'
 page.locator('#atlas-time').evaluate('(e)=>{e.value=0;e.dispatchEvent(new Event("input"))}')
 page.wait_for_function("document.querySelector('#atlas').dataset.state==='0'")
 assert page.locator('#atlas').get_attribute('data-memory-layers')=='0'
 page.locator('#atlas-replay').click();page.wait_for_function("document.querySelector('#atlas').dataset.state==='1'")
 assert page.locator('#atlas').get_attribute('data-memory-layers')=='0'
 page.locator('#atlas-pause').click();page.wait_for_timeout(2200);assert page.locator('#atlas').get_attribute('data-state')=='1'
 page.locator('#atlas-live').click();page.wait_for_function("document.querySelector('#atlas').dataset.state==='4'")
 assert page.locator('#atlas').get_attribute('data-memory-layers')=='3'
 assert not errors,errors
 mobile=b.new_page(viewport={'width':390,'height':844},device_scale_factor=1,is_mobile=True,has_touch=True,reduced_motion='reduce')
 mobile.goto(p.as_uri());mobile.wait_for_function("document.querySelector('#atlas').dataset.state==='4'",timeout=30000)
 assert mobile.locator('#atlas').get_attribute('data-memory-layers')=='3'
 assert mobile.evaluate("document.documentElement.scrollWidth <= innerWidth")
 assert mobile.locator('#atlas-pause').inner_text()=='Play motion'
 mobile.screenshot(path=str(p.with_name('palimpsest-mobile.png')),full_page=True)
 print('PASS:',observed,'autoplay; 0→3 historical layers; current motion; paused motion; scrub removes future layers; replay; skip; reduced motion; mobile overflow; no JS exceptions')
 b.close()
