const assert = require("node:assert/strict");
const {readFileSync} = require("node:fs");
const path = require("node:path");
const test = require("node:test");
const {runInNewContext} = require("node:vm");

const script = readFileSync(path.join(__dirname, "../static/planning/js/calendrier_personnel.js"), "utf8");

test("l’adaptateur conserve l’ancre, le fuseau et la cible du serveur", () => {
    let options;
    let destination;
    let rendu = false;
    const elements = {
        "calendrier-personnel": {
            dataset: {urlAjout: "/ajouter/?agent=42&ancre=2026-10-25&vue=mois"},
        },
        "donnees-calendrier-personnel": {
            textContent: JSON.stringify({
                vue: "mois", ancre: "2026-10-25", fuseau: "Europe/Paris", aujourd_hui: "2026-10-24",
            }),
        },
        "evenements-calendrier": {textContent: "[]"},
    };
    class Calendar {
        constructor(_element, configuration) {
            options = configuration;
        }
        render() {
            rendu = true;
        }
    }
    runInNewContext(script, {
        document: {getElementById: id => elements[id]},
        window: {
            FullCalendar: {Calendar},
            location: {origin: "https://dispo.example.test", assign: url => { destination = url; }},
        },
        URL,
    });
    assert.equal(rendu, true);
    assert.equal(options.initialView, "dayGridMonth");
    assert.equal(options.initialDate, "2026-10-25");
    assert.equal(options.timeZone, "Europe/Paris");
    options.select({startStr: "2026-10-25T09:00:00+01:00", endStr: "2026-10-25T09:30:00+01:00"});
    assert.equal(destination.searchParams.get("agent"), "42");
    assert.equal(destination.searchParams.get("ancre"), "2026-10-25");
    assert.equal(destination.searchParams.get("vue"), "mois");
    assert.equal(destination.searchParams.get("date"), "2026-10-25");
    assert.equal(destination.searchParams.get("heure"), "09:00");
    assert.equal(destination.searchParams.get("fin_heure"), "09:30");
});

function simulerJour(formatMobile) {
    const mediaActions = new Map(), fenetreActions = new Map();
    const replis = [];
    const urlSemaine = "/?date=2026-10-25&vue=semaine&agent=42";
    const media = {
        matches: formatMobile,
        addEventListener: (nom, action) => mediaActions.set(nom, action),
    };
    runInNewContext(script, {
        document: {getElementById: id => id === "calendrier-page" ? {dataset: {urlSemaine}} : null},
        window: {
            matchMedia: () => media,
            addEventListener: (nom, action) => fenetreActions.set(nom, action),
            location: {replace: adresse => replis.push(adresse)},
        },
    });
    return {media, mediaActions, fenetreActions, replis, urlSemaine};
}

test("un lien Jour ouvert au format ordinateur est remplacé par la semaine correspondante", () => {
    const {mediaActions, fenetreActions, replis, urlSemaine} = simulerJour(false);
    assert.deepEqual(replis, [urlSemaine]);
    fenetreActions.get("pageshow")();
    mediaActions.get("change")();
    assert.deepEqual(replis, [urlSemaine]);
});

test("Jour est conservé au format mobile et bascule une seule fois après agrandissement", () => {
    const {media, mediaActions, replis, urlSemaine} = simulerJour(true);
    assert.deepEqual(replis, []);
    media.matches = false;
    mediaActions.get("change")();
    assert.deepEqual(replis, [urlSemaine]);
    media.matches = true;
    mediaActions.get("change")();
    assert.deepEqual(replis, [urlSemaine]);
});
