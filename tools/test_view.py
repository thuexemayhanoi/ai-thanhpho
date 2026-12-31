from pathlib import Path
from playwright.sync_api import sync_playwright
import sys
Path('proof').mkdir(exist_ok=True)
with sync_playwright() as pw:
 browser=pw.chromium.launch(executable_path=__import__('shutil').which('google-chrome') or __import__('shutil').which('chromium'),headless=True)
 for mobile in (True,False):
  page=browser.new_page(viewport={'width':390,'height':844} if mobile else {'width':1366,'height':910})
  errors=[]
  page.on("pageerror",lambda e:errors.append(str(e)))
  page.on("console",lambda m:errors.append(m.text[:150]) if m.type=='error' else None)
  page.goto(Path(sys.argv[1]).resolve().as_uri())
  page.set_default_timeout(7000)
  page.wait_for_selector('.tile')
  page.wait_for_function('document.querySelector("#cover").naturalWidth>0')
  page.screenshot(path='proof/'+('mobile' if mobile else 'wide')+'.jpg',quality=82)
  assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
  for tap,total in [('AI026',73),('AI225',69),('AI001',71)]:
   page.click('#featured [data-id="'+tap+'"]')
   assert str(total)+' mã' in page.locator('#total').inner_text(),page.locator('#total').inner_text()
  page.click('#clear')
  for item in ['NV11','GT01','AT09','CD30','CD01','KD01','FX10','BC07','CT025','DC45','NĐ01']:
   page.fill('#query',item);page.locator('.tile').first.click(timeout=3000);page.wait_for_selector('dialog[open]')
   if item[:2] in ['GT','AT']:page.wait_for_function("document.querySelector('audio')?.duration>0")
   if item[:2] in ['CD','FX','KD']:
    page.wait_for_selector('#controls input[type=range]')
    assert page.locator('#display canvas').count()==1
   if item=='DC45':page.screenshot(path='proof/dialog.jpg')
   if item=='CT025' and 'index.html' not in sys.argv[1]:
    with page.expect_download(timeout=4000) as dl:page.get_by_text('Tải riêng CT025').click()
    assert dl.value.suggested_filename=='CT025.png'
   page.click('#close')
  page.click('#clear')
  while page.is_visible('#more'):page.click('#more')
  assert page.locator('.tile').count()==563
  page.wait_for_timeout(280)
  print('mobile',mobile,'errors',errors[:3],len(errors),flush=True)
  assert not errors
  page.close()
 browser.close()
