import assert from "node:assert/strict";
import test from "node:test";

import {
    axeCivil, evaluerSaisieBornes, historiqueBrouillon, lireHeure, lireProjection, preparerProjection, proposerAjout, uuidBrouillon,
} from "../static/planning/js/composition_hebdomadaire.mjs";

const jour = "2026-12-11";
const reference = "2026-12-10T00:00:00+00:00";
const intervalle = ["2026-12-10T23:00:00+00:00", "2026-12-11T23:00:00+00:00"];
const axe = axeCivil(jour, intervalle, "Europe/Paris");
const utc = texte => "2026-12-11T" + texte + ":00+00:00";
const portion = (debut, fin) => ({debut: utc(debut), fin: utc(fin)});
const heure = minute => ({minute, occurrence: null});
const ajout = (fragments, selection = {}, insertion = false, ref = reference) =>
    proposerAjout({fragments}, axe, ref, selection, insertion);
const plage = (debut, fin) => ({debut: [debut], fin: [fin]});

test("l’ajout d’une journée est nominal puis utilise le premier espace libre, même court", () => {
    assert.deepEqual(ajout([]), plage("00:00", "02:00"));
    const debut = {debut: intervalle[0], fin: utc("05:53")};
    const suite = portion("06:30", "08:00");
    assert.deepEqual(ajout([debut, suite]), plage("06:53", "07:30"));
    assert.deepEqual(ajout([debut, suite], {heure: heure(6 * 60 + 57)}), plage("06:57", "07:30"));
});

test("après le fragment, l’espace adjacent précède le prochain espace et le repli avant celui-ci", () => {
    const debut = portion("02:00", "03:00");
    const suite = portion("03:00", "06:00");
    assert.deepEqual(ajout([debut], {fragment: debut}), plage("04:00", "06:00"));
    assert.deepEqual(ajout([debut, suite], {fragment: debut}), plage("07:00", "09:00"));
    const soir = {debut: utc("06:00"), fin: intervalle[1]};
    assert.deepEqual(ajout([debut, suite, soir], {fragment: soir}), plage("00:00", "02:00"));
});

test("journée pleine et insertion exacte avec repli à minuit ou réduction en fin de jour", () => {
    const debut = {debut: intervalle[0], fin: utc("06:00")};
    const fin = {debut: debut.fin, fin: intervalle[1]};
    assert.deepEqual(ajout([debut, fin]), plage("00:00", "02:00"));
    assert.deepEqual(ajout([debut, fin], {fragment: debut}), plage("07:00", "09:00"));
    assert.deepEqual(ajout([debut, fin], {fragment: fin}), plage("00:00", "02:00"));
    assert.deepEqual(ajout([debut, fin], {fragment: fin, heure: heure(1433)}, true), plage("23:53", "24:00"));
});

test("une heure cliquée dans un espace inférieur à une minute reste sans insertion possible", () => {
    const fragment = {debut: "2026-12-11T05:53:00.123456+00:00", fin: utc("06:00")};
    assert.equal(ajout([fragment], {heure: heure(413)}, true), null);
});

test("première minute future admissible et refus des clics passés à la microseconde", () => {
    const maintenant = "2026-12-11T05:53:00.000001+00:00";
    assert.deepEqual(ajout([], {}, false, maintenant), plage("06:54", "08:54"));
    assert.equal(ajout([], {heure: heure(413)}, true, maintenant), null);
    assert.equal(ajout([], {}, false, intervalle[1]), null);
});

test("saisie directe souple et précision stricte", () => {
    for (const texte of ["6:53", "06:53", "653", "0653", "6h53", " 6 h 53 "]) assert.equal(lireHeure(texte), 413);
    for (const texte of ["6", "6h", "06:00"]) assert.equal(lireHeure(texte), 360);
    for (const texte of ["24:00", "06:60", "6:3", "", "7.0", "24h01"]) assert.equal(lireHeure(texte), null);
    assert.equal(lireHeure("24:00", true), 1440);
});

test("DST représente le saut et les deux occurrences sans perdre la durée réelle", () => {
    const printemps = axeCivil("2027-03-28", ["2027-03-27T23:00:00+00:00", "2027-03-28T22:00:00+00:00"], "Europe/Paris");
    assert.deepEqual(printemps.candidats(150), []);
    assert.deepEqual(proposerAjout({fragments: []}, printemps, reference, {heure: heure(90)}, true), plage("01:30", "04:30"));
    const automne = axeCivil("2027-10-31", ["2027-10-30T22:00:00+00:00", "2027-10-31T23:00:00+00:00"], "Europe/Paris");
    const [premiere, seconde] = automne.candidats(150);
    assert.equal(seconde.ms - premiere.ms, 3600000);
    assert.deepEqual(automne.repere(seconde.ms), {minute: 150, occurrence: 2});
    const debut = "2027-10-31T00:30:00.123456+00:00", fin = "2027-10-31T01:30:00.654321+00:00";
    const morceaux = automne.segments({debut, fin});
    assert.deepEqual(morceaux.map(p => p.occurrence), [1, 2]);
    assert.ok(morceaux[0].gauche > 150);
    assert.ok(morceaux[1].droite > 150);
    assert.deepEqual(proposerAjout({fragments: []}, automne, reference, {heure: {...heure(150), occurrence: 2}}, true),
        {debut: ["02:30", 2], fin: ["04:30"]});
});

test("envoi du contrat à l’identique et signal d’activité uniquement à la demande", async () => {
    const source = "9007199254740993";
    const fragment = {source, jour, statut: "3", debut: "2026-12-11T05:30:00.123456+00:00", fin: utc("06:00")};
    const intentions = [{type: "modifier", id: uuidBrouillon(), cible: fragment, fin: ["07:30"]}];
    const jours = [{jour, intervalle, visible: true, fragments: [fragment]}];
    for (const humaine of [false, true]) {
        const configuration = {preparation: "/preparer/", origine: "https://dispo.invalid", profil: source, lundi: "2026-12-07", csrf: "jeton"};
        const {donnees} = await preparerProjection(configuration, "contexte", intentions, humaine, undefined, (url, options) => {
            const corps = JSON.parse(options.body);
            assert.equal(url.pathname, "/preparer/");
            assert.equal(options.headers["X-CSRFToken"], "jeton");
            assert.equal(options.headers["X-Dispo-Activite"], humaine ? "utilisateur" : undefined);
            assert.deepEqual(corps.intentions, intentions);
            assert.equal(corps.profil_id, source);
            return Response.json({operation_id: corps.operation_id, preuve: "preuve", jours, jours_modifies: [jour]});
        });
        assert.deepEqual(lireProjection(donnees, [jour], true).jours.get(jour), jours[0]);
    }
    assert.throws(() => lireProjection({jours: [{...jours[0], visible: false}]}, [jour]), /Projection inattendue/);
});

test("UUID de secours version 4 à partir de getRandomValues", () => {
    let sourceAppelee = false;
    assert.equal(uuidBrouillon({getRandomValues(octets) {
        sourceAppelee = true;
        return octets.fill(255);
    }}), "ffffffff-ffff-4fff-bfff-ffffffffffff");
    assert.ok(sourceAppelee);
});

test("composition successive, annulation et rétablissement puis nouvelle branche", async () => {
    const brouillon = historiqueBrouillon("base");
    const projeter = async intentions => ({projection: intentions.join(" ")});
    await brouillon.composer("a", projeter);
    await brouillon.composer("b", projeter);
    assert.equal(brouillon.courant.projection, "a b");
    brouillon.naviguer(-1);
    assert.equal(brouillon.courant.projection, "a");
    brouillon.naviguer(1);
    assert.equal(brouillon.courant.projection, "a b");
    brouillon.naviguer(-1);
    await brouillon.composer("c", projeter);
    assert.deepEqual(brouillon.courant.intentions, ["a", "c"]);
    assert.equal(brouillon.suivant, false);
});

test("une réponse obsolète est ignorée même si le transport répond après l’annulation", async () => {
    const brouillon = historiqueBrouillon("base");
    let ancienne, signal;
    const enCours = brouillon.composer("obsolète", (_, requete) => new Promise(ok => {
        ancienne = ok;
        signal = requete;
    }));
    assert.equal(brouillon.attente, true);
    brouillon.annulerProjection();
    assert.equal(signal.aborted, true);
    await brouillon.composer("courante", async () => ({projection: "projection récente"}));
    ancienne({projection: "projection ancienne"});
    await enCours;
    assert.equal(brouillon.courant.projection, "projection récente");
    assert.deepEqual(brouillon.courant.intentions, ["courante"]);
    await brouillon.composer("refus", async () => ({code: "fragment_passe"}));
    assert.deepEqual(brouillon.courant.intentions, ["courante"]);
});

const champ = (texte, occurrence = null) => ({texte, occurrence});
const borneInitiale = {debut: "2026-12-11T04:00:00.123456+00:00", fin: "2026-12-11T09:30:00.654321+00:00"};

test("la saisie peut déplacer les deux bornes dans l’ordre choisi", () => {
    for (const [nom, temporaire, complete, attendue] of [
        ["debut", "1400", {debut: champ("1400"), fin: champ("18h00")}, plage("14:00", "18:00")],
        ["fin", "03:00", {debut: champ("0137"), fin: champ("03:00")}, plage("01:37", "03:00")],
    ]) {
        const evaluation = evaluerSaisieBornes(axe, borneInitiale, {[nom]: champ(temporaire)});
        assert.equal(evaluation.incoherente, true);
        assert.equal(evaluation.bornes[nom].texte, temporaire);
        const corrigee = evaluerSaisieBornes(axe, borneInitiale, complete);
        assert.equal(corrigee.incoherente, false);
        assert.equal(corrigee.invalide, false);
        assert.deepEqual(corrigee.intention, attendue);
    }
});

test("l’égalité se mesure sur les instants exacts et une borne intacte conserve ses fractions", () => {
    const evaluation = evaluerSaisieBornes(axe, borneInitiale, {debut: champ("10:30")});
    assert.equal(evaluation.incoherente, false, "la fin est à dix heures trente et une fraction de seconde");
    assert.equal(evaluation.bornes.fin.instant, borneInitiale.fin);
    assert.deepEqual(evaluation.intention, {debut: ["10:30"]});
    const egales = evaluerSaisieBornes(axe, borneInitiale, {debut: champ("10:31"), fin: champ("10:31")});
    assert.equal(egales.incoherente, true);
    assert.deepEqual(evaluerSaisieBornes(axe, borneInitiale, {fin: champ("1030")}).intention, {});
});

test("une heure inexistante ou ambiguë garde sa saisie locale, et l’ordre tient compte de l’occurrence", () => {
    const printemps = axeCivil("2027-03-28", ["2027-03-27T23:00:00+00:00", "2027-03-28T22:00:00+00:00"], "Europe/Paris");
    const impossible = evaluerSaisieBornes(printemps, {
        debut: "2027-03-28T00:00:00+00:00", fin: "2027-03-28T03:00:00+00:00",
    }, {debut: champ("2h30")});
    assert.equal(impossible.invalide, true);
    assert.equal(impossible.bornes.debut.texte, "2h30");
    assert.match(impossible.bornes.debut.erreur, /n’existe pas/);
    const automne = axeCivil("2027-10-31", ["2027-10-30T22:00:00+00:00", "2027-10-31T23:00:00+00:00"], "Europe/Paris");
    const bornes = {debut: "2027-10-31T00:00:00+00:00", fin: "2027-10-31T01:15:00.123456+00:00"};
    const ambigue = evaluerSaisieBornes(automne, bornes, {debut: champ("02:48")});
    assert.equal(ambigue.invalide, true);
    const premiere = evaluerSaisieBornes(automne, bornes, {debut: champ("02:48", 1)});
    const seconde = evaluerSaisieBornes(automne, bornes, {debut: champ("02:48", 2)});
    assert.equal(premiere.incoherente, false);
    assert.equal(seconde.incoherente, true);
    assert.deepEqual(premiere.intention, {debut: ["02:48", 1]});
});
