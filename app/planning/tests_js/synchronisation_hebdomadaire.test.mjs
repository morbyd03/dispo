import assert from "node:assert/strict";
import test from "node:test";

import {
    concilierJours, horlogeHebdomadaire, joursDesIntentions, synchronisationPeriodique, synchroniserBrouillon,
} from "../static/planning/js/synchronisation_hebdomadaire.mjs";

test("une consultation masquée ou interrompue ne publie jamais son résultat", async () => {
    let visible = false, lecture, signal, appels = 0;
    const appliques = [];
    const surveillance = synchronisationPeriodique({
        disponible: () => visible,
        lire: requete => {
            appels++;
            signal = requete;
            lecture = Promise.withResolvers();
            return lecture.promise;
        },
        appliquer: resultat => appliques.push(resultat),
        echec: () => assert.fail("erreur obsolète"),
    });
    await surveillance.consulter();
    assert.equal(appels, 0);
    visible = true;
    const ancienne = surveillance.consulter();
    await surveillance.consulter();
    assert.equal(appels, 1);
    visible = false;
    surveillance.interrompre();
    assert.equal(signal.aborted, true);
    visible = true;
    lecture.resolve("obsolète");
    await ancienne;
    assert.deepEqual(appliques, []);
    const actuelle = surveillance.consulter();
    lecture.resolve("actuelle");
    await actuelle;
    assert.deepEqual(appliques, ["actuelle"]);
});

test("une indisponibilité préserve le dernier état puis autorise la reprise", async () => {
    let disponible = true, pannes = 0, lecture;
    const appliques = [];
    const surveillance = synchronisationPeriodique({
        disponible: () => disponible,
        lire: () => lecture(),
        appliquer: resultat => appliques.push(resultat),
        echec: () => pannes++,
    });
    lecture = async () => { throw new Error("réseau"); };
    await surveillance.consulter();
    assert.equal(pannes, 1);
    disponible = false;
    await surveillance.consulter();
    assert.equal(pannes, 1);
    disponible = true;
    lecture = async () => "reprise";
    await surveillance.consulter();
    assert.deepEqual(appliques, ["reprise"]);
});

test("les déclencheurs rapprochés après interruption demandent une seule nouvelle lecture", async () => {
    const requetes = [];
    const appliquees = [];
    const surveillance = synchronisationPeriodique({
        disponible: () => true,
        lire: () => {
            const requete = Promise.withResolvers();
            requetes.push(requete);
            return requete.promise;
        },
        appliquer: resultat => appliquees.push(resultat),
        echec: () => assert.fail(),
    });
    const ancienne = surveillance.consulter();
    surveillance.interrompre();
    await surveillance.consulter();
    await surveillance.consulter();
    assert.equal(requetes.length, 1);
    requetes[0].resolve("annulée");
    await ancienne;
    assert.equal(requetes.length, 2);
    requetes[1].resolve("courante");
    await requetes[1].promise;
    assert.deepEqual(appliquees, ["courante"]);
});

test("seuls les jours libres du préfixe courant prennent le dernier état distant", () => {
    const jour = (source, date, visible = true) => ({
        visible, fragments: visible ? [{source, jour: date, debut: "08", fin: "09", statut: "3"}] : [],
    });
    const ancien = {jours: new Map([["lundi", jour("1", "lundi")], ["mardi", jour("2", "mardi")]])};
    const distant = {jours: new Map([["lundi", jour("4", "lundi")], ["mardi", jour("5", "mardi")]])};
    const action = {cible: {jour: "lundi"}};
    assert.deepEqual([...joursDesIntentions([{...action, jour: "mardi"}])], ["mardi", "lundi"]);
    const brouillon = concilierJours(ancien, distant, joursDesIntentions([action]));
    assert.equal(brouillon.jours.get("lundi"), ancien.jours.get("lundi"));
    assert.equal(brouillon.jours.get("mardi"), distant.jours.get("mardi"));
    assert.equal(concilierJours(ancien, distant, new Set()).jours.get("lundi"), distant.jours.get("lundi"));
    distant.jours.set("lundi", jour("4", "lundi", false));
    assert.deepEqual(concilierJours(ancien, distant, joursDesIntentions([action])).jours.get("lundi").fragments, []);
});

test("l’horloge de représentation conserve les microsecondes à travers une transition DST", () => {
    let millis = 600;
    const horloge = horlogeHebdomadaire(() => millis);
    horloge.regler("2026-10-25T00:59:59.999543+00:00");
    millis += 2;
    assert.equal(horloge.lire(), "2026-10-25T01:00:00.001543+00:00");
    millis += 1000;
    horloge.regler("2026-10-25T01:00:00.001543+00:00", 602);
    assert.equal(horloge.lire(), "2026-10-25T01:00:01.001543+00:00");
});

test("un contexte de sécurité modifié remonte comme conflit de reprise ou de consultation", async t => {
    const configuration = {
        synchronisation: "/synchroniser/", origine: "https://dispo.invalid", profil: "1",
        lundi: "2026-12-14", csrf: "jeton-fictif",
    };
    const brouillon = {contexte: "contexte-fictif", intentions: [], index: 0};
    t.mock.method(globalThis, "fetch", async (_url, options) => {
        assert.equal(options.headers["X-Dispo-Activite"], undefined);
        assert.equal(JSON.parse(options.body).contexte, brouillon.contexte);
        return Response.json({erreur: {code: "contexte_securite_modifie"}}, {status: 409});
    });
    for (const mode of ["consulter", "reprendre"]) {
        assert.deepEqual(await synchroniserBrouillon(configuration, [], brouillon, mode), {
            statut: 409, code: "contexte_securite_modifie",
        });
    }
});
