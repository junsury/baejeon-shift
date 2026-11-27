# 원래 주간 + 남의 야간 대근인 날: 주간에 휴가 가능, 야간 대근은 남음
import sys, os, json, tempfile, datetime
SHOT=sys.argv[1]; sys.argv=[sys.argv[0]]
src=open(os.path.join(os.path.dirname(__file__),'run.py')).read().replace('\nrun()','\n')
R={'__file__':os.path.join(os.path.dirname(os.path.abspath(__file__)),'run.py')}; exec(compile(src,'run.py','exec'),R)
# B2 주간 + C1 야간을 B2가 대근하는 날: 2026-12-09 기준, 지났으면 8일(한 주기)씩 미룸
d=datetime.date(2026,12,9)
while d<=datetime.date.today()+datetime.timedelta(days=3): d+=datetime.timedelta(days=8)
D=json.loads(json.dumps(R['TEST_DATA']))
D['events']=[{"_id":"cv1","type":"leave","memberId":"C1","date":d.isoformat(),"shift":"야","leaveType":"연차","coverType":"cover","coverId":"B2","createdAt":1792000000001}]
D['requests']=[]
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=getattr(p,os.environ.get('BROWSER','chromium')).launch()
    ctx,pg,errs=R['page'](b,R['ADMIN'],900); pg.goto(R['BASE']); pg.wait_for_timeout(500)
    pg.click('[data-g=google]'); pg.wait_for_timeout(500)
    f=tempfile.NamedTemporaryFile('w',suffix='.json',delete=False); json.dump(D,f,ensure_ascii=False); f.close()
    pg.set_input_files('#gImport',f.name); pg.click('[data-g=setup]'); pg.wait_for_timeout(1500)
    pg.click('[data-g=pick][data-id=B2]'); pg.wait_for_timeout(800)
    pg.click('[data-tab=attend]'); pg.wait_for_timeout(300); pg.click('[data-att=add]'); pg.wait_for_timeout(300)
    pg.select_option('#lWho','B2'); pg.wait_for_timeout(200)
    pg.evaluate("v=>{const i=document.getElementById('lDate');i.value=v;i.dispatchEvent(new Event('change',{bubbles:true}))}", d.isoformat()); pg.wait_for_timeout(600)
    info=pg.inner_text('#lInfo')
    print('blocked', '대근' in info and '휴가를 쓸' in info, 'cands', pg.locator('#lCover input[name=cover]').count()>0)
    pg.screenshot(path=SHOT+'/lvcover.png',full_page=True)
    pg.locator('#lCover input[name=cover]:not([disabled])').first.check(); pg.wait_for_timeout(200)
    pg.click('#lSave'); pg.wait_for_timeout(1000)
    n=(d-datetime.date(1970,1,1)).days
    pg.click('[data-tab=team]'); pg.wait_for_timeout(300); pg.click('[data-tv=month]'); pg.wait_for_timeout(300)
    while pg.inner_text('#mLbl')!=d.isoformat()[:7].replace('-','.'): pg.click('#mNext'); pg.wait_for_timeout(200)
    pg.click('td[data-m=B2][data-n="%d"]'%n); pg.wait_for_timeout(300)
    det=pg.inner_text('#cellDetail'); print('after', '휴가' in det, '야간' in det and '대근' in det)
    pg.screenshot(path=SHOT+'/lvcover2.png')
    print('errs',[e for e in errs if 'ERR_FAILED' not in e])
