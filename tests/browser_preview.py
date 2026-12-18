from playwright.sync_api import sync_playwright
from pathlib import Path
import os,sys
from pathlib import Path
p=Path(sys.argv[1]).resolve()
with sync_playwright() as w:
 b=w.chromium.launch(executable_path=os.environ.get('CHROMIUM_EXECUTABLE'),args=['--no-sandbox'])
 page=b.new_page(viewport={'width':1440,'height':1000},device_scale_factor=1)
 errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
 page.goto(p.as_uri());page.wait_for_function("document.querySelector('#atlas-count').textContent.includes('30 entries')")
 page.wait_for_timeout(1100); a=page.locator('#atlas').screenshot();page.wait_for_timeout(700);c=page.locator('#atlas').screenshot()
 assert a!=c,'motion frozen'
 page.locator('#atlas-pause').click();page.wait_for_timeout(300);a=page.locator('#atlas').screenshot();page.wait_for_timeout(500);c=page.locator('#atlas').screenshot();assert a==c,'pause failed'
 page.locator('#atlas-time').evaluate('(e)=>{e.value=2;e.dispatchEvent(new Event("input"))}')
 page.wait_for_function("document.querySelector('#atlas-count').textContent.includes('12 entries')")
 early=page.locator('#atlas').screenshot();page.locator('#atlas-live').click();page.wait_for_function("document.querySelector('#atlas-count').textContent.includes('30 entries')");assert early!=page.locator('#atlas').screenshot()
 page.locator('#atlas-time').evaluate('(e)=>{e.value=0;e.dispatchEvent(new Event("input"))}')
 page.wait_for_function("document.querySelector('#atlas-count').textContent.includes('0 entries')")
 page.locator('#atlas-live').click();page.wait_for_function("document.querySelector('#atlas-count').textContent.includes('30 entries')")
 page.locator('#atlas-pause').click();page.wait_for_timeout(1500)
 page.screenshot(path=str(p.with_name('desktop-test.png')),full_page=True)
 assert not errors,errors
 mobile=b.new_page(viewport={'width':390,'height':844},device_scale_factor=1,is_mobile=True,has_touch=True,reduced_motion='reduce')
 mobile.goto(p.as_uri());mobile.wait_for_function("document.querySelector('#atlas-count').textContent.includes('30 entries')")
 assert mobile.evaluate("document.documentElement.scrollWidth <= innerWidth")
 assert mobile.locator('#atlas-pause').inner_text()=='Play motion'
 mobile.screenshot(path=str(p.with_name('mobile-test.png')),full_page=True)
 print("PASS: 30-entry motion, pause, 12-entry replay, blank origin, present, responsive, reduced motion; no JS exceptions")
 b.close()
