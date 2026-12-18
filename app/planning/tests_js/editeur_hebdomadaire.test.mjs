import assert from "node:assert/strict";
import test from "node:test";

import {
    annonceCurseurBorne, cleFragment, comparerInstantsUtc, etatFragment, heureSurPiste, ouvrirSemaine,
} from "../static/planning/js/editeur_hebdomadaire.mjs";

const configuration = {
    ouverture: "/api/disponibilites/brouillon/ouvrir/", origine: "https://dispo.invalid",
    profil: "9007199254740993", lundi: "2026-10-19", fuseau: "Europe/Paris",
};
const dates = Array.from({length: 7}, (_, index) => "2026-10-" + (19 + index));
const fragment = {
    source: "9007199254740995", jour: dates[6], statut: "3",
    debut: "2026-10-25T00:13:52.123456+00:00", fin: "2026-10-25T01:15:13.345678+00:00",
};
const semaine = {
    contexte: "jeton-synthetique", lundi: configuration.lundi, fuseau: configuration.fuseau,
    reference: "2026-10-24T02:00:00+00:00",
    jours: dates.map(jour => ({
        jour, visible: true, intervalle: [jour + "T00:00:00+00:00", jour + "T23:00:00+00:00"],
        fragments: jour === fragment.jour ? [fragment] : [],
    })),
};
const json = contenu => Response.json(contenu);
const utc = seconde => `2026-10-25T00:13:${seconde}+00:00`;

test("les instants UTC sont comparés à la microseconde sans modifier leur représentation", () => {
    assert.equal(comparerInstantsUtc(utc("52"), utc("52.000000")), 0);
    assert.equal(comparerInstantsUtc(utc("52"), utc("52.000001")), -1);
    assert.equal(comparerInstantsUtc(utc("52.000001"), utc("52")), 1);
    assert.equal(comparerInstantsUtc(utc("52.123456"), utc("52.123457")), -1);
    assert.equal(comparerInstantsUtc(utc("52.999999"), utc("53")), -1);
    assert.equal(comparerInstantsUtc(utc("53"), utc("52.999999")), 1);
    assert.notEqual(cleFragment({...fragment, debut: utc("52")}), cleFragment({...fragment, debut: utc("52.000000")}));
});

test("la classification du fragment respecte les bornes exactes de la référence", () => {
    const portion = {debut: utc("52"), fin: utc("52.000002")};
    assert.equal(etatFragment(portion, utc("51.999999")), "futur");
    assert.equal(etatFragment(portion, utc("52.000000")), "futur");
    assert.equal(etatFragment(portion, utc("52.000001")), "entame");
    assert.equal(etatFragment(portion, utc("52.000002")), "passe");
    assert.equal(etatFragment(portion, utc("53")), "passe");
});

test("l’annonce distingue le quart d’heure de la borne précise et identifie son occurrence", () => {
    assert.equal(annonceCurseurBorne("debut", 675, 677), "Curseur 11:15 · Borne de début 11:17");
    assert.equal(annonceCurseurBorne("fin", 135, 137, 2), "Curseur 02:15 · Borne de fin 02:17 · 2ᵉ occurrence");
    assert.equal(annonceCurseurBorne("debut", 135, 135, 1), "02:15 · 1ᵉ occurrence");
    assert.equal(annonceCurseurBorne("fin", 1440, 1440), "24:00");
});

test("l’ouverture accepte un fragment d’une microseconde et refuse des bornes égales ou inversées", async () => {
    const reponse = structuredClone(semaine);
    reponse.jours[6].fragments = [{...fragment, debut: utc("52"), fin: utc("52.000001")}];
    const resultat = await ouvrirSemaine(configuration, dates, false, () => json(reponse));
    const original = reponse.jours[6].fragments[0];
    assert.deepEqual(resultat.fragments.get(cleFragment(original)), original);
    reponse.jours[6].fragments[0].fin = utc("52.000000");
    await assert.rejects(ouvrirSemaine(configuration, dates, false, () => json(reponse)), /Fragment inattendu/);
    reponse.jours[6].fragments[0].debut = utc("52.000001");
    await assert.rejects(ouvrirSemaine(configuration, dates, false, () => json(reponse)), /Fragment inattendu/);
});

test("l’ouverture conserve les références exactes et ne signale pas l’activité automatique", async () => {
    const resultat = await ouvrirSemaine(configuration, dates, false, (url, options) => {
        assert.equal(url.searchParams.get("profil_id"), configuration.profil);
        assert.equal(url.searchParams.get("lundi"), configuration.lundi);
        assert.equal(url.searchParams.size, 2);
        assert.equal(options.headers["X-Dispo-Activite"], undefined);
        assert.equal(options.redirect, "error");
        return json(semaine);
    });
    assert.equal(resultat.contexte, semaine.contexte);
    const cle = cleFragment(fragment);
    assert.deepEqual(resultat.fragments.get(cle), fragment);
    assert.notEqual(cle, cleFragment({...fragment, source: "9007199254740996"}));
    assert.notEqual(cle, cleFragment({...fragment, debut: "2026-10-25T00:13:52.123455+00:00"}));
});

test("une tentative explicite signale l’activité et un refus empêche la reprise directe", async () => {
    const resultat = await ouvrirSemaine(configuration, dates, true, (_, {headers}) => {
        assert.equal(headers["X-Dispo-Activite"], "utilisateur");
        return json(semaine);
    });
    assert.equal(resultat.fragments.size, 1);
    const refus = await ouvrirSemaine(configuration, dates, false, () => new Response(null, {status: 403}));
    assert.match(refus.erreur, /refusée/);
    assert.equal(refus.reprendre, false);
    const indisponible = await ouvrirSemaine(configuration, dates, false, () => new Response(null, {status: 503}));
    assert.equal(indisponible.reprendre, true);
});

test("les réponses HTML, hors semaine et références numériques sont rejetées", async () => {
    await assert.rejects(ouvrirSemaine(configuration, dates, false, () => new Response("<html>")));
    await assert.rejects(ouvrirSemaine(configuration, dates, false, () => json({...semaine, lundi: "2026-10-12"})));
    const invalide = structuredClone(semaine);
    invalide.jours[6].fragments[0].source = 9007199254740996;
    await assert.rejects(ouvrirSemaine(configuration, dates, false, () => json(invalide)));
});

test("la piste garde la minute cliquée et distingue les deux occurrences civiles", () => {
    const piste = {left: 100, width: 720, top: 20, height: 48};
    const zone = {left: 160, right: 190};
    assert.deepEqual(heureSurPiste(257, 30, piste), {minute: 314, occurrence: null});
    assert.deepEqual(heureSurPiste(174, 30, piste, zone), {minute: 148, occurrence: 1});
    assert.deepEqual(heureSurPiste(174, 55, piste, zone), {minute: 148, occurrence: 2});
    assert.deepEqual(heureSurPiste(174, 30, piste, zone, 2), {minute: 148, occurrence: 2});
    assert.equal(heureSurPiste(174, 55, piste, {...zone, saut: true}), null);
    assert.equal(heureSurPiste(820, 55, piste), null);
});
