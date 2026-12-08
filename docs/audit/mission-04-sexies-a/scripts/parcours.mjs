import fs from 'node:fs/promises';
import { execFileSync } from 'node:child_process';

export async function parcourir(api) {
    const {options, config, serveur, base, mot, format, paire, autrePaire, route,
        ev, lire, lireAsync, go, page, existe, click, centrer, remplir, soumettre, taille, serie,
        attendreSi, attendre, connecter, relever, touche, noter, selecteur, bidi, contexte} = api;
    const groupe = [...options].find(o => o.startsWith('lot='))?.slice(4);
    const present = sel => '!!' + selecteur(sel);
    const test = (id, expression) => attendreSi(expression).then(() => noter(id, expression, true));
    const contient = texte => `document.body.innerText.includes(${JSON.stringify(texte)})`;
    const chemin = texte => `location.pathname.includes(${JSON.stringify(texte)})`;
    const fermer = () => touche('\uE00C');
    const onglet = nom => `#${nom} > summary`;
    const fragment = async (id, url, entete, marqueur) => {
        const mesure = await lireAsync(`fetch(${JSON.stringify(url)},{headers:{${JSON.stringify(entete)}:'1'}}).then(async r=>({
            status:r.status, entete:r.headers.get(${JSON.stringify(entete)}), vary:r.headers.get('Vary'),
            fragment: (await r.text()).includes(${JSON.stringify(marqueur)})
        }))`);
        noter(id, 'Réponse partielle de l’application', mesure);
        if (mesure.status !== 200 || !mesure.fragment) throw Error('Fragment attendu absent');
    };
    const filtres = 'input[name=recherche], input[name=agent]';
    const menu = '.dispo-menu-toggle';
    const menuOuvert = 'document.querySelector("#dispo-sidebar").classList.contains("ouverte")';
    async function menuCas(id, etat, formats) {
        await serie(id, etat, formats, {ajuster: async largeur => {
            if (largeur < 800 && !await ev(menuOuvert)) await click(menu);
        }});
    }
    function fichier(sel, nom, contenu, type) {
        return ev(`(() => {
            const e=${selecteur(sel)}, transfert=new DataTransfer();
            transfert.items.add(new File([${JSON.stringify(contenu)}], ${JSON.stringify(nom)}, {type:${JSON.stringify(type)}}));
            e.files=transfert.files;
            e.dispatchEvent(new Event('change', {bubbles:true}));
            return true;
        })()`);
    }
    async function journalServeur(regexp) {
        for (let i=0; i<75; i++) {
            const valeur = (await fs.readFile(serveur, 'utf8')).match(regexp)?.[1];
            if (valeur) return valeur;
            await attendre(200);
        }
        throw Error('Message fictif attendu absent du journal de la console');
    }
    const ratio = async sel => lire(`(() => {
        const canal = n => {const c=n/255; return c<=0.04045 ? c/12.92 : ((c+0.055)/1.055)**2.4};
        const lum = c => c.match(/[\\d.]+/g).slice(0,3).map(Number).map(canal)
            .reduce((l,c,i)=>l + c * [0.2126,0.7152,0.0722][i],0);
        return [...document.querySelectorAll(${JSON.stringify(sel)})].map(e=>{
            const s=getComputedStyle(e);
            let fond=s.backgroundColor, p=e;
            while (fond==='rgba(0, 0, 0, 0)' && p.parentElement) {p=p.parentElement;fond=getComputedStyle(p).backgroundColor;}
            const a=lum(s.color), b=lum(fond);
            return [e.innerText.trim(),s.color,fond,Number(((Math.max(a,b)+.05)/(Math.min(a,b)+.05)).toFixed(2))];
        });
    })()`);

    if (options.has('sans-js')) {
        await connecter('agent');
        await relever('DEM-11', async () => {
            await go('/profil/demander/fonction/');
            await test('DEM-11', '!!document.querySelector("[data-cible-demande] details")');
            await serie('DEM-11','sans-javascript',[format[0],format[4]],{ajuster:()=>centrer('[data-cible-demande]')});
        });
        await relever('MAT-07', async () => {
            await connecter('admin');
            await go('/agents/qualifications/');
            await test('MAT-07', '!!document.querySelector("#operation-qualifications")');
            await serie('MAT-07','secours-sans-javascript',[format[0],format[4]],{ajuster:()=>centrer('#operation-qualifications')});
        });
        return;
    }
    if (groupe === 'compte') {
        await connecter('public');
        await relever('CON-01', async () => {
            await page('CON-01');
            await taille(320,740,'sombre');
            const cycles = [];
            for (let i=0;i<6;i++) {
                await touche('\uE004');
                cycles.push(await lire(`(() => {const e=document.activeElement,s=getComputedStyle(e); return [e.tagName,e.id,e.name,s.outlineStyle,s.outlineWidth]})()`));
            }
            noter('CON-01','Ordre Tab et style de focus, 320 sombre',cycles);
            await remplir('input[name=username]','0000000000');
            await remplir('input[name=password]','invalide-exclusivement-fictif');
            await soumettre('input[name=password]');
            await test('CON-01','!!document.querySelector("input[name=password]")');
            await serie('CON-01','connexion-refusee',autrePaire);
        });
        await relever('CON-04', async () => {
            await go('/reinitialisation/audit/lien-invalide/');
            await serie('CON-04','lien-invalide',paire);
            await page('CON-02');
            await remplir('input[name=email]','recuperation@example.test');
            await soumettre('input[name=email]');
            await test('CON-03',chemin('/email-envoye/'));
            const lien = await journalServeur(/http:\/\/localhost:18460(\/reinitialisation\/[A-Za-z0-9_=-]+\/[A-Za-z0-9-]+\/)/);
            await go(lien);
            await test('CON-04','!!document.querySelector("input[name=new_password1]")');
            await serie('CON-04','formulaire-valide',format);
            await remplir('input[name=new_password1]',mot + 'Renouvele');
            await remplir('input[name=new_password2]',mot + 'Renouvele');
            await soumettre('input[name=new_password2]');
            await test('CON-05',chemin('/terminee/'));
            noter('CON-09','Demande réelle, message remis à la console fictive, lien suivi',true);
        });
        await connecter('agent');
        await relever('PRF-07', async () => {
            await page('PRF-07');
            await test('PRF-07','!!document.querySelector(".edition-telephone")');
            await serie('PRF-07','edition',paire,{ajuster:()=>centrer('.edition-telephone')});
        });
        await relever('PRF-08', async () => {
            await page('PRF-01');
            await click('.fiche-photo > summary');
            await serie('PRF-08','avec-photo',paire,{ajuster:()=>centrer('.fiche-photo')});
            await fichier('input[type=file]','fictif.txt','fichier volontairement invalide','text/plain');
            await soumettre('.fiche-photo input[type=file]');
            await test('PRF-08','!!document.querySelector(".fiche-photo[open]")');
            await serie('PRF-08','fichier-invalide',autrePaire,{ajuster:()=>centrer('.fiche-photo')});
            await connecter('vide');
            await page('PRF-01');
            await click('.fiche-photo > summary');
            await serie('PRF-08','sans-photo',[format[3]],{ajuster:()=>centrer('.fiche-photo')});
            await connecter('agent');
        });
        await relever('PRF-11', async () => {
            await connecter('vide');
            await page('PRF-10');
            const noms = await lire("[...document.querySelectorAll('.fiche-action-compte[open] input')].map(e=>[e.name,e.type])");
            const email = noms.find(([,type])=>type==='email')[0];
            const mdp = noms.find(([,type])=>type==='password')[0];
            await remplir(`input[name=${email}]`, 'email-audit-nouveau@example.test');
            await remplir(`input[name=${mdp}]`, mot);
            await soumettre(`input[name=${mdp}]`);
            await test('PRF-11','!!document.querySelector("input[name=code]")');
            await serie('PRF-11','code-attendu',paire,{ajuster:()=>centrer('input[name=code]')});
            await remplir('input[name=code]','000000');
            await soumettre('input[name=code]');
            await serie('PRF-11','code-invalide',autrePaire,{ajuster:()=>centrer('input[name=code]')});
        });
        await relever('CON-08', async () => {
            await connecter('agent');
            await page('PRF-05');
            const btn = 'form[action*="deconnecter-toutes-sessions"] button';
            const details = 'details:has(form[action*="deconnecter-toutes-sessions"]) > summary';
            if (await existe(details)) await click(details);
            await serie('CON-08','revoquer-mes-sessions',paire,{ajuster:()=>centrer(btn)});
            noter('CON-08','Opération proposée après ouverture du panneau',true);
        });
        await relever('CON-06', async () => {
            await page('PRF-01');
            await soumettre('.dispo-logout');
            await test('CON-06',chemin('/connexion/'));
        });
        return;
    }
    if (groupe === 'navigation') {
        await connecter('agent');
        await relever('DIS-07', async () => {
            await page('DIS-01');
            await click('#btn-ajouter-dispo');
            await test('DIS-07','!document.querySelector("#modal-disponibilite").hidden');
            await serie('DIS-07','dialogue-ajout',format);
            await fermer();
            noter('DIS-07','Échap, état du dialogue et focus restitué',await lire(`[
                document.querySelector('#modal-disponibilite').hidden,document.activeElement.id
            ]`));
        });
        await relever('DIS-08', async () => {
            await page('DIS-01');
            await click('#ouvrir-copie-journee');
            await test('DIS-08','!document.querySelector("#modal-copie-journee").hidden');
            await attendre(350);
            await serie('DIS-08','dialogue-copie',paire);
        });
        await relever('DIS-01', async () => {
            for (const [vue, sel] of Object.entries({semaine:'.fc-timeGridWeek-button', mois:'.fc-dayGridMonth-button', liste:'.fc-listWeek-button'})) {
                await page('DIS-01');
                if (!await existe(sel)) continue;
                await click(sel);
                await serie('DIS-01',vue,autrePaire,{ajuster:()=>centrer('#calendrier')});
            }
        });
        await relever('AGN-03', async () => {
            await page('AGN-01');
            await click('[data-panneau-filtres] > summary');
            await serie('AGN-03','filtres-ouverts',autrePaire,{ajuster:()=>centrer('[data-panneau-filtres]')});
            await remplir(filtres,'Inexistant-Sexies-A');
            await attendreSi('location.search.includes("Inexistant-Sexies-A")');
            await attendre(400);
            await serie('AGN-03','aucun-resultat',paire);
            await fragment('AGN-03','/agents/?recherche=Inexistant-Sexies-A','X-Dispo-Resultats','data-compteur');
        });
        await relever('DEM-11', async () => {
            await page('DEM-01');
            await remplir('#type-demande','qualification');
            await test('DEM-11','!!document.querySelector("[data-cible-demande]")');
            const cellule = '[data-cible-demande]:has(select option[value=attribuer])';
            await click(cellule+' details > summary');
            await remplir(cellule+' select','attribuer');
            await serie('DEM-11','selection-depliee-et-barre-depot',format,{ajuster:()=>centrer(cellule)});
            await noter('DEM-11','Position de la barre d’envoi à 320 et sélection préparée',await lire(`[
                getComputedStyle(document.querySelector('[data-envoi-demande]')).position,
                document.querySelector('[data-elements-prepares]').innerText
            ]`));
            await remplir('[data-recherche-elements]','Introuvable-Sexies-A');
            await serie('DEM-11','element-prepare-masque',autrePaire,{ajuster:()=>centrer('[data-filtres-elements]')});
            await fragment('DEM-11','/profil/demander/qualification/','X-Dispo-Formulaire-Demande','data-operation-demande');
        });
        await relever('DEM-13', async () => {
            await go('/profil/demander/');
            await test('DEM-13','location.search.includes("mes-demandes")');
            const f = `form[action^="/profil/demandes/${config.demandes.lot}/annuler/"]`;
            const parent = `details:has(${f}) > summary`;
            if (await existe(parent)) await click(parent);
            await serie('DEM-13','annulation-proposee',paire,{ajuster:()=>centrer(f)});
        });
        await connecter('journal');
        await relever('NAV-02', async () => {
            await page('JRN-02');
            await menuCas('NAV-02','menu-journal-delegue',paire);
            noter('NAV-02','Liens autorisés',await lire("[...document.querySelectorAll('.dispo-nav a')].map(a=>a.textContent.trim())"));
        });
        await connecter('admin');
        await relever('NAV-01', async () => {
            await page('DEM-06');
            await menuCas('NAV-01','double-surlignage-demande-directe',format);
            noter('NAV-01','Liens marqués aria-current sur la route directe',await lire("[...document.querySelectorAll('.dispo-nav [aria-current=page]')].map(a=>a.textContent.trim())"));
            await fermer();
            noter('NAV-01','Échap ferme le tiroir et restitue le focus',await lire(`[document.querySelector('.dispo-menu-toggle').getAttribute('aria-expanded'),document.activeElement.className]`));
            await page('PRF-01');
            await menuCas('NAV-01','menu-complet',paire);
        });
        await relever('JRN-03', async () => {
            await page('JRN-01');
            await serie('JRN-03','tableau-et-defilement',paire,{ajuster:async largeur=>{
                await centrer('.journal-table thead');
                await ev(`document.querySelector('.profil-table-wrapper').scrollLeft=${largeur<800?480:0};true`);
            }});
            await remplir(filtres,'Aucun-Evenement-Audit-26');
            await test('JRN-03',contient('Aucun événement ne correspond'));
            await serie('JRN-03','aucun-evenement',autrePaire);
            await fragment('JRN-03','/journal/?recherche=Inexistant','X-Dispo-Resultats','data-compteur');
        });
        return;
    }
    if (groupe === 'gestion') {
        await connecter('admin');
        await relever('AGN-08', async () => {
            await page('AGN-08');
            const f = await lire("[...document.querySelectorAll('form')].find(f=>f.querySelector('[name=matricule]')).getAttribute('action')||''");
            if (f && !f.includes('ajouter')) throw Error('Formulaire de création inattendu');
            await remplir('input[name=matricule]','00702');
            await ev("document.querySelector('input[name=matricule]').form.noValidate=true;true");
            await soumettre('input[name=matricule]');
            await test('AGN-08','!!document.querySelector(".erreur")');
            await serie('AGN-08','validation-en-erreur',autrePaire);
        });
        await relever('AGN-14', async () => {
            await page('AGN-09');
            const nom = 'form.fiche-edition input[name=nom]';
            await remplir(nom,'Archipel-des-Lucioles du Centre Fictif');
            await soumettre(nom);
            await test('AGN-14','!!document.querySelector("input[name=confirmation_lot]")');
            await serie('AGN-14','identite-apercu',paire,{ajuster:()=>centrer('input[name=confirmation]')});
            await page('AGN-10');
            const fonction = '#panneau-fonctions form input[type=checkbox]:not(:checked):not(:disabled)';
            await click(fonction);
            await soumettre('#panneau-fonctions form button[type=submit]');
            await test('AGN-14','!!document.querySelector("input[name=confirmation_lot]")');
            await serie('AGN-14','fonctions-apercu',paire,{ajuster:()=>centrer('input[name=confirmation]')});
            await page('AGN-11');
            const qual = '#panneau-qualifications form input[type=checkbox]:not(:checked):not(:disabled)';
            await click(qual);
            await soumettre('#panneau-qualifications form button[type=submit]');
            await test('AGN-14','!!document.querySelector("input[name=confirmation_lot]")');
            await serie('AGN-14','qualifications-apercu',autrePaire,{ajuster:()=>centrer('input[name=confirmation]')});
        });
        await relever('AGN-15', async () => {
            const fiche = route('/agents/{agent}/modifier/?rubrique=compte-securite#compte-securite');
            for (const [etat, sel] of Object.entries({
                statut:'form[action*="/securite/statut/"]', sessions:'form[action*="/securite/sessions/"]',
                courriel:'form[action*="/reinitialiser/"]',
            })) {
                await go(fiche);
                await soumettre(sel);
                await test('AGN-15',present('form[action*="/habilitation/confirmer/"]'));
                await serie('AGN-15',etat,paire);
            }
        });
        await relever('HAB-11', async () => {
            await page('HAB-03');
            await click(`[data-ouvrir-profil][href^="/habilitation/${config.refs.profil}/"]`);
            await test('HAB-11','!!document.querySelector("dialog[data-panneau-profil][open]")');
            await serie('HAB-11','panneau-ouvert',format);
            await fermer();
            noter('HAB-11','Échap, état du dialogue et focus restitué',await lire(`[
                document.querySelector('dialog[data-panneau-profil]').open,document.activeElement.textContent.trim().slice(0,100)
            ]`));
        });
        await relever('HAB-12', async () => {
            await page('HAB-03');
            await click('[data-ajouter]');
            await test('HAB-12','!!document.querySelector("[data-creation]")');
            await serie('HAB-12','nouveau-profil-dans-la-grille',autrePaire,{ajuster:()=>centrer('[data-creation]')});
        });
        await relever('HAB-10', async () => {
            await page('HAB-04');
            await remplir('input[name=nom]','Profil fictif de démonstration de la confirmation');
            await click('input[name=droits][value="planning.consulter_agents"]');
            await soumettre('input[name=nom]');
            await test('HAB-10',present('form[action*="/habilitation/confirmer/"]'));
            await serie('HAB-10','apercu-creation-profil',format);
            const confirmation = 'form[action*="/habilitation/confirmer/"]';
            const action = await ev(`${selecteur(confirmation)}?.action || ''`);
            if (action) noter('HAB-10','Confirmation affichée après la préparation',true);
        });
        await relever('HAB-13', async () => {
            await page('HAB-04');
            await ev(`(() => {
                const f=document.querySelector('form:has(input[name=nom])');
                f.action='/habilitation/confirmer/19854b19-f7bd-4bfc-a646-c5c437d3cfe0/'; f.submit(); return true;
            })()`);
            await test('HAB-13',chemin('/habilitation/confirmer/'));
            await serie('HAB-13','confirmation-introuvable',paire);
        });
        await relever('HAB-15', async () => {
            await page('HAB-02');
            const c = 'tbody input[data-cle][data-present="0"]';
            await click(c);
            await remplir(filtres,'Inexistant-Sexies-A');
            await test('HAB-15',contient('masquée'));
            const toc = '[data-masquees] > summary';
            if (await existe(toc)) await click(toc);
            await serie('HAB-15','operations-masquees',paire,{ajuster:()=>centrer('.barre-lot-qualifications')});
            await fragment('HAB-15','/habilitation/matrice/individuelles/?recherche=Inexistant','X-Dispo-Resultats','data-compteur');
            noter('HAB-15','Stockage local de lot et position dans la matrice',await lire(`[
                Object.keys(localStorage),Object.keys(sessionStorage).map(k=>k.replace(/dispo\.c3\.[^.]+\./,'dispo.c3.<compte>.')),
                !!document.querySelector('[draggable=true]')
            ]`));
        });
        await relever('CSV-02', async () => {
            const csv = 'matricule;nom;prenom;grade;email\n00998;Fixture;Cerise;SAP1;cerise-audit@example.test\n';
            for (const [etat, contenu] of [['erreurs','champ-incorrect;doublon\na;b\n'],['apercu',csv]]) {
                await page('CSV-01');
                await fichier('input[type=file]','audit-fictif.csv',contenu,'text/csv');
                await soumettre('input[type=file]');
                await attendre(200);
                await serie('CSV-02',etat,etat==='apercu'?format:paire,{plein:true});
            }
            await test('CSV-02','!!document.querySelector("#annuler-import")');
            await soumettre('#annuler-import');
            await test('CSV-03',chemin('/agents/importer/'));
            await serie('CSV-03','import-annule',paire);
            await fichier('input[type=file]','audit-fictif.csv',csv,'text/csv');
            await soumettre('input[type=file]');
            const confirm = 'form[action*="/agents/importer/confirmer/"]';
            const coche = confirm+' input[type=checkbox]';
            await click(coche);
            await soumettre(confirm);
            await test('CSV-03',contient('Import termine avec succes'));
            await serie('CSV-03','bilan-definitif',autrePaire);
            const formats = await lireAsync(`Promise.all(['consultation','reimport'].map(mode=>fetch('/agents/exporter/telecharger/?mode='+mode).then(r=>[mode,r.status,r.headers.get('Content-Type'),!!r.headers.get('content-disposition')])))`);
            noter('CSV-05','Téléchargement des deux formats, sans enregistrer le contenu',formats);
        });
        return;
    }
    if (groupe === 'matrices') {
        await connecter('lecteur');
        await relever('MAT-03', async () => {
            await page('MAT-03');
            await test('MAT-03',contient('Accès interdit'));
            await serie('MAT-03','acces-consultation-seule-refuse',paire);
            await connecter('delegue');
            await page('MAT-03');
            await test('MAT-03','!!document.querySelector("#resultats-matrice")');
            await serie('MAT-03','delegation-partielle',autrePaire);
        });
        await connecter('admin');
        await relever('MAT-04', async () => {
            await page('MAT-01');
            const date = 'td[data-modifier=oui] [data-dates]:not([hidden])';
            await click(date);
            await test('MAT-04','document.querySelector("#dates-cellule").open');
            await serie('MAT-04','dialogue-dates',format);
            await fermer();
            noter('MAT-04','Échap et focus après fermeture',await lire("[document.querySelector('#dates-cellule').open,document.activeElement.className]"));
        });
        await relever('MAT-07', async () => {
            await page('MAT-01');
            const cellule = 'td[data-attribuee=non] [data-basculer]:not([hidden])';
            await click(cellule);
            await remplir(filtres,'Inexistant-Sexies-A');
            await test('MAT-07',contient('masquée'));
            await serie('MAT-07','lot-masque-par-filtre',autrePaire,{ajuster:()=>centrer('#barre-lot')});
            await fragment('MAT-07','/agents/qualifications/?recherche=Inexistant','X-Dispo-Resultats','data-compteur');
            await remplir(filtres,'');
            await attendre(550);
            await serie('MAT-07','matrice-decalee-horizontalement',paire,{ajuster:async largeur=>{
                await centrer('.conteneur-matrice');
                await ev(`document.querySelector('.conteneur-matrice').scrollLeft=${largeur<800?480:0};true`);
            }});
            noter('MAT-07','Absence de poignées de réorganisation sur la matrice',await ev('document.querySelectorAll("[draggable=true]").length === 0'));
        });
        await relever('MAT-05', async () => {
            await page('MAT-01');
            if (await existe('#effacer-lot:not([disabled])')) await click('#effacer-lot');
            await click('td[data-attribuee=non] [data-basculer]:not([hidden])');
            await soumettre('#envoyer-lot');
            await test('MAT-05','!!document.querySelector("#confirmer-apercu-qualifications")');
            await serie('MAT-05','apercu-qualification',format,{plein:true});
            await soumettre('button[form=reprendre-apercu-qualifications]');
            await test('MAT-05','!document.querySelector("#envoyer-lot").disabled');
            await serie('MAT-05','reprise-lot',autrePaire,{ajuster:()=>centrer('#barre-lot')});
        });
        await relever('MAT-06', async () => {
            await page('MAT-02');
            const libelle = 'Coordination des exercices interéquipes et de la logistique';
            const cible = await lire(`[...document.querySelectorAll('td[data-attribuee=non]')]
                .find(e=>e.dataset.libelle.includes(${JSON.stringify(libelle)}))?.querySelector('[data-basculer]')?.outerHTML||''`);
            if (!cible) throw Error('Cellule liée à un profil absente');
            await ev(`[...document.querySelectorAll('td[data-attribuee=non]')]
                .find(e=>e.dataset.libelle.includes(${JSON.stringify(libelle)})).querySelector('[data-basculer]').click(); true`);
            await soumettre('#envoyer-lot');
            await test('MAT-06','!!document.querySelector("#confirmer-apercu-qualifications")');
            await serie('MAT-06','apercu-fonctions',format,{plein:true});
            await test('MAT-08','!!document.querySelector("input[name=toutes]")');
            await click('input[name=toutes]');
            await soumettre('.habilitations-proposees button');
            await test('MAT-08',present('form[action*="/habilitation/confirmer/"]'));
            await serie('MAT-08','apercu-fonctions-et-profils',paire,{plein:true});
        });
        return;
    }
    if (groupe === 'decision') {
        await connecter('delegue');
        await relever('DEM-12', async () => {
            await page('DEM-05');
            await serie('DEM-12','file-deleguee',paire);
            await remplir(filtres,'Inexistant-Sexies-A');
            await test('DEM-12','location.search.includes("Inexistant")');
            await serie('DEM-12','file-vide',autrePaire);
            await fragment('DEM-12','/agents/demandes/?agent=Inexistant','X-Dispo-Resultats','data-compteur');
        });
        await connecter('admin');
        await relever('DEM-10', async () => {
            await page('DEM-06');
            const select = '[data-decision-element]';
            const motif = '[data-motif-element]';
            const aller = '[data-preparer-decision]';
            const contrastes = {};
            for (const [, , theme] of format.slice(0,2)) {
                await taille(1440,900,theme);
                contrastes[theme] = await ratio('[data-decider-tout]');
            }
            noter('DEM-06','Contrastes des actions collectives',contrastes);
            await click('[data-decider-tout=accepte]');
            await remplir(select,'refuse');
            await remplir(motif,'Motif fictif conservé à la correction');
            await serie('DEM-10','choix-mixte-et-motif',autrePaire,{ajuster:()=>centrer('[data-ligne-decision]')});
            await soumettre(aller);
            await test('DEM-10','!!document.querySelector("[data-previsualisation-decision]") || !!document.querySelector("button[value=corriger]")');
            await serie('DEM-10','apercu-decision-mixte',format,{plein:true});
            await soumettre('button[value=corriger]');
            await test('DEM-10',`document.querySelector(${JSON.stringify(motif)}).value.includes('Motif fictif')`);
            await serie('DEM-10','correction-motif-conserve',autrePaire,{ajuster:()=>centrer(motif)});
        });
        return;
    }
    if (groupe === 'reprises') {
        await connecter('agent');
        await relever('ERR-04', async () => {
            await page('PRF-07');
            await ev(`(() => {
                const f=document.querySelector('form.edition-telephone');
                f.querySelector('[name=csrfmiddlewaretoken]').remove(); f.submit(); return true;
            })()`);
            await test('ERR-04',contient('Formulaire à rouvrir'));
            await serie('ERR-04','formulaire-a-rouvrir',format);
        });
        await relever('CON-08', async () => {
            await connecter('agent-14');
            await page('PRF-05');
            await soumettre('form[action*="deconnecter-toutes-sessions"]');
            await test('CON-08',chemin('/connexion/'));
            await serie('CON-08','apres-revocation',paire);
        });
        await connecter('admin');
        await relever('AGN-15', async () => {
            const fiche = route('/agents/{agent}/modifier/?rubrique=compte-securite#compte-securite');
            for (const [etat, sel] of Object.entries({
                statut:'form[action*="/securite/statut/"]', sessions:'form[action*="/securite/sessions/"]',
                courriel:'form[action*="/reinitialiser/"]',
            })) {
                await go(fiche);
                await soumettre(sel);
                await test('AGN-15',present('form[action*="/habilitation/confirmer/"]'));
                await serie('AGN-15',etat,paire);
            }
        });
        await relever('HAB-10', async () => {
            await page('HAB-04');
            await remplir('input[name=nom]','Profil fictif de démonstration de la confirmation');
            await click('input[name=droits][value="planning.consulter_agents"]');
            await soumettre('input[name=nom]');
            await test('HAB-10',present('form[action*="/habilitation/confirmer/"]'));
            await serie('HAB-10','apercu-creation-profil',format);
        });
        await relever('MAT-08', async () => {
            await page('MAT-02');
            await ev(`[...document.querySelectorAll('td[data-attribuee=non]')]
                .find(e=>e.dataset.libelle.includes('Coordination des exercices interéquipes et de la logistique')).querySelector('[data-basculer]').click(); true`);
            await soumettre('#envoyer-lot');
            await test('MAT-08',present('input[name=toutes]'));
            await click('input[name=toutes]');
            await soumettre('.habilitations-proposees button');
            await test('MAT-08',present('form[action*="/habilitation/confirmer/"]'));
            await serie('MAT-08','apercu-fonctions-et-profils',paire,{plein:true});
        });
        return;
    }
    if (groupe === 'approfondissement') {
        await connecter('agent-16');
        await relever('PRF-12', async () => {
            await page('PRF-10');
            const email = 'email-audit-' + Date.now() + '@example.test';
            await remplir('.fiche-action-compte[open] input[type=email]',email);
            await remplir('.fiche-action-compte[open] input[type=password]',mot);
            await soumettre('.fiche-action-compte[open] input[type=password]');
            await test('PRF-12',present('input[name=code]'));
            const recherche = `from email import policy
from email.parser import BytesParser
from pathlib import Path
import re, sys
dossier = Path("/data/courriels-verification-locaux")
for fichier in sorted(dossier.glob("*.log"), key=lambda f: f.stat().st_mtime_ns, reverse=True):
    avec_enveloppe = fichier.read_bytes().split(b"-------------------------------------------------------------------------------")
    for brut in reversed(avec_enveloppe):
        message = BytesParser(policy=policy.default).parsebytes(brut.strip())
        if sys.argv[1] in (message.get("To") or ""):
            texte = message.get_body(preferencelist=("plain",)).get_content()
            code = re.search(r"(?m)^[^\\n]+ : ([A-Za-z0-9_-]{43})\\s*$", texte)
            if code:
                print(code[1])
                raise SystemExit(0)
raise SystemExit(1)`;
            const code = execFileSync('docker',['exec','dispo-sexies-a-audit','python','-c',recherche,email],{encoding:'utf8'}).trim();
            await remplir('input[name=code]',code);
            await soumettre('input[name=code]');
            await attendre(200);
            if (!await ev(contient('Adresse e-mail modifiée'))) {
                noter('PRF-12','Retour du formulaire après le POST',await lire("[...document.querySelectorAll('.errorlist,.profil-message')].map(e=>e.innerText)"));
                throw Error('Vérification finale non confirmée par l’interface');
            }
            await serie('PRF-12','adresse-verifiee',format);
            noter('PRF-12','La page invite à ouvrir une nouvelle session',true);
        });
        await connecter('agent');
        await relever('DEM-11', async () => {
            await go('/profil/demander/qualification/');
            const items = await lire(`[...document.querySelectorAll('[data-cible-demande]:has(select option[value=attribuer])')]
                .slice(0,2).map(e => e.dataset.nom)`);
            const cibles = items.map(nom => '[data-cible-demande][data-nom='+JSON.stringify(nom)+']');
            for (const cible of cibles) {
                await click(cible+' details > summary');
                await remplir(cible+' select','attribuer');
            }
            await test('DEM-11',present('.demande-envoi-fixe'));
            await serie('DEM-11','deux-elements-et-barre-fixe',format,{ajuster:()=>centrer(cibles[0])});
            noter('DEM-11','Position de barre avec deux éléments à 320',await ev("getComputedStyle(document.querySelector('[data-envoi-demande]')).position"));
        });
        await relever('NAV-01', async () => {
            await page('PRF-01');
            await taille(390,844,'clair');
            const [x,y] = await lire(`(() => {const r=document.querySelector('.dispo-menu-toggle').getBoundingClientRect();return [Math.floor(r.x+r.width/2),Math.floor(r.y+r.height/2)]})()`);
            await bidi('input.performActions',{context:contexte(),actions:[{id:'doigt',type:'pointer',parameters:{pointerType:'touch'},actions:[
                {type:'pointerMove',x,y},{type:'pointerDown',button:0},{type:'pointerUp',button:0}
            ]}]});
            await test('NAV-01',menuOuvert);
            noter('NAV-01','Ouverture du tiroir via un toucher synthétique à 390',true);
        });
        await relever('PRF-01', async () => {
            await page('PRF-01');
            const mesures = {};
            for (const theme of ['clair','sombre']) {
                await taille(320,740,theme);
                mesures[theme] = (await ratio('#panneau-identite a[href^="mailto:"],#panneau-identite a[href^="tel:"]')).slice(0,4)
                    .map(([,texte,fond,valeur])=>[texte,fond,valeur]);
            }
            noter('PRF-01','Contrastes des coordonnées dans le panneau actif à 320',mesures);
        });
    }
    if (groupe === 'etats') {
        await connecter('agent');
        await relever('PRF-03', async () => {
            await page('PRF-03');
            await ev("[...document.querySelectorAll('#panneau-qualifications .fiche-groupe > summary')].forEach(e=>e.click());true");
            await serie('PRF-03','categories-et-validites-depliees',format,{ajuster:()=>centrer('.fiche-qualification')});
            noter('PRF-03','États textuels des qualifications du profil fictif',
                await lire("[...document.querySelectorAll('.fiche-etat-qualification')].map(e=>e.textContent.trim())"));
        });
        await connecter('delegue');
        await relever('PRF-04', async () => {
            await page('PRF-04');
            await ev("[...document.querySelectorAll('#panneau-responsabilites details > summary')].slice(0,3).forEach(e=>e.click());true");
            await serie('PRF-04','responsabilites-depliees',paire,{ajuster:()=>centrer('#panneau-responsabilites')});
        });
        await connecter('admin');
        await relever('AGN-17', async () => {
            await page('AGN-17');
            await ev("[...document.querySelectorAll('#panneau-habilitations details > summary')].slice(0,2).forEach(e=>e.click());true");
            await serie('AGN-17','provenance-depliee',format,{ajuster:()=>centrer('#panneau-habilitations details')});
        });
        return;
    }
    if (groupe === 'concurrence') {
        await connecter('admin');
        await relever('DEM-10', async () => {
            await page('DEM-07');
            await remplir('[data-decision-element]','accepte');
            await soumettre('[data-preparer-decision]');
            const sel = 'main form:has(button[value=confirmer])';
            await test('DEM-10',present(sel));
            const issue = await lireAsync(`(() => {
                const f=${selecteur(sel)}, champs=new FormData(f);
                champs.set('action','confirmer');
                return fetch(f.getAttribute('action'),{method:'POST',body:champs,redirect:'manual'}).then(async r=>({
                    status:r.status, redirect:r.type==='opaqueredirect',
                    erreur:r.type==='opaqueredirect' ? '' : (new DOMParser().parseFromString(await r.text(),'text/html').querySelector('.errorlist,.profil-message')?.innerText || '')
                }));
            })()`);
            noter('DEM-10','Réponse de la première validation fictive',issue);
            if (!issue.redirect) throw Error('Écriture de la décision fictive non confirmée');
            await soumettre('button[value=confirmer]');
            await test('DEM-10',contient('Cette demande a déjà été traitée.'));
            await serie('DEM-10','confirmation-deja-traitee',autrePaire);
        });
        return;
    }
    if (groupe === 'validation') {
        await connecter('admin');
        await relever('JRN-03', async () => {
            await go('/journal/?categorie=fonctions');
            const detail = '.journal-table details > summary';
            if (!await existe(detail)) await go('/journal/');
            await click(detail);
            await serie('JRN-03','detail-evenement',paire,{ajuster:async largeur=>{
                await centrer(detail);
                if (largeur < 800) await ev("document.querySelector('.profil-table-wrapper').scrollLeft=220;true");
            }});
            await page('JRN-01');
            await go('/journal/?page=2');
            await test('JRN-03','!!document.querySelector(".journal-table tbody tr")');
            await serie('JRN-03','journal-page-deux',[format[3]],{ajuster:()=>centrer('.journal-table')});
        });
        await connecter('agent');
        await relever('DEM-13', async () => {
            await page('DEM-01');
            const f = `form[action^="/profil/demandes/${config.demandes.qualifications}/annuler/"]`;
            await click(`details.profil-demande:has(${f}) > summary`);
            await click(`details.fiche-groupe:has(${f}) > summary`);
            await serie('DEM-13','confirmation-annulation-depliee',paire,{ajuster:()=>centrer(f)});
            await soumettre(f+' button');
            await test('DEM-13',contient('Demande annulée.'));
            await serie('DEM-13','annulation-confirmee',autrePaire);
        });
        return;
    }
    if (groupe === 'incidents') {
        await connecter('public');
        for (const [id, statut] of [['ERR-05',500],['ERR-06',503]]) {
            await relever(id, async () => {
                const url = '/__audit_sexies_a__/' + statut + '/';
                await go(url);
                const resultat = await lireAsync(`fetch(${JSON.stringify(url)}).then(r=>[r.status, r.headers.get('Retry-After')])`);
                if (resultat[0] !== statut) throw Error('Statut HTTP d’incident inattendu');
                noter(id,'Déclenchement contrôlé, HTTP et Retry-After',resultat);
                await serie(id, 'incident-controle', format);
            });
        }
        return;
    }
    if (groupe === 'bandeau') {
        await connecter('admin');
        await relever('NAV-03', async () => {
            await page('PRF-01');
            await test('NAV-03',present('.dispo-bandeau-preproduction, .dispo-preproduction, [class*="preproduction"]'));
            await serie('NAV-03','preproduction',format);
        });
        return;
    }
    if (groupe === 'groupes-django') {
        await connecter('tech',true);
        await relever('DJA-34', async () => {
            await page('DJA-10');
            const nom = 'Audit · Groupe technique hors catalogue';
            await remplir('#id_name',nom);
            await soumettre('input[name=_save]');
            await test('DJA-34',contient(nom));
            const cible = await lire(`[...document.querySelectorAll('#result_list a')].find(e=>e.textContent===${JSON.stringify(nom)}).pathname`);
            await go(cible);
            await test('DJA-34',present('#group_form input[name=_save]'));
            await serie('DJA-34','edition-groupe-ordinaire',format);
            const effacer = await ev("document.querySelector('a.deletelink').pathname");
            await go(effacer);
            await test('DJA-35',present('form input[name=post]'));
            await serie('DJA-35','suppression-proposee',format);
        });
        await relever('DJA-36', async () => {
            await page('DJA-09');
            const cible = await lire(`[...document.querySelectorAll('#result_list a')].find(e=>e.textContent==='Administrateurs Dispo').pathname`);
            await go(cible.replace('/change/','/delete/'));
            await test('DJA-36',contient('Accès interdit'));
            await serie('DJA-36','suppression-refusee',paire);
        });
        return;
    }
    if (groupe === 'django') {
        await connecter('tech',true);
        await relever('DJA-11', async () => {
            await go('/admin/auth/group/');
            const nom = 'Audit · Gestion des qualifications';
            await ev(`[...document.querySelectorAll('#result_list a')].find(x=>x.textContent.includes(${JSON.stringify(nom)})).click();true`);
            await test('DJA-11','location.pathname.endsWith("/change/")');
            await serie('DJA-11','profil-managed-en-lecture',paire);
        });
        await relever('DJA-16', async () => {
            await page('DJA-02');
            await soumettre('#logout-form');
            await attendre(150);
            await serie('DJA-16','deconnexion-technique',paire);
        });
        await relever('DJA-17', async () => {
            await connecter('tech',true);
            const services = await lireAsync(`Promise.all(['/admin/jsi18n/','/admin/autocomplete/'].map(url=>fetch(url).then(r=>[url,r.status,r.headers.get('content-type')])))`);
            noter('DJA-17','Services techniques de traduction et autocomplétion sans cible',services);
        });
    }
}
