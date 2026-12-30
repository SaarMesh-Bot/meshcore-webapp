"""Funkparameter des Companions: Profil, freie Werte, Warnung, Rückkehr zu den vorherigen Werten."""
import sys
from playwright.sync_api import sync_playwright
from h import setup,connect,PAGE
F=[]
def ok(c,m):print('OK  ' if c else 'FAIL',m);c or F.append(m)
errs,dl=[],[]
with sync_playwright() as p:
    b=p.chromium.launch();pg=b.new_page(viewport={'width':1280,'height':900});setup(pg,errs,dl)
    pg.goto('file://'+PAGE);ok(pg.is_disabled('#btnSetRadio') and pg.is_disabled('#rfSf'),'ohne Verbindung gesperrt')
    connect(pg);pg.evaluate("switchTab('device')");pg.wait_for_timeout(300)
    rad=lambda:pg.evaluate('__sim.radio')
    vals=lambda:[pg.input_value(x) for x in('#rfFreq','#rfBw','#rfSf','#rfCr')]
    ok(vals()==['869.618','62.5','8','8'],f'Felder vom Gerät: {vals()}')
    ok('EU/UK Narrow' in pg.inner_text('#rfState') and pg.input_value('#rfPreset')=='0','Profil erkannt')
    ok(not pg.is_visible('#btnRfUndo'),'noch nichts zum Zurücksetzen')
    # unverändert → kein Befehl
    pg.click('#btnSetRadio');pg.wait_for_timeout(200);ok(11 not in pg.evaluate('__sim.calls') and not dl,'unverändert: nichts gesendet')
    # SF7/CR5 frei, Eingabe übersteht das Neuzeichnen, Komma als Dezimalzeichen
    pg.select_option('#rfSf','7');pg.select_option('#rfCr','5');pg.fill('#rfFreq','869,5');pg.evaluate('renderDevice()')
    ok(vals()==['869,5','62.5','7','5'] and pg.input_value('#rfPreset')=='','Eingabe bleibt erhalten, „Eigene Werte“')
    pg.click('#btnSetRadio');pg.wait_for_timeout(600)
    ok(rad()==[869500,62500,7,5],f'gesetzt: {rad()}');ok('Achtung' in dl[-1] and 'SF8' in dl[-1] and 'SF7' in dl[-1],'Warnung mit alt/neu')
    ok(pg.evaluate('__sim.radioLen')==11,'ohne Repeat-Byte')
    ok('SF7' in pg.inner_text('#rfState') and 'SF7' in pg.inner_text('#kvStats'),'Anzeige aktualisiert')
    pg.screenshot(path='radio.png',full_page=True)
    # zurück
    ok(pg.is_visible('#btnRfUndo'),'Zurück sichtbar');pg.click('#btnRfUndo');pg.wait_for_timeout(600)
    ok(rad()==[869618,62500,8,8] and vals()==['869.618','62.5','8','8'],'vorherige Werte wieder da')
    # nur CR → keine Netz-Warnung; Profil füllt die Felder
    pg.select_option('#rfCr','5');pg.click('#btnSetRadio');pg.wait_for_timeout(600);ok('Achtung' not in dl[-1] and rad()[3]==5,'nur CR: keine Netz-Warnung')
    pg.select_option('#rfPreset','1');ok(vals()==['869.618','62.5','7','5'],'Profil füllt Felder')
    pg.select_option('#rfPreset','5');pg.click('#btnSetRadio');pg.wait_for_timeout(600);ok('Frequenzband' in dl[-1] and rad()[0]==433650,'Hinweis auf anderes Band')
    # ungültige Frequenz
    n=len(dl);pg.fill('#rfFreq','abc');pg.click('#btnSetRadio');pg.wait_for_timeout(200);ok(len(dl)==n and rad()[0]==433650,'ungültige Frequenz abgelehnt')
    # Repeat bleibt auf erlaubter Frequenz an, sonst Hinweis
    pg.evaluate('S.dev.repeat=1');pg.fill('#rfFreq','869.495');pg.click('#btnSetRadio');pg.wait_for_timeout(600)
    ok(pg.evaluate('__sim.radioLen')==12 and 'Repeat' not in dl[-1],'Repeat beibehalten')
    pg.select_option('#rfPreset','0');pg.click('#btnSetRadio');pg.wait_for_timeout(600)
    ok('Repeat' in dl[-1] and pg.evaluate('S.dev.repeat')==0,'Hinweis: Repeat wird abgeschaltet')
    # Gerät übernimmt nicht → Fehler statt Erfolg
    pg.evaluate('__sim.radioIgnore=true');pg.select_option('#rfSf','9');pg.click('#btnSetRadio');pg.wait_for_timeout(600)
    ok('nicht bestätigt' in pg.inner_text('#toasts'),'nicht übernommene Werte werden gemeldet')
    pg.set_viewport_size({'width':380,'height':800});pg.wait_for_timeout(300)
    ok(pg.evaluate("(()=>{const c=document.querySelector('#rfCard');return c.scrollWidth<=c.clientWidth})()"),'passt aufs Handy')
    pg.locator('#rfCard').screenshot(path='radio_m.png')
    # Abbrechen ändert nichts; Englisch
    pg.evaluate("store.set('mcw.lang','en')");pg.reload();connect(pg);pg.evaluate("switchTab('device')");pg.wait_for_timeout(300)
    t=pg.inner_text('#rfCard');ok('Radio parameters' in t and 'Bandwidth' in t and 'Funk' not in t,'englisch')
    pg.evaluate("window.confirm=()=>false");r=rad();pg.select_option('#rfSf','10');pg.click('#btnSetRadio');pg.wait_for_timeout(300);ok(rad()==r,'Abbrechen ändert nichts')
    print('ERR',errs);b.close()
sys.exit(1 if F or errs else 0)
