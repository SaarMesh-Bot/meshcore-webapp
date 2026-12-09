import sys
from playwright.sync_api import sync_playwright
from h import setup,connect,PAGE
F=[]
def ok(c,m):print('OK  ' if c else 'FAIL',m);c or F.append(m)
errs,dl=[],[]
with sync_playwright() as p:
    b=p.chromium.launch();pg=b.new_page(viewport={'width':1100,'height':800});setup(pg,errs,dl);connect(pg,'file://'+PAGE)
    if pg.evaluate("typeof resendMsg==='undefined'"):print('SKIP: Seite kann noch nicht nochmal senden');b.close();sys.exit(0)
    # Kanal: eigene Nachricht nochmal senden → neue Nachricht mit neuem Zeitstempel, Eingabefeld bleibt unberührt
    pg.evaluate("S.active='ch:0';switchTab('chat')");pg.wait_for_timeout(200)
    pg.fill('#msgIn','Fleischkäse + Käse');pg.press('#msgIn','Enter');pg.wait_for_timeout(500)
    ok(pg.locator('#msgs .msg.out:last-child button[data-resend]').count()==1,'↻ an eigener Kanalnachricht')
    ok(pg.locator('#msgs .msg.in button[data-resend]').count()==0,'kein ↻ an fremden Nachrichten')
    pg.evaluate("S.msgs['ch:0'].slice(-1)[0].rx-=5000;S.msgs['ch:0'].slice(-1)[0].ts-=5000")
    pg.fill('#msgIn','Entwurf');pg.evaluate("renderConv()")
    n0=pg.evaluate("S.msgs['ch:0'].length")
    pg.click('#msgs .msg.out:last-child button[data-resend]');pg.wait_for_timeout(600)
    a=pg.evaluate("S.msgs['ch:0'].slice(-2)")
    ok(pg.evaluate("S.msgs['ch:0'].length")==n0+1,'neue Nachricht angehängt')
    ok(a[1]['text']=='Fleischkäse + Käse' and a[1]['dir']=='out' and a[1]['status']=='sent','gesendet: '+a[1]['status'])
    ok(a[1]['ts']//1000!=a[0]['ts']//1000 and a[1]['id']!=a[0]['id'],'neuer Zeitstempel und neue ID')
    ok(pg.evaluate("__sim.chanSent.filter(t=>t.includes('Fleischkäse + Käse')).length")==2,'zweimal an den Companion gegangen')
    ok(pg.input_value('#msgIn')=='Entwurf','Eingabefeld unverändert')
    # Doppelklick-Schutz
    pg.click('#msgs .msg.out:last-child button[data-resend]');pg.wait_for_timeout(300)
    ok(pg.evaluate("S.msgs['ch:0'].length")==n0+1,'nicht sofort nochmal')
    # Direktnachricht
    A=pg.evaluate("[...S.contacts.values()].find(c=>c.name==='Anna Handy').key")
    pg.evaluate(f"openChat('{A}')");pg.wait_for_timeout(200);pg.fill('#msgIn','DM nochmal');pg.press('#msgIn','Enter');pg.wait_for_timeout(600)
    conv=f"c:{A[:12]}"
    pg.evaluate(f"(()=>{{const m=S.msgs['{conv}'].slice(-1)[0];m.status='ok';m.rx-=5000;m.ts-=5000;renderConv()}})()")
    k=pg.evaluate(f"S.msgs['{conv}'].length")
    pg.click('#msgs .msg.out:last-child button[data-resend]');pg.wait_for_timeout(600)
    ok(pg.evaluate(f"S.msgs['{conv}'].length")==k+1 and pg.evaluate(f"S.msgs['{conv}'].slice(-1)[0].text")=='DM nochmal','Direktnachricht nochmal gesendet')
    # ohne Verbindung → Postausgang
    pg.evaluate("S.active='ch:0';renderConv()");pg.evaluate("S.msgs['ch:0'].slice(-1)[0].rx-=5000;S.connected=false;renderConv()")
    pg.click('#msgs .msg.out:last-child button[data-resend]');pg.wait_for_timeout(300)
    ok(pg.evaluate("S.msgs['ch:0'].slice(-1)[0].status")=='queued','ohne Verbindung in den Postausgang')
    pg.screenshot(path='resend.png')
    print('ERR',errs);b.close()
sys.exit(1 if F or errs else 0)
