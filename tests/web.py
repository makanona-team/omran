# فحص صفحة التحميل ونسخة الآيفون: python3 tests/web.py <مجلد الصور>
import sys,subprocess,time,json,urllib.request as U,re
from playwright.sync_api import sync_playwright
out=sys.argv[1]; B='http://localhost:8787'; K={'x-key':'k','content-type':'application/json'}
def api(p,b=None,h=K):
    return json.load(U.urlopen(U.Request(B+p,data=json.dumps(b).encode() if b is not None else None,headers=h)))
IP='Mozilla/5.0 (iPhone; CPU iPhone OS 18_1 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.1 Mobile/15E148 Safari/604.1'
AN='Mozilla/5.0 (Linux; Android 14; SM-A546B) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0 Mobile Safari/537.36'
# نسختان للمتصفح: 0.1 الحالية، و0.2 من نسخة مؤقتة تغيّر فيها ملف واحد
import tempfile,shutil,os
T=tempfile.mkdtemp(); X=T+'/x'; shutil.copytree('.',X,ignore=shutil.ignore_patterns('.git','a','l')); run=lambda d:subprocess.run(['node','worker/tools/web.js'],cwd=d,check=True,stdout=subprocess.DEVNULL)
def sub(f,a,b): s=open(f).read(); assert a in s,a; open(f,'w').write(s.replace(a,b))
g=X+'/app/build.gradle'; t0=open(g).read(); open(g,'w').write(re.sub(r"versionCode \d+","versionCode 1",re.sub(r"versionName '[^']+'","versionName '0.1'",t0))); run(X); shutil.copytree(X+'/worker/pub',T+'/pub'); L1=json.load(open(X+'/worker/pub/l/list.json'))
sub(g,'versionCode 1','versionCode 2'); sub(g,"'0.1'","'0.2'"); n0=X+'/app/src/main/assets/www/news.js'; open(n0,'a').write('// 0.2\n'); run(X); shutil.copytree(X+'/worker/pub/a',T+'/pub/a',dirs_exist_ok=True); json.dump(json.load(open(X+'/worker/pub/l/list.json'))+L1,open(T+'/pub/l/list.json','w')); os.environ['PUB']=T+'/pub'
def start():
    s=subprocess.Popen(['node','--no-warnings','tests/serve.mjs'])
    for _ in range(40):
        try: U.urlopen(B+'/config'); return s
        except Exception: time.sleep(.2)
s=start(); errs=[]
try:
  with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome' if __import__('os').path.exists('/usr/bin/google-chrome') else None)
    def ctx(ua,w=390,dark=False,alone=False,h=800):
        c=b.new_context(user_agent=ua,viewport={'width':w,'height':h},is_mobile=w<700,has_touch=w<700,color_scheme='dark' if dark else 'light',reduced_motion='reduce')
        if alone: c.add_init_script("Object.defineProperty(navigator,'standalone',{value:true})")
        pg=c.new_page(); pg.on('pageerror',lambda e:errs.append(str(e))); pg.on('console',lambda m:m.type=='error' and 'net::ERR_INTERNET' not in m.text and errs.append(m.text)); return c,pg
    def shot(pg,n,full=True):
        w=pg.evaluate('[document.documentElement.scrollWidth,innerWidth]')
        if w[0]>w[1]: errs.append(f'عرض زائد {n}: {w}')
        if full: pg.evaluate("async()=>{for(const i of document.images){i.loading='eager'}await Promise.all([...document.images].map(i=>i.decode().catch(()=>{})))}")
        pg.screenshot(path=f'{out}/{n}.png',full_page=full)
    # قبل النشر: لا تنزيل ولا نسخة
    c,pg=ctx(AN); pg.goto(B+'/'); assert pg.is_visible('.soon') and not pg.is_visible('.go') and not pg.is_visible('#steps'); shot(pg,'soon')
    pg.goto(B+'/app/'); assert pg.url==B+'/'; pg.goto(B+'/apk'); assert pg.url==B+'/'
    api('/admin/api/build',{'code':1,'name':'0.1','notes':'a'}); api('/admin/api/publish',{'code':1}); api('/admin/api/build',{'code':2,'name':'0.2','notes':'جديد'})
    t=api('/admin/api/state')['peek']; assert len(t)==18
    # أندرويد
    pg.goto(B+'/'); assert '0.1' in pg.inner_text('.hero') and pg.is_visible('.go') and not pg.is_visible('.ip.wy'); shot(pg,'android')
    pg.evaluate("document.querySelectorAll('details').forEach(d=>{d.open=true})")
    shot(pg,'android-open'); h=pg.content(); assert 'github' not in h.lower() and '{{' not in h
    r=U.urlopen(U.Request(B+'/apk?s=p')); assert r.url.startswith(B) and 'omran-0.1.apk' in r.headers['content-disposition']
    pg.goto(B+'/?t='+t); assert '0.2' in pg.inner_text('.hero') and t in pg.get_attribute('.hero .go','href'); pg.goto(B+'/?t=bad'); assert '0.1' in pg.inner_text('.hero'); c.close()
    c,pg=ctx(AN+' [FBAN/FB4A;FBAV/400]',360,True); pg.goto(B+'/'); assert pg.is_visible('#chr'); shot(pg,'android-dark-fb'); c.close()
    c,pg=ctx('Mozilla/5.0 (Windows NT 10.0) Chrome/130',1280,h=900); pg.goto(B+'/'); shot(pg,'desktop'); pg.click('[data-o=ios]'); assert pg.is_visible('.ip .st'); c.close()
    # آيفون
    c,pg=ctx(IP,375); pg.goto(B+'/'); assert pg.is_visible('.ip .st') and not pg.is_visible('#guard') and pg.locator('link[rel=manifest]').count()==1; shot(pg,'iphone'); pg.goto(B+'/app/'); pg.wait_for_timeout(1200); shot(pg,'app-safari',False)
    assert 'الشاشة الرئيسية' in pg.inner_text('#wbx') and not pg.evaluate("caches.open('omran').then(c=>c.match('/x/ready')).then(x=>!!x)"); c.close()
    c,pg=ctx(IP,390,alone=True); pg.goto(B+'/app/'); pg.wait_for_selector('#wbx.ok',timeout=60000); pg.click('#dlg button:has-text("تخطّي")'); pg.wait_for_timeout(300); shot(pg,'app-ready',False)
    D=lambda:[x for x in api('/admin/api/state')['devices']]; d=D(); assert d and d[0]['a']=='iOS 18' and d[0]['model']=='Apple iPhone' and d[0]['vc']==1,d
    # بلا إنترنت: السيرفر متوقف فعلاً
    s.kill(); s.wait(); pg.close(); pg=c.new_page(); pg.on('pageerror',lambda e:errs.append(str(e))); pg.goto(B+'/app/'); pg.wait_for_timeout(900); assert 'ورشة العمران' in pg.inner_text('#front')
    pg.evaluate("document.querySelectorAll('#tour').forEach(x=>x.remove())")
    for h in ('t-conc','c-qty','order','more','remind','admin','saved','privacy'):
        pg.evaluate('h=>{location.hash=h}',h); pg.wait_for_timeout(350); assert len(pg.inner_text('body'))>60,h
    pg.evaluate("location.hash='more'"); pg.wait_for_timeout(300); assert pg.locator('#mg').count()==0 or not pg.is_visible('#mg'); shot(pg,'app-more')
    imgs=pg.evaluate("""async()=>{const f=(await (await (await caches.open('omran')).match('/x/ready')).json()).f;let bad=[];for(const k of Object.keys(f)){for(const u of ['/a/'+WEB.b+'/'+k,...(/^img/.test(k)?['/app/'+k]:[])]){const r=await fetch(u).catch(()=>null);if(!r||!r.ok)bad.push(u)}}return [Object.keys(f).length,bad]}"""); assert imgs[0]>18 and [x for x in imgs[1] if 'files.json' not in x]==[],imgs
    # عودة السيرفر، ثم تحديث من 2.2.2 إلى 2.2.3 بعد النشر، وبياناته باقية
    s=start(); api('/admin/api/build',{'code':1,'name':'0.1','notes':'a'}); api('/admin/api/publish',{'code':1}); api('/admin/api/build',{'code':2,'name':'0.2','notes':'جديد'})
    pg.evaluate("localStorage.setItem('saved','[{\"id\":7,\"t\":\"conc\",\"n\":\"س\"}]')"); assert api('/config')['web']['c']==1; api('/admin/api/publish',{'code':2}); pg.evaluate("localStorage.setItem('w_at','0')"); pg.evaluate("location.hash='home'"); pg.wait_for_timeout(300); pg.click('#sync'); pg.wait_for_selector('#ug',timeout=15000)
    n=[]; pg.on('request',lambda r:'/a/2-' in r.url and r.resource_type=='fetch' and n.append(r.url)); pg.click('#ug'); pg.wait_for_function("window.WEB&&WEB.c===2",timeout=60000); pg.wait_for_timeout(800); assert 0<len(n)<25,len(n); assert '"id":7' in pg.evaluate("localStorage.saved"); assert not pg.is_visible('#updot'); shot(pg,'app-updated',False); print('ملفات نزلت في التحديث:',len(n))
    # الترتيب والنسخ الاحتياطي من المتصفح
    pg.evaluate("document.querySelectorAll('#dlg,#tour').forEach(x=>x.remove())"); 
    pg.evaluate("Native.backup('{\"saved\":[1]}')"); pg.wait_for_selector('#dlg .sum'); assert len(pg.inner_text('#dlg .sum'))==12
    pg.evaluate("Native.jsError('TypeError: x')"); pg.evaluate("Native.refresh(true)"); pg.wait_for_timeout(700); assert api('/admin/api/state')['crashes'][0]['model']=='Apple iPhone'
    st=api('/admin/api/state')['pages']; print('العدادات',st); c.close(); b.close()
finally: s.kill()
print('أخطاء:',errs)
