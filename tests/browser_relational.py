from pathlib import Path
from playwright.sync_api import sync_playwright
import os,sys
p=Path(sys.argv[1]).resolve()
with sync_playwright() as w:
 b=w.chromium.launch(executable_path=os.environ.get('CHROMIUM_EXECUTABLE','/usr/bin/chromium'),args=['--no-sandbox'])
 errors=[]
 page=b.new_page(viewport={'width':1440,'height':1000},device_scale_factor=1,reduced_motion='reduce')
 page.on('pageerror',lambda e:errors.append(str(e)))
 page.goto(p.as_uri());page.wait_for_function("document.querySelector('#atlas').dataset.state==='5'",timeout=60000)
 assert '351 entries' in page.locator('#atlas-count').inner_text()
 assert int(page.locator('#atlas').get_attribute('data-typed-traces'))>0
 page.screenshot(path=str(p.with_name('relational-present.png')),full_page=True)
 page.locator('#atlas').screenshot(path=str(p.with_name('relational-art.png')))
 page.locator('.atlas-relations > summary').click()
 page.locator('.atlas-filter').select_option('contradiction')
 item=page.locator('.relation-item').first;item.locator('summary').click()
 assert 'contradiction' in item.inner_text() and item.locator('blockquote').count()>=2
 assert 'NLI estimate' in item.inner_text()
 page.screenshot(path=str(p.with_name('relational-evidence.png')),full_page=True)
 mobile=b.new_page(viewport={'width':390,'height':844},device_scale_factor=1,reduced_motion='reduce',is_mobile=True,has_touch=True)
 mobile.on('pageerror',lambda e:errors.append(str(e)));mobile.goto(p.as_uri());mobile.wait_for_function("document.querySelector('#atlas').dataset.state==='5'",timeout=60000)
 assert mobile.evaluate('document.documentElement.scrollWidth<=window.innerWidth')
 mobile.screenshot(path=str(p.with_name('relational-mobile.png')),full_page=True)
 live=b.new_page(viewport={'width':1440,'height':1000},device_scale_factor=1)
 live.on('pageerror',lambda e:errors.append(str(e)));live.goto(p.as_uri())
 for i,n in enumerate([5,30,110,220,351],1):
  live.wait_for_function(f"document.querySelector('#atlas').dataset.state==='{i}'",timeout=60000)
  assert f'{n} entries' in live.locator('#atlas-count').inner_text()
  assert live.locator('#atlas').get_attribute('data-memory-layers')==str(i-1)
  if i in (2,5):live.locator('#atlas').screenshot(path=str(p.with_name(f'relational-{n}-live.png')))
 live.wait_for_function("document.querySelector('#atlas').dataset.cycle==='1' && document.querySelector('#atlas').dataset.state==='1'",timeout=60000)
 assert live.locator('#atlas').get_attribute('data-memory-layers')=='0'
 assert live.locator('.hero-photo button').count()==0
 assert not errors,errors
 print('PASS: complete continuous chronology, grayscale memory, typed edges, evidence inspection, mobile layout, reduced motion, no playback controls or JS errors')
 b.close()
