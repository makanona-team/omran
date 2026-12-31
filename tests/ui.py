# فحص الواجهة في متصفح: python3 tests/ui.py <مجلد الصور> [العرض] [dark]
import sys,os,json
from playwright.sync_api import sync_playwright
out=sys.argv[1]; W=int(sys.argv[2]) if len(sys.argv)>2 else 390; dark=len(sys.argv)>3; os.makedirs(out,exist_ok=True)
U='file://'+os.path.abspath(os.path.join(os.path.dirname(__file__),'../app/src/main/assets/www/index.html')); CH='/usr/bin/google-chrome'
CFG=json.dumps({'now':0,'minVersion':0,'switches':{},'latestVersion':1,'latestName':'0.1','announcements':[{'id':'a1','title':'أهلاً','body':'نص','ts':1.79e12}]},ensure_ascii=False)
MOCK="window.calls=[];window.CFG="+CFG+""";window.Native=new Proxy({info:()=>JSON.stringify({vc:1,vn:"0.1",night:matchMedia("(prefers-color-scheme:dark)").matches}),config:()=>JSON.stringify(CFG),batteryOk:()=>false,notifOk:()=>true,isAdmin:()=>false,autoState:()=>'{"can":true,"ok":1}',remind:()=>'{"model":"Xiaomi Redmi"}',kept:()=>''},{get:(t,k)=>t[k]||((...a)=>{calls.push([k,...a])})});"""
with sync_playwright() as p:
    b=p.chromium.launch(executable_path=CH if os.path.exists(CH) else None,args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']); c=b.new_context(viewport={'width':W,'height':800},color_scheme='dark' if dark else 'light',reduced_motion='reduce',has_touch=True,is_mobile=True,device_scale_factor=1.5)
    c.add_init_script(MOCK); pg=c.new_page(); errs=[]; pg.on('pageerror',lambda e:errs.append(str(e))); pg.on('console',lambda m:m.type=='error' and errs.append(m.text)); pg.goto(U); pg.wait_for_timeout(700)
    def shot(n,full=True):
        w=pg.evaluate('document.documentElement.scrollWidth')
        if w>W: errs.append(f'عرض زائد {n}: {w}')
        pg.screenshot(path=f'{out}/{n}.png',full_page=full)
    def nav(h): pg.evaluate('h=>{location.hash=h}',h); pg.wait_for_timeout(300)
    def big(): return pg.inner_text('#res .big strong').split()[0]
    # الترحيب ثم الشرح
    assert pg.is_visible('#dlg #pn'); shot('00welcome',False); assert pg.locator('[data-ws]').count()==5; pg.fill('#pn','أحمد'); pg.click('[data-ws=civ]'); pg.click('#dlg .go'); pg.wait_for_timeout(900); assert pg.is_visible('#tour'); shot('01tour',False); pg.click('[data-tr=never]'); pg.wait_for_timeout(200)
    assert 'مرحباً أحمد' in pg.inner_text('#hi') and pg.locator('#cts a').count()==3 and pg.inner_text('#unread')=='1'; shot('02home'); t=pg.inner_text('body'); assert not any(x in t for x in ('قريباً','undefined','NaN')),t
    pg.fill('#q','خرسانة'); assert pg.locator('#ls a[href="#t-conc"]').count()==1; pg.fill('#q','')
    # الأداة
    nav('c-qty'); shot('03cat'); pg.click('a[href="#t-conc"]'); pg.wait_for_timeout(900)
    if pg.is_visible('#tour'): shot('04tour-tool',False); pg.click('[data-tr=never]'); pg.wait_for_timeout(200)
    assert big()=='18.9' and 'حساب نهائي' in pg.inner_text('.lvl') and '3 خلاطات' in pg.inner_text('#res'); shot('05conc')
    for ty in ('foot','col','cir','beam','strip','wall'):
        pg.select_option('#f-ty',ty); pg.wait_for_timeout(120); assert pg.locator('#form .fg').first.locator('label').count()<=6; pg.locator('#r3').screenshot(path=f'{out}/06-{ty}.png'); assert pg.evaluate("[...document.querySelectorAll('#pic svg text')].every(t=>{const a=t.getBBox(),v=t.ownerSVGElement.viewBox.baseVal;return a.x>=0&&a.x+a.width<=v.width&&a.y>=0&&a.y+a.height<=v.height})"),ty
    # أشكال متطرفة: الأرقام داخل الرسم
    for ty,o in (('beam',{'a':20,'b':200,'L':3}),('col',{'a':120,'b':20,'H':12.75}),('wall',{'L':250.5,'H':2.75,'t':25}),('slab',{'L':3,'W':100.25,'t':12.5}),('cir',{'D':250,'H':1.25}),('cir',{'D':30,'H':14.5})):
        pg.select_option('#f-ty',ty); [pg.fill(f'#f-{k}',str(v)) for k,v in o.items()]; pg.wait_for_timeout(60); assert pg.evaluate("[...document.querySelectorAll('#pic svg text')].every(t=>{const a=t.getBBox(),v=t.ownerSVGElement.viewBox.baseVal;return a.x>=0&&a.x+a.width<=v.width&&a.y>=0&&a.y+a.height<=v.height})"),(ty,o); pg.locator('#r3').screenshot(path=f'{out}/07-{ty}{len(o)}-{list(o.values())[0]}.png')
    # خطأ ثم إصلاح
    pg.select_option('#f-ty','slab'); pg.fill('#f-L',''); assert 'أدخل رقماً' in pg.inner_text('#form') and pg.is_disabled('#sv'); pg.fill('#f-L','12'); pg.fill('#f-W','10'); pg.fill('#f-t','15'); assert big()=='18.9'
    # الطلبية
    pg.click('#ad1'); pg.wait_for_timeout(300); assert big()=='18.9' and pg.locator('.bag .kv').count()==1 and pg.input_value('#f-n')=='0'; pg.click('#ad1'); assert pg.locator('.bag .kv').count()==1
    pg.select_option('#f-ty','col'); [pg.fill(f'#f-{k}',v) for k,v in (('a','30'),('b','60'),('H','3'),('n','16'))]; pg.wait_for_timeout(100); assert big()=='27.97',big(); shot('08bag'); pg.reload(); pg.wait_for_timeout(700); assert pg.locator('.bag .kv').count()==1 and big()=='27.97'
    if pg.is_visible('#tour'): pg.click('[data-tr=never]')
    pg.click('#od'); pg.wait_for_timeout(300); assert 'بيتون جاهز' in pg.inner_text('.sheet') and '28 m³' in pg.inner_text('.sheet'); shot('09order'); pg.evaluate('App.back()'); pg.wait_for_timeout(300); assert pg.locator('.bag .kv').count()==1
    pg.click('#rp'); pg.wait_for_timeout(300); x=pg.inner_text('.sheet'); assert 'عنصر مضاف 1' in x and 'درجة الحساب: حساب نهائي' in x and 'فراس' not in x; shot('10report'); pg.evaluate('App.back()'); pg.wait_for_timeout(300)
    # الحفظ في مشروع والعودة
    pg.click('#sv'); pg.fill('#pj','بناء 1'); pg.click('#dlg .go'); nav('saved'); assert 'بناء 1' in pg.inner_text('#view'); shot('11saved'); nav('p-'+'بناء 1'); shot('12prj'); pg.click('[data-o]'); pg.wait_for_timeout(300); assert big()=='27.97'; nav('pr-'+'بناء 1'); assert 'تقرير المشروع' in pg.inner_text('.sheet'); shot('13prjrep')
    nav('t-conc'); pg.click('[data-bag]'); assert pg.locator('.bag').count()==0; pg.click('#cm'); pg.fill('#f-n','10'); assert 'مقارنة' in pg.inner_text('#cmp'); pg.click('[data-cm=end]'); pg.click('#sh'); assert pg.evaluate("calls.some(c=>c[0]=='share'&&c[1].includes('ورشة العمران')&&!/[<>]/.test(c[1]))")
    # الرأي
    pg.click('[data-fb="0"]'); shot('14why',False); pg.click('[data-w="1"]'); pg.wait_for_timeout(300); assert pg.evaluate('location.hash')=='#msg' and 'تنقصها' in pg.input_value('#mx'); shot('15msg'); nav('t-conc'); assert 'شكراً' in pg.inner_text('#fbk'); u=pg.evaluate("JSON.parse(localStorage.use)"); assert u['dn_conc']==1 and u['why_1']==1
    # كل أداة: تفتح، لها نتيجة ورسم داخل حدوده، ولا يخرج شيء عن العرض، مع كل خيار من القوائم
    FIT="[...document.querySelectorAll('#pic svg text')].filter(t=>{const a=t.getBBox(),v=t.ownerSVGElement.viewBox.baseVal;return a.x<-1||a.x+a.width>v.width+1||a.y<-1||a.y+a.height>v.height+1}).map(t=>t.textContent)"
    for sec in ('rc','arch'): nav('c-'+sec); shot('03-'+sec)
    for i in pg.evaluate("Calc.tools.map(t=>t.id)"):
        nav('t-'+i); pg.wait_for_timeout(150)
        if pg.is_visible('#tour'): pg.click('[data-tr=never]')
        assert pg.locator('#res .big strong').count()>=1,i; z=pg.evaluate(FIT); assert not z,(i,z); shot('t-'+i); ov=pg.evaluate("[...document.querySelectorAll('#view *')].filter(e=>!e.closest('svg')&&e.getBoundingClientRect().width&&(e.getBoundingClientRect().left<-1||e.getBoundingClientRect().right>innerWidth+1)).length"); assert ov==0,(i,ov)
        for f,o in pg.evaluate("[...document.querySelectorAll('#form select')].map(s=>[s.id,[...s.options].map(x=>x.value)])"):
            if not pg.is_visible('#'+f): continue
            k=pg.input_value('#'+f)
            for x in o:
                if not pg.is_visible('#'+f): break
                pg.select_option('#'+f,x); z=pg.evaluate(FIT); assert not z,(i,f,x,z); w=pg.evaluate('document.documentElement.scrollWidth'); assert w<=W,(i,f,x,w)
            if pg.is_visible('#'+f): pg.select_option('#'+f,k)
        if pg.locator('#od').count() and pg.is_visible('#od'): pg.click('#od'); pg.wait_for_timeout(200); assert len(pg.inner_text('.sheet'))>80,i; pg.evaluate('App.back()'); pg.wait_for_timeout(200)
        pg.click('#rp'); pg.wait_for_timeout(200); x=pg.inner_text('.sheet'); assert 'درجة الحساب' in x and 'undefined' not in x and 'NaN' not in x,i; 
        if i=='lap': assert 'الكود العربي السوري' in x and '2012' in x; shot('t-lap-report')
        pg.evaluate('App.back()'); pg.wait_for_timeout(200)
    # أزرار الانتقال وقائمة النتائج
    nav('t-block'); pg.locator('#why details.ad:has-text("الخطوة التالية: الطينة") summary').click(); pg.click('[data-go2]:has-text("احسب الطينة")'); pg.wait_for_timeout(300); assert pg.evaluate('location.hash')=='#t-plast' and pg.input_value('#f-A')=='26',pg.input_value('#f-A')
    nav('t-cubes'); pg.click('[data-add=x]'); pg.wait_for_timeout(150); assert pg.locator('#form .it').count()==4; pg.fill('#f-x-3-r','12'); assert 'لا تحقق' in pg.inner_text('#res'); shot('t-cubes-bad'); nav('home'); shot('02home2')
    # القاموس: كل كلمة تفتح ويتلوّن مكانها، والبحث بلهجات مختلفة
    nav('home'); assert pg.locator('.lrn a').count()==2 and pg.locator('.site a').count()==2 and pg.locator('#qh').count()==1; pg.fill('#q','كمرة'); assert pg.locator('a[href="#d-bld.beam"]').count()==1; pg.fill('#q','تعشيش'); assert pg.locator('a[href="#fx-honey"]').count()==1; pg.fill('#q','استلام'); assert pg.locator('#ls a[href="#forms"]').count()>=1; pg.fill('#q','')
    pg.click('a[href="#dict"]'); pg.wait_for_timeout(200); assert pg.locator('.dw').count()==pg.evaluate('Dict.list.length'); shot('20dict'); pg.click('[data-dm=az]'); shot('21az',False)
    for q in ('خرسانة','stirrup','لياسة','طابوق','كوفراج','الكمره'): pg.fill('#dq',q); assert pg.locator('.dw').count()>=1,q
    pg.fill('#dq','كانة'); pg.click('[data-w="bre.st"]'); pg.wait_for_timeout(100); assert 'Stirrup' in pg.inner_text('#dlg') and 'العراق' in pg.inner_text('#dlg'); shot('22word',False); pg.click('#dlg .go'); pg.wait_for_timeout(100); assert 'Stirrup spacing' in pg.inner_text('#dlg'); pg.evaluate('App.back()')
    for w in pg.evaluate('Dict.list.map(w=>w.id)'): pg.evaluate("w=>{const d=document.getElementById('dlg');if(d)d.remove();location.hash='d-'+w}",w); pg.wait_for_timeout(25); assert pg.locator('#dlg .dv .pk,#dlg .dv .c2').count()>=1,w
    z=pg.evaluate("Dict.scenes.map(s=>{const d=document.createElement('div');d.style.width='360px';d.innerHTML=Dict.draw(s);document.body.append(d);const g=d.firstChild.getBBox();d.remove();return [s.id,g.x,g.y,g.x+g.width,g.y+g.height]}).filter(b=>b[1]<0||b[2]<0||b[3]>360||b[4]>150)"); assert not z,z
    # التشخيص: كل عرض، بمسارين، والانتقال إلى الأداة والعودة
    nav('home'); pg.click('.site a >> nth=0'); pg.wait_for_timeout(150); assert pg.locator('#view a.li').count()==10; shot('23fix')
    for i in pg.evaluate('Diag.list.map(d=>d.id)'):
        for a in ('y','n'):
            nav('fx-'+i); pg.wait_for_timeout(50)
            if pg.locator('[data-an=new]').count(): pg.click('[data-an=new]')
            if a=='y': shot('24q-'+i,False)
            for _ in range(9):
                if not pg.locator('[data-an="%s"]'%a).count(): break
                pg.click('[data-an="%s"]'%a)
            assert 'السبب الأرجح' in pg.inner_text('#view'),i
            if a=='y': shot('25r-'+i)
            nav('fix')
    nav('fx-weak')
    for _ in range(9):
        if not pg.locator('[data-an=n]').count(): break
        q=pg.inner_text('.qz h2'); pg.click('[data-an=%s]'%('y' if '28 يوماً' in q else 'n'))
    assert 'مقارنة خاطئة' in pg.inner_text('#view'); pg.click('[data-an=share]'); assert pg.evaluate("calls.some(c=>c[0]=='share'&&c[1].includes('نتيجة المكعبات'))"); pg.click('[data-an=go]'); pg.wait_for_timeout(250); assert pg.evaluate('location.hash')=='#t-cubes'; pg.evaluate('App.back()'); pg.wait_for_timeout(200); assert pg.evaluate('location.hash')=='#fx-weak'
    for _ in range(5): pg.click('[data-an=out]')
    assert 'جرّبت كل الأسباب' in pg.inner_text('#view')
    # النماذج: تعبئة وتوقيع ومحضر
    nav('forms'); shot('26forms'); assert pg.locator('[data-new]').count()==5
    for i in pg.evaluate('Forms.list.map(f=>f.id)'):
        nav('forms'); pg.click(f'[data-new={i}]'); pg.wait_for_timeout(700)
        if pg.is_visible('#tour'): pg.click('[data-tr=never]')
        pg.fill('[data-t=loc]','الطابق 1'); pg.fill('[data-t=prj]','بناء 1')
        if i=='pour':
            pg.select_option('[data-h=fc]','lo'); pg.fill('[data-h=V]','28'); pg.fill('[data-h=n]','2'); pg.click('#ra'); pg.fill('[data-r="0.no"]','101'); pg.fill('[data-r="0.q"]','8'); pg.fill('[data-r="0.a"]','8:00'); pg.fill('[data-r="0.b"]','9:45'); x=pg.inner_text('#ck2'); assert '105 دقيقة' in x and 'بقي 20' in x and 'والأقل لهذه الكمية 3' in x,x
        if i=='rebar': pg.fill('[data-h=c1]','25'); pg.fill('[data-h=c2]','18'); pg.click('#ra'); pg.fill('[data-r="0.no"]','ج1'); pg.fill('[data-r="0.p"]','8'); pg.fill('[data-r="0.a"]','6'); assert 'ينقص 2' in pg.inner_text('#ck2')
        for k in pg.evaluate("i=>Forms.items(Forms.byId(i)).map(q=>q.k)",i): pg.click(f'[data-q2="{k}"] [data-s=ok]')
        pg.click('[data-q2="0.0"] [data-s=no]'); pg.fill('[data-q2="0.0"] textarea','يُعاد'); shot('27f-'+i)
        pg.click('[data-dc=co]'); pg.click('[data-sn="0"]'); pg.fill('#sgn','أحمد'); bx=pg.locator('#sgp').bounding_box(); pg.mouse.move(bx['x']+20,bx['y']+40); pg.mouse.down(); [pg.mouse.move(bx['x']+20+k*9,bx['y']+40+(k%5)*9) for k in range(24)]; pg.mouse.up(); pg.click('#dlg .go'); pg.wait_for_timeout(200); assert 'موقّع ومقفل' in pg.inner_text('#view')
        pg.click('#fs'); assert pg.evaluate("calls.filter(c=>c[0]=='share').pop()[1].includes('يُعاد')"); pg.click('a[href^="#fr-"]'); pg.wait_for_timeout(200); x=pg.inner_text('.sheet'); assert 'يُعاد' in x and 'undefined' not in x and 'NaN' not in x and 'ورشة العمران' in x; shot('28r-'+i); pg.evaluate('App.back()'); pg.wait_for_timeout(200); pg.click('#ft'); pg.wait_for_timeout(200); assert pg.evaluate("location.hash").startswith('#t-')
    nav('p-'+'بناء 1'); assert '5 نماذج' in pg.inner_text('#view') or pg.locator('a[href^="#fm-"]').count()==5; shot('29prj'); nav('pr-'+'بناء 1'); shot('30prjrep')
    # الدروس: كل درس يُفتح بشرحه الكامل ورسوم خطواته، ولا شيء خارج العرض
    OV="[...document.querySelectorAll('#view *')].filter(e=>!e.closest('svg')&&!e.closest('.chips')&&e.getBoundingClientRect().width&&(e.getBoundingClientRect().left<-1||e.getBoundingClientRect().right>innerWidth+1)).map(e=>e.className+':'+e.textContent.slice(0,40))"
    nav('road'); shot('31road')
    for i in pg.evaluate('Road.all.map(l=>l.id)'):
        nav('l-'+i); x=pg.inner_text('#view'); assert 'ببساطة' in x and 'الخلاصة' in x and 'undefined' not in x and 'NaN' not in x,(i,x[:300]); assert pg.locator('#view svg .pk,#view svg .c2').count()>=1,i; z=pg.evaluate(OV); assert not z,(i,z); w=pg.evaluate('document.documentElement.scrollWidth'); assert w<=W,(i,w)
        if i in ('1a','1g','2h','3d','4j'): shot('32l-'+i)
    for h in ('l-z1','l-z4','l-e3','l-test'): nav(h); z=pg.evaluate(OV); assert not z,(h,z); shot('33'+h)
    # كل أسئلة الأرشيف: السؤال وحله داخل العرض
    pg.evaluate("location.hash='quiz'"); pg.wait_for_timeout(300); shot('34quiz'); nav('qz-iv'); assert pg.locator('details').count()==21; [d.click() for d in pg.locator('details summary').all()[:3]]; shot('35iv')
    for i in pg.evaluate("Quiz.T.filter((q,i)=>!/^d_/.test(q.id)||i%7==0).filter(q=>!/^[LS]\\d/.test(q.id)).map(q=>q.id)"):
        pg.evaluate("i=>{localStorage.removeItem('quiz');location.hash='home'}",i); pg.wait_for_timeout(15); pg.evaluate("i=>{location.hash='qz-one-'+i}",i); pg.wait_for_timeout(45); x=pg.inner_text('#view'); assert 'undefined' not in x and 'NaN' not in x,(i,x); pg.click('[data-o2="0"]')
        if pg.locator('#qc').count(): pg.click('#qc')
        pg.wait_for_timeout(15); z=pg.evaluate(OV); assert not z,(i,z); w=pg.evaluate('document.documentElement.scrollWidth'); assert w<=W,(i,w)
        if i in ('b1','nord'): shot('36q-'+i)
    # المبنى: كل مرحلة، والمس يفتح مرحلة الجزء، والروابط صحيحة
    nav('scene'); pg.wait_for_timeout(2500); assert pg.get_attribute('#t3d','aria-current')=='page' and pg.locator('#deck article').count()==8 and pg.locator('#gl').count()==1
    for k in range(8): pg.evaluate(f'__dbg.set({k},0)'); pg.wait_for_timeout(800); shot(f'37s{k}',False); assert pg.locator('#deck article.on').count()==1; o=pg.locator('#deck article.on').bounding_box(); assert o['x']>=0 and o['y']+o['height']<=740,(k,o)
    assert pg.evaluate("[...document.querySelectorAll('#deck a')].every(a=>{const h=a.hash.slice(1);return h.startsWith('t-')?!!Calc.tools.find(t=>'t-'+t.id==h):h.startsWith('l-')?!!Road.byId(h.slice(2)):h.startsWith('fx-')?!!Diag.byId(h.slice(3)):['forms','fix'].includes(h)})")
    pg.evaluate('__dbg.set(0,0)'); pg.wait_for_timeout(800); bx=pg.viewport_size; pg.mouse.click(W/2,250); pg.wait_for_timeout(1500); assert pg.evaluate('scrollY')>500; pg.click('#bare'); shot('38bare',False); pg.click('#bare')
    nav('home')
    pg.evaluate("CFG.switches={dict:false,diag:false,forms:false,road:false,quiz:false,view3d:false};App.onNative('config',JSON.stringify(CFG))"); nav('more'); nav('home'); assert pg.locator('.lrn').count()==0 and pg.locator('.site').count()==0; assert pg.locator('#qh').count()==0 and not pg.is_visible('#t3d'); nav('scene'); assert pg.evaluate('location.hash')=='#home'; nav('dict'); assert 'متوقف' in pg.inner_text('#view'); pg.evaluate("CFG.switches={};App.onNative('config',JSON.stringify(CFG))")
    # الصفحات
    for h in ('news','more','privacy','remind'): nav(h); shot('16'+h); x=pg.inner_text('#view'); assert not any(q in x for q in ('undefined','NaN','قريباً')),(h,x)
    # تحديث إجباري وبسيط وإيقاف أداة
    nav('home'); pg.evaluate("CFG.latestVersion=2;CFG.latestName='0.2';App.onNative('config',JSON.stringify(CFG))"); assert 'متوفر 0.2' in pg.inner_text('#up'); shot('17update',False); pg.evaluate("CFG.switches={tool_conc:false};App.onNative('config',JSON.stringify(CFG))"); nav('t-conc'); assert 'متوقفة مؤقتاً' in pg.inner_text('#view'); nav('home'); assert pg.locator('#cts a').count()==3,(pg.evaluate('location.hash'),pg.inner_text('body')[:900],errs); nav('c-qty'); assert pg.locator('#view a[href="#t-conc"]').count()==0
    pg.evaluate("CFG.minVersion=2;App.onNative('config',JSON.stringify(CFG))"); assert 'يلزم تحديث' in pg.inner_text('#dlg'); shot('18forced',False); b.close()
print('أخطاء:',errs); sys.exit(1 if errs else 0)
