import assert from 'node:assert/strict';
import fs from 'node:fs/promises';
import {spawn} from 'node:child_process';
import os from 'node:os';
import path from 'node:path';

const profil = await fs.mkdtemp(path.join(os.tmpdir(), 'dispo-sexies-a-galerie-'));
const firefox = spawn('firefox', ['--headless','--no-remote','--profile',profil,'--remote-debugging-port','0','about:blank']);
let socket;
try {
    const port = await new Promise((ok, non) => {
        const timer = setTimeout(() => non(Error('Firefox BiDi indisponible')), 10000);
        const ecouter = donnees => {
            const m = donnees.toString().match(/WebDriver BiDi listening on ws:\/\/[^:]+:(\d+)/);
            if (m) { clearTimeout(timer); ok(m[1]); }
        };
        firefox.stdout.on('data', ecouter);
        firefox.stderr.on('data', ecouter);
        firefox.once('error', non);
    });
    socket = new WebSocket(`ws://127.0.0.1:${port}/session`);
    await new Promise((ok, non) => { socket.onopen=ok; socket.onerror=non; });
    let sequence=0;
    const enCours = new Map();
    socket.onmessage = ({data}) => {
        const reponse = JSON.parse(data);
        const demande = enCours.get(reponse.id);
        if (!demande) return;
        enCours.delete(reponse.id);
        clearTimeout(demande.delai);
        if (reponse.error) demande.non(Error(reponse.message));
        else demande.ok(reponse.result);
    };
    function bidi(method,params) {
        return new Promise((ok,non) => {
            const id = ++sequence;
            const delai = setTimeout(() => non(Error(method + ' sans réponse')),10000);
            enCours.set(id,{ok,non,delai});
            socket.send(JSON.stringify({id,method,params}));
        });
    }
    await bidi('session.new',{capabilities:{}});
    const {context} = await bidi('browsingContext.create',{type:'tab'});
    async function ev(expression) {
        const r = await bidi('script.evaluate',{expression,target:{context},awaitPromise:true});
        if (r.type === 'exception') throw Error(r.exceptionDetails.text);
        return r.result.value;
    }
    async function changer(id,valeur) {
        await ev(`(() => {const e=document.getElementById(${JSON.stringify(id)}); e.value=${JSON.stringify(valeur)}; e.dispatchEvent(new Event('input',{bubbles:true})); return true})()`);
    }
    const mode = process.argv[2] ?? 'fichier';
    const url = mode === 'http' ? 'http://127.0.0.1:18462/index.html' : new URL('../index.html',import.meta.url).href;
    await bidi('browsingContext.navigate',{context,url,wait:'complete'});
    const total = await ev('window.auditSexiesA.total');
    assert.equal(await ev('document.querySelectorAll("#liste article").length'),total);
    assert.ok(await ev('document.querySelectorAll("#familles button").length >= 13'));
    await changer('recherche','AGN-01');
    await changer('famille','Annuaire et agents');
    assert.equal(await ev('document.querySelectorAll("#liste article").length'),1);
    await changer('format','390');
    await ev('document.querySelector("#AGN-01 summary").click();true');
    await new Promise(ok=>setTimeout(ok,200));
    assert.equal(await ev('document.querySelectorAll("#AGN-01 figure").length'),2);
    assert.equal(await ev('document.querySelectorAll("#AGN-01 .comparaison").length'),1);
    assert.ok(await ev(`!!document.querySelector('#AGN-01 a[href$="-entiere.png"]')`));
    for (const [width,height] of [[1440,900],[390,844],[320,740]]) {
        await bidi('browsingContext.setViewport',{context,viewport:{width,height},devicePixelRatio:1});
        const debordants = await ev(`JSON.stringify([innerWidth, document.documentElement.scrollWidth,
            [...document.querySelectorAll('body *')].filter(e => e.getBoundingClientRect().right > innerWidth + 2)
                .slice(0,8).map(e => [e.tagName,e.id,e.className,e.getBoundingClientRect().right])])`);
        assert.ok(await ev('document.documentElement.scrollWidth <= innerWidth'), debordants);
    }
    await ev('document.querySelector("#AGN-01 figure button").click(); true');
    await ev('document.querySelector("#grande-image").decode().then(()=>true)');
    assert.equal(await ev('document.querySelector("#grande-image").naturalWidth'),390);
    assert.equal(await ev('document.querySelector("#visionneuse").open'),true);
    await bidi('input.performActions',{context,actions:[{type:'key',id:'clavier',actions:[
        {type:'keyDown',value:'\uE00C'},{type:'keyUp',value:'\uE00C'}
    ]}]});
    assert.equal(await ev('document.querySelector("#visionneuse").open'),false);
    await changer('theme','sombre');
    assert.equal(await ev('document.querySelectorAll("#AGN-01 figure").length'),1);
    await changer('recherche','OBS-003');
    await changer('famille','');
    await changer('priorite','P1');
    await changer('nature','Défaut avéré');
    assert.ok(await ev('!!document.querySelector("#NAV-01") && !document.querySelector("#AGN-01")'));
    await changer('statut','Non examiné');
    assert.equal(await ev('document.querySelectorAll("#liste article").length'),0);
    await ev('document.getElementById("filtrer").reset();true');
    await new Promise(ok=>setTimeout(ok,150));
    assert.equal(await ev('document.querySelectorAll("#liste article").length'),total);
    console.log(`Firefox · ${mode} · ${total} fiches · recherche, filtres, comparaison, taille réelle, page entière, Échap et petit écran conformes`);
} finally {
    socket?.close();
    firefox.kill('SIGTERM');
    await new Promise(ok => {
        if (firefox.exitCode !== null) ok();
        else { firefox.once('exit',ok); setTimeout(ok,1500).unref(); }
    });
    await fs.rm(profil,{recursive:true,force:true});
}
