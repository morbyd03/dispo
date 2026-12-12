const minuteMs = 60_000;
const uuid = /^[0-9a-f]{8}-[0-9a-f]{4}-4[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$/;
const decimal = /^[1-9][0-9]{0,18}$/;
const instantUtc = /^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(\.\d{6})?\+00:00$/;

export const cleFragment = ({source, jour, debut, fin, statut}) => JSON.stringify([source, jour, debut, fin, statut]);
export const afficherHeure = minute => [Math.floor(minute / 60), minute % 60].map(n => String(n).padStart(2, "0")).join(":");

export function comparerInstantsUtc(a, b) {
    const normaliser = instant => {
        const valeur = instant.slice(0, -6);
        return valeur.length === 19 ? valeur + ".000000" : valeur;
    };
    const premier = normaliser(a), second = normaliser(b);
    return premier < second ? -1 : premier > second ? 1 : 0;
}

export const estInstant = valeur => typeof valeur === "string" && instantUtc.test(valeur) && Number.isFinite(Date.parse(valeur));

export function lireProjection(donnees, dates, provisoire = false) {
    if (!Array.isArray(donnees.jours) || donnees.jours.length !== dates.length) throw new Error("Semaine inattendue.");
    const jours = new Map(), fragments = new Map(), debutsMobiles = new Set();
    for (const [index, jour] of donnees.jours.entries()) {
        const {intervalle} = jour;
        if (jour.jour !== dates[index] || typeof jour.visible !== "boolean" ||
            (intervalle !== null && (!Array.isArray(intervalle) || intervalle.length !== 2 ||
                !intervalle.every(estInstant) || comparerInstantsUtc(...intervalle) >= 0)) ||
            !Array.isArray(jour.fragments) || ((!jour.visible || !intervalle) && jour.fragments.length)) {
            throw new Error("Projection inattendue.");
        }
        let borne = intervalle?.[0];
        const portions = [];
        for (const fragment of jour.fragments) {
            if (fragment.jour !== jour.jour || typeof fragment.source !== "string" ||
                !(decimal.test(fragment.source) || (provisoire && uuid.test(fragment.source))) ||
                typeof fragment.statut !== "string" || !decimal.test(fragment.statut) ||
                !estInstant(fragment.debut) || !estInstant(fragment.fin) ||
                ("debut_mobile" in fragment && (!provisoire || fragment.debut_mobile !== true ||
                    fragment.debut !== donnees.reference)) ||
                comparerInstantsUtc(fragment.debut, fragment.fin) >= 0 ||
                comparerInstantsUtc(borne, fragment.debut) > 0 ||
                comparerInstantsUtc(fragment.fin, intervalle[1]) > 0) {
                throw new Error("Fragment inattendu.");
            }
            borne = fragment.fin;
            const {source, jour: date, debut, fin, statut} = fragment;
            const cible = Object.freeze({source, jour: date, debut, fin, statut});
            portions.push(cible);
            fragments.set(cleFragment(cible), cible);
            if (fragment.debut_mobile === true) debutsMobiles.add(cleFragment(cible));
        }
        jours.set(jour.jour, {...jour, fragments: portions});
    }
    const modifies = donnees.jours_modifies ?? [];
    if (!Array.isArray(modifies) || modifies.some(jour => !jours.get(jour)?.visible)) {
        throw new Error("Jours modifiés inattendus.");
    }
    return {jours, fragments, modifies, debutsMobiles};
}

export function lireHeure(texte, fin = false) {
    const valeur = texte.replace(/\s/g, "");
    const morceaux = /^(\d{1,2})(?:[:h](\d{2})|h)?$/i.exec(valeur) ?? /^(\d{1,2})(\d{2})$/.exec(valeur);
    if (!morceaux) return null;
    const heure = Number(morceaux[1]), minute = Number(morceaux[2] ?? 0);
    if (minute >= 60 || heure > 24 || (heure === 24 && (!fin || minute !== 0))) return null;
    return heure * 60 + minute;
}

export function uuidBrouillon(source = globalThis.crypto) {
    if (typeof source.randomUUID === "function") return source.randomUUID();
    const octets = source.getRandomValues(new Uint8Array(16));
    octets[6] = (octets[6] & 15) | 64;
    octets[8] = (octets[8] & 63) | 128;
    const hex = Array.from(octets, octet => octet.toString(16).padStart(2, "0")).join("");
    return [hex.slice(0, 8), hex.slice(8, 12), hex.slice(12, 16), hex.slice(16, 20), hex.slice(20)].join("-");
}

const msDessin = valeur => Date.parse(valeur) + Number((valeur.slice(23, 26).match(/^\d{3}$/) ?? ["0"])[0]) / 1000;
const utcMinute = ms => new Date(ms).toISOString().replace(".000Z", "+00:00");

// Correspondance entre les repères civils dessinés et les minutes UTC du jour.
// Le serveur valide les heures civiles et applique seul les intentions.
export function axeCivil(jour, intervalle, fuseau) {
    const origine = Date.parse(jour + "T00:00:00Z");
    const debut = Date.parse(intervalle[0]), fin = Date.parse(intervalle[1]);
    const format = new Intl.DateTimeFormat("en", {timeZone: fuseau, timeZoneName: "longOffset"});
    function decalage(ms) {
        const libelle = format.formatToParts(ms).find(p => p.type === "timeZoneName").value;
        const parties = /^GMT([+-])(\d\d):(\d\d)(?::(\d\d))?$/.exec(libelle);
        if (!parties) return 0;
        const [, signe, heures, minutes, secondes = 0] = parties;
        return (signe === "-" ? -1 : 1) * (Number(heures) * 60 + Number(minutes) + Number(secondes) / 60);
    }

    const zones = [];
    let borne = debut, courant = decalage(debut);
    for (let sonde = Math.min(debut + 60 * minuteMs, fin - 1000); sonde > borne;) {
        const suivant = decalage(sonde);
        if (suivant !== courant) {
            let gauche = borne, droite = sonde;
            while (droite - gauche > 1000) {
                const milieu = gauche + Math.floor((droite - gauche) / 2000) * 1000;
                if (decalage(milieu) === courant) gauche = milieu;
                else droite = milieu;
            }
            zones.push({debut: borne, fin: droite, decalage: courant});
            borne = droite;
            courant = suivant;
        }
        if (sonde === fin - 1000) break;
        sonde = Math.min(sonde + 60 * minuteMs, fin - 1000);
    }
    zones.push({debut: borne, fin, decalage: courant});
    const civile = (ms, zone) => (ms - origine) / minuteMs + zone.decalage;
    const civileA = (minute, zone) => origine + (minute - zone.decalage) * minuteMs;

    function candidats(minute) {
        if (minute === 1440) return [{ms: fin, occurrence: null}];
        const instants = zones.flatMap(zone => {
            const ms = civileA(minute, zone);
            return ms >= zone.debut && ms < zone.fin ? [ms] : [];
        });
        return instants.map((ms, index) => ({ms, occurrence: instants.length > 1 ? index + 1 : null}));
    }

    function repere(ms) {
        if (ms === fin) return {minute: 1440, occurrence: null};
        const zone = zones.find(z => ms >= z.debut && ms < z.fin);
        if (!zone) return null;
        const minute = civile(ms, zone);
        const occurrences = candidats(minute);
        return {minute, occurrence: occurrences.find(c => Math.abs(c.ms - ms) < .01)?.occurrence ?? null};
    }

    function segments(fragment) {
        const resultat = [];
        for (const zone of zones) {
            const a = Math.max(zone.debut, msDessin(fragment.debut));
            const b = Math.min(zone.fin, msDessin(fragment.fin));
            if (b <= a) continue;
            const coupes = [a, b];
            for (const autre of zones) {
                if (autre === zone) continue;
                for (const instant of [autre.debut, autre.fin]) {
                    const coupe = civileA(civile(instant, autre), zone);
                    if (coupe > a && coupe < b) coupes.push(coupe);
                }
            }
            coupes.sort((x, y) => x - y);
            for (let i = 1; i < coupes.length; i++) {
                const debut = coupes[i - 1], fin = coupes[i];
                if (fin <= debut) continue;
                resultat.push({
                    gauche: civile(debut, zone), droite: civile(fin, zone),
                    occurrence: repere((debut + fin) / 2)?.occurrence,
                    debut: debut === msDessin(fragment.debut), fin: fin === msDessin(fragment.fin),
                });
            }
        }
        return resultat;
    }

    return {debut, fin, candidats, repere, segments, multiple: zones.length > 1};
}

export const borneSaisie = (minute, occurrence) => occurrence
    ? [afficherHeure(minute), occurrence] : [afficherHeure(minute)];
export const positionInstant = msDessin;

export function proposerAjout(jour, axe, reference, {heure, fragment}, insertion = false) {
    const minimum = Math.max(axe.debut, Math.ceil(Date.parse(reference) / minuteMs) * minuteMs);
    let debutAdmissible = minimum;
    if (comparerInstantsUtc(utcMinute(minimum), reference) < 0) debutAdmissible += minuteMs;
    const arrondirDebut = instant => {
        let ms = Math.ceil(Date.parse(instant) / minuteMs) * minuteMs;
        if (comparerInstantsUtc(utcMinute(ms), instant) < 0) ms += minuteMs;
        return ms;
    };
    const trous = [];
    let courant = debutAdmissible;
    for (const portion of jour.fragments) {
        const debut = Math.floor(Date.parse(portion.debut) / minuteMs) * minuteMs;
        if (debut - courant >= minuteMs) trous.push([courant, debut]);
        courant = Math.max(courant, arrondirDebut(portion.fin));
    }
    if (axe.fin - courant >= minuteMs) trous.push([courant, axe.fin]);

    let debut, limite;
    if (heure && (insertion || !fragment)) {
        debut = axe.candidats(heure.minute).find(c => c.occurrence === heure.occurrence)?.ms;
        limite = axe.fin;
        // Le choix explicite d’une minute libre s’arrête à la prochaine
        // déclaration, même si l’intervalle restant dure moins d’une minute.
        const position = debut === undefined ? null : utcMinute(debut);
        if (position && !jour.fragments.some(f => comparerInstantsUtc(f.debut, position) <= 0 &&
            comparerInstantsUtc(f.fin, position) > 0)) {
            const suivante = jour.fragments.find(f => comparerInstantsUtc(f.debut, position) > 0);
            if (suivante) limite = Math.floor(Date.parse(suivante.debut) / minuteMs) * minuteMs;
        }
    } else {
        const apres = fragment ? arrondirDebut(fragment.fin) : debutAdmissible;
        const trou = trous.find(([a]) => a >= apres) ?? trous[0];
        [debut, limite] = trou ?? [apres < axe.fin ? apres : debutAdmissible, axe.fin];
    }
    if (!(debut >= debutAdmissible && limite - debut >= minuteMs)) return null;
    const debutCivil = axe.repere(debut), finCivile = axe.repere(Math.min(debut + 120 * minuteMs, limite));
    if (!debutCivil || !finCivile) return null;
    return {
        debut: borneSaisie(Math.floor(debutCivil.minute), debutCivil.occurrence),
        fin: borneSaisie(Math.floor(finCivile.minute), finCivile.occurrence),
    };
}

export async function preparerProjection(
    configuration, contexte, intentions, interaction, signal, fetcher = fetch, operation_id = uuidBrouillon(),
) {
    const headers = {Accept: "application/json", "Content-Type": "application/json", "X-CSRFToken": configuration.csrf};
    if (interaction) headers["X-Dispo-Activite"] = "utilisateur";
    const delai = AbortSignal.timeout(30_000);
    const reponse = await fetcher(new URL(configuration.preparation, configuration.origine), {
        method: "POST", headers, mode: "same-origin", cache: "no-store", redirect: "error",
        signal: signal ? AbortSignal.any([signal, delai]) : delai,
        body: JSON.stringify({profil_id: configuration.profil, lundi: configuration.lundi, contexte, operation_id, intentions}),
    });
    if (!reponse.headers.get("Content-Type")?.toLowerCase().startsWith("application/json")) {
        throw new Error("Format de réponse inattendu.");
    }
    const donnees = await reponse.json();
    if (!reponse.ok) {
        if (typeof donnees.erreur?.code !== "string") throw new Error("Erreur serveur inattendue.");
        return {code: donnees.erreur.code, statut: reponse.status};
    }
    if (donnees.operation_id !== operation_id || typeof donnees.preuve !== "string" || !donnees.preuve ||
        !Array.isArray(donnees.jours_modifies)) {
        throw new Error("Préparation inattendue.");
    }
    return {donnees};
}

export function historiqueBrouillon(initial, restaure, projectionCourante) {
    const etats = [{intentions: [], projection: initial}];
    let index = restaure?.index ?? 0, projectionEnCours;
    for (const [position, action] of (restaure?.intentions ?? []).entries()) {
        etats.push({
            intentions: [...etats[position].intentions, action],
            projection: position + 1 === index ? projectionCourante : null,
        });
    }
    return {
        get courant() { return etats[index]; },
        get precedent() { return index > 0; },
        get suivant() { return index < etats.length - 1; },
        get attente() { return Boolean(projectionEnCours); },
        get persistance() {
            const etat = {intentions: etats.at(-1).intentions, index};
            if (projectionEnCours) etat.actionEnAttente = projectionEnCours.action;
            return etat;
        },
        voisin(pas) { return etats[index + pas]; },
        annulerProjection() {
            const requete = projectionEnCours;
            projectionEnCours = null;
            requete?.controleur.abort();
        },
        naviguer(pas) {
            this.annulerProjection();
            index = Math.max(0, Math.min(etats.length - 1, index + pas));
        },
        vider() {
            this.annulerProjection();
            index = 0;
            etats.splice(1);
        },
        async composer(action, projeter) {
            if (projectionEnCours) return;
            const requete = {action, controleur: new AbortController()};
            projectionEnCours = requete;
            const intentions = [...this.courant.intentions, action];
            try {
                const resultat = await projeter(intentions, requete.controleur.signal);
                if (projectionEnCours !== requete) return;
                if (resultat.projection) {
                    etats.splice(++index, etats.length, {intentions, projection: resultat.projection});
                }
                return resultat;
            } catch (erreur) {
                if (projectionEnCours === requete) throw erreur;
            } finally {
                if (projectionEnCours === requete) projectionEnCours = null;
            }
        },
    };
}

export function evaluerSaisieBornes(axe, instants, saisies) {
    const bornes = {}, intention = {};
    let invalide = false;
    for (const nom of ["debut", "fin"]) {
        const original = axe.repere(positionInstant(instants[nom]));
        const saisie = saisies[nom];
        const minute = saisie ? lireHeure(saisie.texte, nom === "fin") : Math.floor(original.minute);
        const candidats = minute === null ? [] : axe.candidats(minute);
        const ambigue = candidats.length > 1;
        const occurrence = saisie ? saisie.occurrence : original.occurrence;
        const conservee = minute === Math.floor(original.minute) && occurrence === original.occurrence;
        const candidat = candidats.find(c => c.occurrence === (ambigue ? occurrence : null));
        const erreur = !saisie || conservee ? "" : minute === null ? "Saisissez une heure valide."
            : !candidats.length ? "Cette heure locale n’existe pas ce jour-là."
                : !candidat && ambigue ? "Choisissez la première ou la seconde occurrence." : "";
        const instant = !saisie || conservee ? instants[nom] : candidat && utcMinute(candidat.ms);
        bornes[nom] = {minute, occurrence, ambigue, instant, erreur,
            texte: saisie?.texte ?? afficherHeure(minute)};
        if (erreur) invalide = true;
        else if (instant !== instants[nom]) intention[nom] = borneSaisie(minute, ambigue && occurrence);
    }
    const incoherente = !invalide && comparerInstantsUtc(bornes.debut.instant, bornes.fin.instant) >= 0;
    return {bornes, intention, incoherente, invalide};
}
