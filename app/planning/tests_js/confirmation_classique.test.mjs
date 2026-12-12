import assert from "node:assert/strict";
import test from "node:test";
import {
    cleConfirmationClassique, confirmationClassiqueEnCours, confirmationHebdomadaireEnCours,
    ecrireConfirmationClassique, effacerConfirmationClassique, lireConfirmationClassique,
} from "../static/planning/js/confirmation_classique.mjs";

function session() {
    const contenu = new Map();
    return {
        get length() { return contenu.size; },
        key: index => [...contenu.keys()][index],
        getItem: cle => contenu.get(cle) ?? null,
        setItem: (cle, valeur) => contenu.set(cle, valeur),
        removeItem: cle => contenu.delete(cle),
    };
}

test("la reprise retrouve la commande exacte sans conserver de données en clair", async () => {
    const stockage = session();
    const cle = await cleConfirmationClassique("ab".repeat(32));
    const autre = await cleConfirmationClassique("cd".repeat(32));
    const envoi = {url: "/disponibilites/confirmer/?agent=13", preuve: "preuve-signee", automatique: true};
    await ecrireConfirmationClassique("5", envoi, cle, stockage);
    assert.ok(confirmationClassiqueEnCours("5", stockage));
    assert.equal(await lireConfirmationClassique("6", autre, stockage), null);
    await assert.rejects(lireConfirmationClassique("5", autre, stockage));
    assert.ok(!stockage.getItem(stockage.key(0)).includes("preuve-signee"));
    assert.deepEqual(await lireConfirmationClassique("5", cle, stockage), envoi);
    await assert.rejects(ecrireConfirmationClassique("5", {...envoi, preuve: "autre"}, cle, stockage));
    effacerConfirmationClassique("5", stockage);
    assert.equal(await lireConfirmationClassique("5", cle, stockage), null);
});

test("une confirmation hebdomadaire bloque également les déclarations classiques du même compte", () => {
    const stockage = session();
    stockage.setItem("dispo.brouillon.1/5/7/semaine", JSON.stringify({confirmation: "preuve"}));
    assert.ok(confirmationHebdomadaireEnCours("5", stockage));
    assert.equal(confirmationHebdomadaireEnCours("7", stockage), false);
});
