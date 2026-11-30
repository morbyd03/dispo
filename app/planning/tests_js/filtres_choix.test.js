"use strict";
const assert = require("node:assert/strict");
const test = require("node:test");
const {filtrerChoix} = require("../static/planning/js/filtres_choix");

test("la recherche tolère les accents et garde la sélection visible", () => {
    const choix = [
        {textContent: "Référent", querySelector: () => ({checked: false})},
        {textContent: "Autre fonction", querySelector: () => ({checked: true})},
        {textContent: "Sans rapport", querySelector: () => ({checked: false})},
    ];
    const liste = {dataset: {}, querySelectorAll: selecteur => {
        assert.equal(selecteur, "label");
        return choix;
    }};
    filtrerChoix(liste, " REFERENT ");
    assert.deepEqual(choix.map(element => element.hidden), [false, false, true]);
    filtrerChoix(liste, "");
    assert.deepEqual(choix.map(element => element.hidden), [false, false, false]);
});

test("une fiche individuelle filtre le bloc de choix avec ses dates", () => {
    const choix = {textContent: "Atelier", querySelector: () => ({checked: false})};
    const liste = {dataset: {choix: ".competence-item"}, querySelectorAll: selecteur => {
        assert.equal(selecteur, ".competence-item");
        return [choix];
    }};
    filtrerChoix(liste, "radio");
    assert.equal(choix.hidden, true);
});
