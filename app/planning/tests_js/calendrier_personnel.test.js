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
            dataset: {urlAjout: "/ajouter/?agent=42&ancre=2026-10-25&vue=jour"},
        },
        "donnees-calendrier-personnel": {
            textContent: JSON.stringify({
                vue: "jour", ancre: "2026-10-25", fuseau: "Europe/Paris", aujourd_hui: "2026-10-24",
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
    assert.equal(options.initialView, "timeGridDay");
    assert.equal(options.initialDate, "2026-10-25");
    assert.equal(options.timeZone, "Europe/Paris");
    options.select({startStr: "2026-10-25T09:00:00+01:00", endStr: "2026-10-25T09:30:00+01:00"});
    assert.equal(destination.searchParams.get("agent"), "42");
    assert.equal(destination.searchParams.get("ancre"), "2026-10-25");
    assert.equal(destination.searchParams.get("vue"), "jour");
    assert.equal(destination.searchParams.get("date"), "2026-10-25");
    assert.equal(destination.searchParams.get("heure"), "09:00");
    assert.equal(destination.searchParams.get("fin_heure"), "09:30");
});
