"""Sprache der Oberfläche: Umschalten, Übersetzung fester und dynamischer Texte, Nachrichteninhalte bleiben unverändert."""
import sys
from playwright.sync_api import sync_playwright
from h import setup,connect,PAGE
F=[]
def ok(c,m):print('OK  ' if c else 'FAIL',m);c or F.append(m)
errs=[];dlg=[]
with sync_playwright() as p:
    b=p.chromium.launch();pg=b.new_page(viewport={'width':1280,'height':900});setup(pg,errs,dlg)
    pg.goto('file://'+PAGE)
    ok(pg.inner_text('nav#tabs').count('Karte')>=1,'Standard Deutsch')
    pg.evaluate("switchTab('device')");pg.select_option('#setLang','en');pg.wait_for_load_state('load');pg.wait_for_timeout(500)
    nav=pg.inner_text('nav#tabs');ok('Map' in nav and 'Contacts' in nav and 'Device' in nav,'Navigation englisch: '+nav.replace('\n',' '))
    ok(pg.get_attribute('#btnBle','title')=='Experimental: Bluetooth LE','title übersetzt')
    ok(pg.evaluate("document.documentElement.lang")=='en','html lang')
    connect(pg)
    pg.wait_for_timeout(300)
    ok('Connected to' in pg.inner_text('#toasts'),'Toast mit Präfix übersetzt')
    pg.evaluate("switchTab('chat');S.active='ch:'+S.channels[0].idx;renderAll()");pg.wait_for_timeout(300)
    ok(pg.get_attribute('#msgIn','placeholder')=='Message…','Platzhalter')
    pg.fill('#msgIn','Karte');pg.click('#btnSend');pg.wait_for_timeout(500)
    ok(pg.locator('#msgs .msg .txt').last.inner_text()=='Karte','Nachrichteninhalt bleibt Deutsch')
    pg.evaluate("switchTab('admin');ADM.key=null;renderAdmin()");pg.wait_for_timeout(300)
    t=pg.inner_text('#admMain');ok('Repeater overview' in t and 'Battery' in t,'Admin-Übersicht englisch')
    pg.screenshot(path='i18n_en.png')
    pg.evaluate("switchTab('device')");pg.wait_for_timeout(200);pg.screenshot(path='i18n_en_dev.png',full_page=True)
    pg.evaluate("switchTab('device')");pg.select_option('#setLang','fr');pg.wait_for_load_state('load');pg.wait_for_timeout(500)
    nav=pg.inner_text('nav#tabs');ok('Carte' in nav and 'Appareil' in nav,'Navigation französisch')
    connect(pg);pg.evaluate("switchTab('map')");pg.wait_for_timeout(500);pg.screenshot(path='i18n_fr_map.png')
    ok('Visibilité' in pg.inner_text('#mapPanel'),'Kartenpanel französisch')
    pg.evaluate("switchTab('device')");pg.select_option('#setLang','de');pg.wait_for_load_state('load');pg.wait_for_timeout(300)
    ok('Karte' in pg.inner_text('nav#tabs'),'zurück auf Deutsch')
    print('ERR',errs);b.close()
sys.exit(1 if F or errs else 0)
