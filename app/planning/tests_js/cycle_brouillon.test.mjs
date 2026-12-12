import assert from "node:assert/strict";
import test from "node:test";

import {ecrireBrouillon, interrogerConfirmation, lireBrouillon} from "../static/planning/js/cycle_brouillon.mjs";
import {historiqueBrouillon} from "../static/planning/js/composition_hebdomadaire.mjs";

const configuration = {
    compte: "3", profil: "7", lundi: "2026-12-14", origine: "https://dispo.invalid",
    confirmation: "/confirmer/", recu: "/recu/", csrf: "jeton-de-requete-fictif",
};
const contexte = "contexte-signé-fictif";
const reference = "2026-12-14T12:15:53.225789+00:00";
const operation_id = "7c20d5fd-ad2f-4e31-bd6e-16324bb6d105";
const intentions = [{type: "ajouter"}, {type: "modifier"}];
const commande = {
    operation_id, profil_id: configuration.profil, lundi: configuration.lundi, contexte,
    intentions: intentions.slice(0, 1), preuve: "preuve-fictive",
};
const corps = JSON.stringify(commande);
const recu = {
    operation_id, profil_id: configuration.profil, lundi: configuration.lundi,
    operation: "brouillon_hebdomadaire", sans_effet: false, creations: 1,
    modifications: 0, suppressions: 0, avertissements: [],
};
const memoire = () => {
    const valeurs = new Map();
    return {
        setItem: (cle, valeur) => valeurs.set(cle, valeur),
        getItem: cle => valeurs.get(cle) ?? null,
        removeItem: cle => valeurs.delete(cle),
    };
};
const etat = {
    contexte, reference, intentions, index: 1, selection: {jour: configuration.lundi},
    saisie: {fin: {texte: "99", occurrence: null}},
};

test("le brouillon conserve le point de l’historique et la saisie avec un périmètre isolé", () => {
    const stockage = memoire();
    assert.equal(ecrireBrouillon(configuration, etat, stockage), true);
    assert.deepEqual(lireBrouillon(configuration, stockage), {etat});
    for (const autre of [{compte: "4"}, {profil: "8"}, {lundi: "2026-12-21"}]) {
        assert.deepEqual(lireBrouillon({...configuration, ...autre}, stockage), {etat: null});
    }
    assert.deepEqual(lireBrouillon(configuration, memoire()), {etat: null});
    assert.equal(ecrireBrouillon(configuration, null, stockage), true);
    assert.deepEqual(lireBrouillon(configuration, stockage), {etat: null});
});

test("l’historique restauré conserve les intentions de rétablissement en attente de revalidation", () => {
    const projection = {jours: []};
    const historique = historiqueBrouillon({}, etat, projection);
    assert.equal(historique.courant.projection, projection);
    assert.equal(historique.suivant, true);
    assert.equal(historique.voisin(1).projection, null);
    assert.deepEqual(historique.voisin(1).intentions, intentions);
    assert.deepEqual(historique.persistance, {index: 1, intentions});
});

test("l’abandon d’une préparation retire aussitôt son action de la sauvegarde", async () => {
    const stockage = memoire();
    const historique = historiqueBrouillon("base");
    const [acceptee, annulee] = intentions;
    await historique.composer(acceptee, async () => ({projection: "première modification"}));
    const reponse = Promise.withResolvers();
    const preparation = historique.composer(annulee, () => reponse.promise);
    const sauvegarder = () => {
        assert.equal(ecrireBrouillon(configuration, {contexte, reference, ...historique.persistance}, stockage), true);
        return lireBrouillon(configuration, stockage).etat;
    };
    assert.deepEqual(sauvegarder().actionEnAttente, annulee);

    historique.annulerProjection();
    const etatRelu = sauvegarder();
    assert.deepEqual(etatRelu.intentions, [acceptee]);
    assert.equal(etatRelu.index, 1);
    assert.equal(etatRelu.actionEnAttente, undefined);
    reponse.resolve({projection: "modification abandonnée"});
    assert.equal(await preparation, undefined);
    assert.deepEqual(sauvegarder(), etatRelu);
});

test("une réponse ou une erreur obsolète laisse intacte l’action plus récente en attente", async () => {
    for (const echec of [false, true]) {
        const historique = historiqueBrouillon("base");
        const ancienneReponse = Promise.withResolvers();
        const anciennePreparation = historique.composer("annulée", () => ancienneReponse.promise);
        historique.annulerProjection();
        const nouvelleReponse = Promise.withResolvers();
        const nouvellePreparation = historique.composer("récente", () => nouvelleReponse.promise);

        if (echec) ancienneReponse.reject(new Error("ancienne erreur réseau"));
        else ancienneReponse.resolve({projection: "ancienne projection"});
        assert.equal(await anciennePreparation, undefined);
        assert.deepEqual(historique.persistance, {index: 0, intentions: [], actionEnAttente: "récente"});

        nouvelleReponse.resolve({projection: "nouvelle projection"});
        await nouvellePreparation;
        assert.deepEqual(historique.persistance, {index: 1, intentions: ["récente"]});
        assert.equal(historique.courant.projection, "nouvelle projection");
    }
});

test("un quota épuisé ou un brouillon trop volumineux signalent l’échec de la persistance", () => {
    assert.equal(ecrireBrouillon(configuration, etat, {setItem() { throw new Error("quota"); }}), false);
    assert.equal(ecrireBrouillon(configuration, {...etat, selection: "a".repeat(1600 * 1024)}, memoire()), false);
    assert.deepEqual(lireBrouillon(configuration, {getItem() { throw new Error("bloqué"); }}), {erreur: true, illisible: false});
});

test("la reprise retrouve la commande exacte sans conservation du CSRF", async () => {
    const stockage = memoire();
    ecrireBrouillon(configuration, {...etat, confirmation: corps}, stockage);
    const restauration = lireBrouillon(configuration, stockage).etat;
    assert.equal(restauration.confirmation, corps);
    assert.equal(restauration.confirmation.includes(configuration.csrf), false);
    const resultat = await interrogerConfirmation(configuration, restauration.confirmation, {}, (url, options) => {
        assert.equal(url.pathname, "/confirmer/");
        assert.equal(options.body, corps);
        assert.equal(options.headers["X-CSRFToken"], configuration.csrf);
        assert.equal(options.headers["X-Dispo-Activite"], undefined);
        return Response.json(recu);
    });
    assert.deepEqual(resultat, {recu});
});

test("l’absence de reçu garde l’issue ouverte et la consultation ne signale jamais une activité", async () => {
    const resultat = await interrogerConfirmation(configuration, corps, {recu: true, interaction: true}, (url, options) => {
        assert.equal(url.searchParams.get("operation_id"), operation_id);
        assert.equal(options.body, undefined);
        assert.deepEqual(options.headers, {Accept: "application/json"});
        return Response.json({erreur: {code: "recu_introuvable"}}, {status: 404});
    });
    assert.deepEqual(resultat, {incertain: true, statut: 404, code: "recu_introuvable"});
});

test("un succès hors contrat ou une réponse perdue nécessitent un reçu", async () => {
    for (const fetcher of [
        () => { throw new Error("réseau"); },
        () => new Response("<html>", {status: 200}),
        () => Response.json({...recu, operation_id: "autre opération"}),
        () => Response.json(recu, {status: 202}),
        () => Response.json({erreur: {code: "csrf_invalide"}}, {status: 500}),
    ]) {
        assert.equal((await interrogerConfirmation(configuration, corps, {}, fetcher)).incertain, true);
    }
});

test("les refus confirmés se distinguent des incidents à l’issue inconnue", async () => {
    for (const [statut, code] of [[401, "authentification_requise"], [403, "csrf_invalide"],
        [409, "preuve_expire"], [409, "contexte_expire"], [409, "jour_modifie"], [503, "ecriture_annulee"]]) {
        assert.deepEqual(await interrogerConfirmation(configuration, corps, {}, () =>
            Response.json({erreur: {code}}, {status: statut})), {statut, code});
    }
    assert.equal((await interrogerConfirmation(configuration, corps, {}, () =>
        Response.json({erreur: {code: "resultat_incertain"}}, {status: 503}))).incertain, true);
});
