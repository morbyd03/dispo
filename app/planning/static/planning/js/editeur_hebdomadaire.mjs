const formatJour = new Intl.DateTimeFormat("fr-FR", {dateStyle: "full", timeZone: "UTC"});
const mobile = "(max-width: 800px), (max-width: 950px) and (max-height: 540px) and (orientation: landscape)";
const instantUtc = /^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(\.\d{6})?\+00:00$/;
const decimal = /^[1-9][0-9]{0,18}$/;

export const cleFragment = ({source, jour, debut, fin, statut}) => JSON.stringify([source, jour, debut, fin, statut]);

export function comparerInstantsUtc(a, b) {
    // Deux ISO UTC canoniques se comparent à précision fixe, sans conversion en Date.
    const normaliser = instant => {
        const valeur = instant.slice(0, -6);
        return valeur.length === 19 ? valeur + ".000000" : valeur;
    };
    const premier = normaliser(a), second = normaliser(b);
    return premier < second ? -1 : premier > second ? 1 : 0;
}

export function etatFragment(fragment, reference) {
    if (comparerInstantsUtc(fragment.fin, reference) <= 0) return "passe";
    return comparerInstantsUtc(fragment.debut, reference) < 0 ? "entame" : "futur";
}

export async function ouvrirSemaine(configuration, dates, interaction, fetcher = fetch) {
    const destination = new URL(configuration.ouverture, configuration.origine);
    destination.search = new URLSearchParams({profil_id: configuration.profil, lundi: configuration.lundi});
    const headers = {Accept: "application/json"};
    if (interaction) headers["X-Dispo-Activite"] = "utilisateur";
    const reponse = await fetcher(destination, {headers, mode: "same-origin", cache: "no-store", redirect: "error"});
    if (!reponse.ok) {
        const message = {
            401: "Votre session a expiré. Reconnectez-vous pour charger la semaine.",
            403: "L’ouverture de ce calendrier est refusée. Rechargez la page pour actualiser vos accès.",
            503: "La semaine est temporairement indisponible. Réessayez.",
        }[reponse.status] ?? "La semaine n’a pas pu être ouverte.";
        return {erreur: message, reprendre: ![401, 403].includes(reponse.status)};
    }
    if (!reponse.headers.get("Content-Type")?.toLowerCase().startsWith("application/json")) {
        throw new Error("Format de réponse inattendu.");
    }
    const donnees = await reponse.json();
    if (donnees.lundi !== configuration.lundi || donnees.fuseau !== configuration.fuseau ||
        typeof donnees.contexte !== "string" || !donnees.contexte || !instantUtc.test(donnees.reference) ||
        !Array.isArray(donnees.jours) || donnees.jours.length !== dates.length) {
        throw new Error("Semaine inattendue.");
    }
    const fragments = new Map();
    for (const [index, jour] of donnees.jours.entries()) {
        if (jour.jour !== dates[index] || typeof jour.visible !== "boolean" ||
            !Array.isArray(jour.fragments) || (!jour.visible && jour.fragments.length)) {
            throw new Error("Projection inattendue.");
        }
        for (const fragment of jour.fragments) {
            if (fragment.jour !== jour.jour || typeof fragment.source !== "string" ||
                typeof fragment.statut !== "string" || !decimal.test(fragment.source) || !decimal.test(fragment.statut) ||
                !instantUtc.test(fragment.debut) || !instantUtc.test(fragment.fin) ||
                comparerInstantsUtc(fragment.debut, fragment.fin) >= 0) {
                throw new Error("Fragment inattendu.");
            }
            const cle = cleFragment(fragment);
            if (fragments.has(cle)) throw new Error("Référence dupliquée.");
            fragments.set(cle, Object.freeze(fragment));
        }
    }
    return {contexte: donnees.contexte, reference: donnees.reference, fragments};
}

export function heureSurPiste(clientX, clientY, piste, zone, occurrenceSegment) {
    const proportion = (clientX - piste.left) / piste.width;
    if (!(proportion >= 0 && proportion < 1)) return null;
    const dansZone = zone && clientX >= zone.left && clientX < zone.right;
    if (dansZone && zone.saut) return null;
    return {
        minute: Math.floor(proportion * 1440),
        occurrence: occurrenceSegment || (dansZone ? (clientY < piste.top + piste.height / 2 ? 1 : 2) : null),
    };
}

const afficherHeure = minute => [Math.floor(minute / 60), minute % 60].map(n => String(n).padStart(2, "0")).join(":");
const jourUTC = jour => new Date(jour + "T00:00:00Z");
const clicSimple = e => !e.defaultPrevented && !e.ctrlKey && !e.metaKey && !e.shiftKey && !e.altKey;

function selectionDeFragment(element, jour, instantane) {
    const {creneau, statut, portionDebut, portionFin} = element.dataset;
    const cle = cleFragment({source: creneau, jour, debut: portionDebut, fin: portionFin, statut});
    return instantane?.fragments.get(cle);
}

function actualiserNavigation(page, ancien, jour) {
    const liens = page.querySelectorAll(
        ".calendrier-vues a, [data-lien-vue], [data-retour-calendrier], [data-editeur-pas], " +
        "[data-pas-periode], .calendrier-actions-secondaires a, .calendrier-declaration a, " +
        ".calendrier-declaration-mobile a, .editeur-declaration a, a[data-editeur-fragment]",
    );
    for (const lien of liens) {
        const url = new URL(lien.href);
        const decalage = lien.dataset.editeurPas ?? (lien.dataset.pasPeriode && 7 * Number(lien.dataset.pasPeriode));
        if (decalage !== undefined) {
            const date = jourUTC(jour);
            date.setUTCDate(date.getUTCDate() + Number(decalage));
            url.searchParams.set("date", date.toISOString().slice(0, 10));
        } else if (url.searchParams.get("date") === ancien) {
            url.searchParams.set("date", jour);
        }
        if (url.searchParams.get("ancre") === ancien) url.searchParams.set("ancre", jour);
        lien.href = url.href;
    }
    const agent = page.querySelector(".calendrier-selecteur-secours input[name=date]");
    if (agent) agent.value = jour;
    const url = new URL(window.location.href);
    url.searchParams.set("date", jour);
    url.searchParams.set("vue", "semaine");
    history.replaceState(history.state, "", url);
}

function monterEditeur(panneau) {
    const page = panneau.closest("#calendrier-page");
    const espace = panneau.closest(".calendrier-espace-editeur");
    const semaine = page.querySelector(".calendrier-semaine");
    const mini = document.getElementById("mini-calendrier-personnel");
    const formatMobile = window.matchMedia(mobile);
    const cadres = new Map([...semaine.querySelectorAll("[data-editeur-jour]")].map(ligne => [ligne.dataset.editeurJour, {
        ligne, bouton: ligne.querySelector("[data-editeur-choix-jour]"),
        repere: ligne.querySelector("[data-editeur-repere]"),
        fragments: [...ligne.querySelectorAll("[data-editeur-fragment]")],
    }]));
    const champs = panneau.querySelector("[data-editeur-champs]");
    const resume = panneau.querySelector("[data-editeur-selection]");
    const erreur = panneau.querySelector("[data-editeur-erreur]");
    const reprendre = panneau.querySelector("[data-editeur-reprendre]");
    const classique = panneau.querySelector("[data-editeur-classique]");
    const detailStatut = panneau.querySelector("[data-editeur-statut-detail]");
    const statuts = [...panneau.querySelectorAll("[data-editeur-statut]")];
    const declaration = classique.href;
    const configuration = {...panneau.dataset, origine: window.location.origin};
    const ancreInitiale = configuration.ancre;
    let selection = {jour: ancreInitiale, heure: null, element: null, fragment: null};
    let instantane, chargement, erreurOuverture, decalageVisible;

    function afficherBorne(nom, jour, locale, occurrence) {
        const heure = nom === "fin" && locale.slice(0, 10) !== jour ? "24:00" : locale.slice(11, 16);
        const [h, m] = heure.split(":").map(Number);
        panneau.querySelector("#editeur-" + nom).value = heure;
        const curseur = panneau.querySelector(`[data-editeur-curseur=${nom}]`);
        curseur.value = 60 * h + m;
        const precision = panneau.querySelector(`[data-editeur-occurrence=${nom}]`);
        precision.hidden = !occurrence;
        precision.textContent = occurrence ? `${occurrence}ᵉ occurrence` : "";
        curseur.setAttribute("aria-valuetext", occurrence ? `${heure} · ${precision.textContent}` : heure);
    }

    function afficher() {
        const {jour, element, fragment, heure} = selection;
        const etatTemporel = fragment && etatFragment(fragment, instantane.reference);
        const modifiable = Boolean(element?.matches("a[href]") && fragment && etatTemporel !== "passe");
        const toutFutur = modifiable && etatTemporel === "futur";
        for (const [date, cadre] of cadres) {
            const actif = date === jour;
            cadre.ligne.classList.toggle("frise-selectionnee", actif);
            cadre.bouton.setAttribute("aria-pressed", String(actif));
            cadre.ligne.querySelector(".frise-ancre").hidden = !actif || cadre.ligne.classList.contains("frise-aujourdhui");
            for (const segment of cadre.fragments) {
                const choisi = Boolean(actif && fragment && selectionDeFragment(segment, jour, instantane) === fragment);
                segment.toggleAttribute("data-editeur-selectionne", choisi);
                segment.toggleAttribute("data-editeur-futur", choisi && toutFutur);
                const {debutUtc, finUtc} = segment.dataset;
                segment.toggleAttribute("data-editeur-bord-debut",
                    choisi && toutFutur && Boolean(debutUtc) && comparerInstantsUtc(fragment.debut, debutUtc) === 0);
                segment.toggleAttribute("data-editeur-bord-fin",
                    choisi && toutFutur && Boolean(finUtc) && comparerInstantsUtc(fragment.fin, finUtc) === 0);
                if (segment.getAttribute("role") === "button") segment.setAttribute("aria-pressed", String(choisi));
                if (segment.matches("a")) {
                    if (choisi) segment.setAttribute("aria-current", "true");
                    else segment.removeAttribute("aria-current");
                }
            }
            if (!cadre.repere) continue;
            cadre.repere.hidden = !(actif && heure);
            if (actif && heure) {
                cadre.repere.style.setProperty("--position-clic", (heure.minute / 1440 * 100) + "%");
                cadre.repere.toggleAttribute("data-pres-fin", heure.minute >= 1380);
                cadre.repere.dataset.occurrence = heure.occurrence ?? "";
                cadre.repere.firstElementChild.textContent = afficherHeure(heure.minute);
            }
        }

        const statut = fragment && statuts.find(choix => choix.dataset.editeurStatut === fragment.statut);
        const ancreHoraire = heure && `${afficherHeure(heure.minute)}${heure.occurrence ? ` (${heure.occurrence}ᵉ occurrence)` : ""}`;
        const ligne = cadres.get(jour).ligne;
        const etat = fragment
            ? (modifiable ? (toutFutur ? "" : "Portion écoulée en lecture seule") : "Lecture seule")
            : (ligne.hasAttribute("data-editeur-lecture-restreinte") ? "Consultation indisponible"
                : ligne.classList.contains("frise-passee") ? "Lecture seule" : "");
        resume.textContent = [
            formatJour.format(jourUTC(jour)), statut?.getAttribute("aria-label"),
            ancreHoraire && (fragment ? "Heure d’insertion sélectionnée " : "Heure sélectionnée ") + ancreHoraire,
            etat,
        ].filter(Boolean).join(" · ");
        champs.hidden = !fragment;
        if (fragment) {
            const donnees = element.dataset;
            afficherBorne("debut", jour, donnees.debutLocal, donnees.occurrenceDebut);
            afficherBorne("fin", jour, donnees.finLocal, donnees.occurrenceFin);
            detailStatut.textContent = statut?.getAttribute("aria-label") ?? "Statut indisponible";
            for (const choix of statuts) {
                choix.setAttribute("aria-pressed", String(choix === statut));
                choix.hidden = choix.dataset.actif !== "true" && choix !== statut;
            }
        }
        const url = new URL(modifiable ? element.href : declaration);
        url.searchParams.set("ancre", jour);
        classique.href = url.href;
        classique.textContent = modifiable ? "Modifier via le formulaire classique" : "Déclaration classique";

        const message = decalageVisible
            ? "Le créneau affiché a changé depuis le chargement de la page. Actualisez le calendrier."
            : erreurOuverture?.erreur ?? (chargement ? "Chargement de la semaine…" : "");
        erreur.hidden = !message;
        erreur.textContent = message;
        reprendre.hidden = !erreurOuverture?.reprendre;
    }

    function choisir(jour, heure = null, element = null) {
        const ancien = selection.jour;
        const champsDejaVisibles = Boolean(selection.fragment);
        const fragment = element && selectionDeFragment(element, jour, instantane);
        decalageVisible = Boolean(element && instantane && !fragment);
        selection = {jour, heure, element, fragment};
        if (jour !== ancien) {
            actualiserNavigation(page, ancien, jour);
            mini.dispatchEvent(new CustomEvent("calendrier:ancre", {detail: jour}));
        }
        afficher();
        if (fragment) element.dispatchEvent(new Event("calendrier:fragment-selectionne", {bubbles: true}));
        if (fragment && !champsDejaVisibles) {
            const rect = champs.getBoundingClientRect();
            const manque = rect.top + Math.min(rect.height, 56) - espace.getBoundingClientRect().bottom;
            if (manque > 0) espace.scrollTop += manque;
        }
    }

    async function charger(interaction) {
        if (chargement || instantane || formatMobile.matches) return;
        chargement = true;
        erreurOuverture = null;
        afficher();
        try {
            const resultat = await ouvrirSemaine(configuration, [...cadres.keys()], interaction);
            if (resultat.erreur) erreurOuverture = resultat;
            else instantane = resultat;
        } catch {
            erreurOuverture = {erreur: "La semaine n’a pas pu être chargée. Réessayez.", reprendre: true};
        } finally {
            chargement = false;
            for (const [jour, cadre] of cadres) {
                for (const segment of cadre.fragments) {
                    if (!segment.matches("a") && selectionDeFragment(segment, jour, instantane)) {
                        segment.setAttribute("role", "button");
                    }
                }
            }
            afficher();
        }
    }

    function traiterClic(evenement) {
        if (formatMobile.matches || !clicSimple(evenement)) return;
        const ligne = evenement.target.closest("[data-editeur-jour]");
        if (!ligne) return;
        const jour = ligne.dataset.editeurJour;
        if (evenement.target.closest("[data-editeur-choix-jour]")) return choisir(jour);

        const element = evenement.target.closest("[data-editeur-fragment]");
        const piste = evenement.target.closest(".frise-piste.frise-vide");
        if (!piste && !element) return;
        if (!element && evenement.detail === 0) return;
        if (element && !instantane) return;
        const zone = piste?.querySelector(".frise-zone");
        const heure = !piste || evenement.detail === 0 ? null : heureSurPiste(
            evenement.clientX, evenement.clientY, piste.getBoundingClientRect(),
            zone && {...zone.getBoundingClientRect().toJSON(), saut: zone.classList.contains("frise-saut")},
            Number(element?.dataset.occurrenceSegment) || null,
        );
        evenement.preventDefault();
        choisir(jour, heure, element);
    }

    semaine.addEventListener("click", traiterClic);
    semaine.addEventListener("keydown", evenement => {
        if (formatMobile.matches || !["Enter", " "].includes(evenement.key) ||
            !evenement.target.matches('[data-editeur-fragment][role="button"]')) return;
        evenement.preventDefault();
        choisir(evenement.target.closest("[data-editeur-jour]").dataset.editeurJour, null, evenement.target);
    });
    mini.addEventListener("calendrier:choisir-date", evenement => {
        if (formatMobile.matches || !cadres.has(evenement.detail)) return;
        evenement.preventDefault();
        choisir(evenement.detail);
    });
    reprendre.addEventListener("click", evenement => charger(evenement.isTrusted));

    function adapter() {
        panneau.hidden = formatMobile.matches;
        if (formatMobile.matches) espace.removeAttribute("tabindex");
        else espace.tabIndex = 0;
        for (const cadre of cadres.values()) cadre.bouton.disabled = formatMobile.matches;
        if (formatMobile.matches && selection.jour !== ancreInitiale) {
            window.location.replace(window.location.href);
        } else if (!formatMobile.matches && !erreurOuverture) charger(false);
    }
    formatMobile.addEventListener("change", adapter);
    adapter();
}

if (typeof document !== "undefined") {
    const panneau = document.querySelector("[data-editeur-hebdomadaire]");
    if (panneau) monterEditeur(panneau);
}
