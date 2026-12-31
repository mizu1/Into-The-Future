from pathlib import Path
from playwright.sync_api import sync_playwright

import csv,io
root=Path(__file__).resolve().parents[2]
out=root/'outputs'/'季度政治经济推演'
out.mkdir(parents=True,exist_ok=True)
with sync_playwright() as pw:
 b=pw.chromium.launch(channel='msedge',headless=True)
 page=b.new_page(viewport={'width':1440,'height':1150})
 errors=[]
 page.on('pageerror',lambda e:errors.append(str(e)))
 page.goto((root/'docs'/'自动化与政治选择.html').as_uri())
 print(errors)
 assert page.locator('#compare tbody tr').count()==7
 page.screenshot(path=out/'预览.png')

 page.get_by_text('固定当前为对照').click()
 page.locator('#level').fill('5')
 page.locator('#metric').select_option('progress')
 assert '−18' in page.locator('#focus').inner_text().replace('-','−')
 page.locator('#step').click()
 assert 'Q1' in page.locator('#when').inner_text()
 for i in range(7):
  page.locator('nav button').nth(i).click()
  print(i,page.locator('#focus').inner_text()[:65])
  if i==5:assert '监控得分更高' in page.locator('#vote').inner_text()
  if i==0:
   with page.expect_download() as dl:page.locator('#save').click()
   dl.value.save_as(out/'基准七组30年.csv')
   rows=list(csv.reader(io.StringIO(dl.value.path().read_text('utf-8-sig'))))
   assert len(rows)==841 and len({len(r) for r in rows})==1
 page.locator('#years').select_option('50')
 page.locator('#time').fill('200')
 page.locator('#play').click();page.wait_for_timeout(850);page.locator('#play').click()
 assert int(page.locator('#time').input_value())<10
 print('7 x 50 years mean ms',page.evaluate('()=>{let start=performance.now();for(let i=0;i<4;i++)update();return (performance.now()-start)/4}'))
 page.set_viewport_size({'width':390,'height':850})
 print('mobile width',page.evaluate('document.body.scrollWidth'))
 assert page.evaluate('document.body.scrollWidth')<=390
 assert not errors,errors
 b.close()


