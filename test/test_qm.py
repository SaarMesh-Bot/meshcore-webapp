import sys
from playwright.sync_api import sync_playwright
from h import setup,connect,PAGE
F=[]
def ok(c,m):print('OK  ' if c else 'FAIL',m);c or F.append(m)
errs,dl=[],[]
with sync_playwright() as p:
    b=p.chromium.launch();pg=b.new_page(viewport={'width':1100,'height':800});setup(pg,errs,dl);connect(pg,'file://'+PAGE)
    if pg.evaluate("typeof qmOpen==='undefined'"):print('SKIP: Seite hat noch keine Vorlagen');b.close();sys.exit(0)
    pg.evaluate("S.active='ch:0';switchTab('chat')");pg.wait_for_timeout(200)
    pg.evaluate("addMsg('ch:0',{dir:'in',from:'JARVIS',text:'test',ts:Date.now(),rx:Date.now(),snr:4.25,hops:3});addMsg('ch:0',{dir:'in',from:'Anna',text:'test 2',ts:Date.now(),rx:Date.now(),hops:'direkt'})")
    pg.wait_for_timeout(300)
    inp=pg.locator('#msgIn')
    # Standard: eine Vorlage -> Klick füllt direkt
    pg.locator('#msgs .msg.in').nth(0).locator('[data-qm]').click();pg.wait_for_timeout(150)
    ok(inp.input_value()=='@[JARVIS] | ack | 3 Hops','Standardvorlage: '+repr(inp.input_value()))
    ok(not pg.evaluate("(S.msgs['ch:0']||[]).some(m=>m.dir==='out')"),'Nichts automatisch gesendet')
    pg.locator('#msgs .msg.in').nth(1).locator('[data-qm]').click();pg.wait_for_timeout(150)
    ok(inp.input_value()=='@[Anna] | ack | direkt','Direkt empfangen: '+repr(inp.input_value()))
    # Eigene Vorlagen über Einstellungen
    pg.evaluate("switchTab('device')")
    pg.fill('#setQm','@[{name}] | ack in Saarbrücken | {hops}\n\n@[{name}] SNR {snr}\nGuten Morgen zusammen!')
    pg.dispatch_event('#setQm','change');pg.wait_for_timeout(100)
    ok(pg.evaluate("JSON.stringify(store.get('mcw.qm'))")=='["@[{name}] | ack in Saarbrücken | {hops}","@[{name}] SNR {snr}","Guten Morgen zusammen!"]','Gespeichert ohne Leerzeilen')
    pg.evaluate("switchTab('chat')");pg.wait_for_timeout(300)
    pg.locator('#msgs .msg.in').nth(0).locator('[data-qm]').click();pg.wait_for_timeout(150)
    ok(pg.is_visible('#qmBox'),'Mehrere Vorlagen -> Auswahl')
    items=pg.evaluate("[...document.querySelectorAll('#qmBox .mi .nm')].map(x=>x.textContent)")
    ok(items==['@[JARVIS] | ack in Saarbrücken | 3 Hops','@[JARVIS] SNR 4.2 dB','Guten Morgen zusammen!'] or items==['@[JARVIS] | ack in Saarbrücken | 3 Hops','@[JARVIS] SNR 4.3 dB','Guten Morgen zusammen!'],'Vorschau: '+str(items))
    pg.click('#qmBox .mi');pg.wait_for_timeout(100)
    ok(inp.input_value()=='@[JARVIS] | ack in Saarbrücken | 3 Hops','Auswahl übernommen: '+repr(inp.input_value()))
    ok(not pg.is_visible('#qmBox'),'Auswahl danach zu')
    # ⚡ neben Senden: nur Vorlagen ohne Nachrichtenbezug
    pg.click('#btnQm');pg.wait_for_timeout(100)
    items=pg.evaluate("[...document.querySelectorAll('#qmBox .mi .nm')].map(x=>x.textContent)")
    ok(items==['Guten Morgen zusammen!'],'Compose-Menü: '+str(items))
    pg.keyboard.press('Escape');pg.click('#msgIn');pg.keyboard.press('Escape');pg.wait_for_timeout(100)
    ok(not pg.is_visible('#qmBox'),'Esc schließt')
    # Senden funktioniert normal
    inp.fill('@[JARVIS] | ack in Saarbrücken | 3 Hops');inp.press('Enter');pg.wait_for_timeout(500)
    ok(pg.evaluate("__sim.chanSent&&__sim.chanSent.includes('@[JARVIS] | ack in Saarbrücken | 3 Hops')"),'Senden mit Enter')
    pg.locator('#msgs .msg.in').nth(0).locator('[data-qm]').click();pg.wait_for_timeout(150);pg.screenshot(path='qm.png')
    # Alle Vorlagen gelöscht -> Knopf weg
    pg.evaluate("switchTab('device')");pg.fill('#setQm','');pg.dispatch_event('#setQm','change');pg.evaluate("switchTab('chat')");pg.wait_for_timeout(300)
    ok(pg.locator('#msgs [data-qm]').count()==0,'Ohne Vorlagen kein ⚡ an Nachrichten')
    print('ERR',errs);b.close()
sys.exit(1 if F or errs else 0)
