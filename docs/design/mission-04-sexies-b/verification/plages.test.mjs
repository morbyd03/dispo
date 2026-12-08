import assert from 'node:assert/strict';
import test from 'node:test';
import {JOUR, creneau, lireDate, lireHeure, semaineISO} from '../donnees.mjs';
import {decouper, projeter, projectionCopie, retirer} from '../plages.mjs';

const jour = lireDate('2026-12-09');
const minuit = jour * JOUR;
const id = '00127';

test('Semaine ISO et année aux frontières', () => {
  assert.deepEqual(semaineISO(lireDate('2027-01-01')), {numero: 53, an: 2026});
  assert.deepEqual(semaineISO(lireDate('2027-01-04')), {numero: 1, an: 2027});
});
test('Saisie à la minute et borne de fin exacte', () => {
  assert.equal(lireHeure('06:17'), 377);
  assert.equal(lireHeure('0617'), 377);
  assert.equal(lireHeure('617'), 377);
  assert.equal(lireHeure('24:00', true), JOUR);
  assert.ok(Number.isNaN(lireHeure('24:00')));
  assert.ok(Number.isNaN(lireHeure('24:01', true)));
  assert.equal(lireHeure('23:59', true), JOUR - 1);
});
test('Plage nocturne ventilée aux deux bornes de minuit', () => {
  assert.deepEqual(decouper(id, minuit + 1080, minuit + JOUR + 360, 'A1'), [
    creneau(id, jour, 1080, 1440, 'A1'), creneau(id, jour + 1, 0, 360, 'A1'),
  ]);
});
test('Recouvrement interne et rétrécissement conservent les bons fragments', () => {
  const avant = creneau(id, jour, 480, 1080, 'A1');
  const obtenu = projeter([avant], id, minuit + 720, minuit + 840, 'D1', null, minuit);
  assert.deepEqual(obtenu.impactees, [avant]);
  assert.deepEqual(obtenu.apres, [creneau(id, jour, 480, 720, 'A1'), creneau(id, jour, 720, 840, 'D1'), creneau(id, jour, 840, 1080, 'A1')]);
  assert.deepEqual(projeter([avant], id, minuit + 480, minuit + 1053, 'A1', avant, minuit).apres,
    [creneau(id, jour, 480, 1053, 'A1')]);
});
test('Suppression collective préserve le passé et les autres agents', () => {
  const avant = creneau(id, jour, 480, 1080, 'A1');
  const autre = creneau('00010', jour, 480, 1080, 'INDISPO');
  assert.deepEqual(retirer([avant, autre], id, [[minuit, minuit + JOUR]], minuit + 720),
    [creneau(id, jour, 480, 720, 'A1'), autre]);
});
test('Copie de jours disjoints, jour vide et chevauchement de cibles', () => {
  const avant = creneau(id, jour, 480, 1080, 'A1');
  const copie = projectionCopie([avant], id, [jour, jour + 2], [jour + 3]);
  assert.deepEqual([...copie], [[jour + 3, [creneau(id, jour + 3, 480, 1080, 'A1')]], [jour + 5, []]]);
  assert.equal(copie.has(jour + 4), false);
  assert.equal(projectionCopie([avant], id, [jour, jour + 2], [jour + 3, jour + 5]), null);
});
