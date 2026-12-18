from pathlib import Path
from playwright.sync_api import sync_playwright
import sys,time,os
p=Path(sys.argv[1]).resolve()
with sync_playwright() as w:
 b=w.chromium.launch(executable_path=os.environ.get('CHROMIUM_EXECUTABLE'),args=['--no-sandbox'])
 page=b.new_page(viewport={'width':1440,'height':1000},device_scale_factor=1,reduced_motion='reduce')
 errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
 page.goto(p.as_uri());page.wait_for_function("document.querySelector('#atlas').dataset.state==='5'",timeout=60000)
 assert '351 entries' in page.locator('#atlas-count').inner_text()
 page.screenshot(path=str(p.with_name('polycentric-present.png')),full_page=True)
 page.locator('#atlas').screenshot(path=str(p.with_name('polycentric-art.png')))
 assert not errors,errors
 # second live page including motion and cycle
 a=b.new_page(viewport={'width':1440,'height':1000},device_scale_factor=1)
 a.on('pageerror',lambda e:errors.append(str(e)))
 a.goto(p.as_uri())
 for i,n in enumerate([5,30,110,220,351],1):
  a.wait_for_function(f"document.querySelector('#atlas').dataset.state==='{i}'",timeout=60000)
  assert f'{n} entries' in a.locator('#atlas-count').inner_text()
  assert a.locator('#atlas').get_attribute('data-memory-layers')==str(i-1)
  if i in (2,5):
   a.wait_for_timeout(700);a.locator('#atlas').screenshot(path=str(p.with_name(f'polycentric-{n}-live.png')))
 a.wait_for_function("document.querySelector('#atlas').dataset.cycle==='1' && document.querySelector('#atlas').dataset.state==='1'",timeout=60000)
 assert a.locator('#atlas').get_attribute('data-memory-layers')=='0'
 assert a.locator('.hero-photo button').count()==0
 assert not errors,errors
 print('PASS: 5→30→110→220→351 actual semantic graph states, graphite memory, continuous restart, reduced motion, no JS errors')
 b.close()
