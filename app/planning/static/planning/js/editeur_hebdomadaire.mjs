import {
    afficherHeure, axeCivil, borneSaisie, cleFragment, comparerInstantsUtc, evaluerSaisieBornes, historiqueBrouillon,
    lireHeure, lireProjection, positionInstant, preparerProjection, proposerAjout, uuidBrouillon,
} from "./composition_hebdomadaire.mjs";

export {cleFragment, comparerInstantsUtc};

const formatJour = new Intl.DateTimeFormat("fr-FR", {dateStyle: "full", timeZone: "UTC"});
const mobile = "(max-width: 800px), (max-width: 950px) and (max-height: 540px) and (orientation: landscape)";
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
        typeof donnees.contexte !== "string" || !donnees.contexte || typeof donnees.reference !== "string" ||
        !/^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(\.\d{6})?\+00:00$/.test(donnees.reference) ||
        !Number.isFinite(Date.parse(donnees.reference))) {
        throw new Error("Semaine inattendue.");
    }
    return {contexte: donnees.contexte, reference: donnees.reference, ...lireProjection(donnees, dates)};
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
        piste: ligne.querySelector(".frise-piste"),
        conteneur: ligne.querySelector(".frise-disponibilites"),
        liste: ligne.querySelector(".frise-etat > summary")?.parentElement,
    }]));
    const champs = panneau.querySelector("[data-editeur-champs]");
    const resume = panneau.querySelector("[data-editeur-selection]");
    const erreur = panneau.querySelector("[data-editeur-erreur]");
    const indicationSaisie = panneau.querySelector("#editeur-saisie-horaires");
    const abandonSaisie = panneau.querySelector("[data-editeur-abandonner-saisie]");
    const reprendre = panneau.querySelector("[data-editeur-reprendre]");
    const classique = panneau.querySelector("[data-editeur-classique]");
    const detailStatut = panneau.querySelector("[data-editeur-statut-detail]");
    const statuts = [...panneau.querySelectorAll("[data-editeur-statut]")];
    const configuration = {...panneau.dataset, origine: window.location.origin};
    configuration.csrf = panneau.querySelector("[name=csrfmiddlewaretoken]").value;
    const commandes = Object.fromEntries(["ajouter", "inserer", "supprimer", "annuler", "retablir", "vider"]
        .map(nom => [nom, page.querySelector(`[data-editeur-${nom}]`)]));
    const compteur = page.querySelector("[data-editeur-compteur]");
    const bandeauMobile = page.querySelector("[data-editeur-brouillon-mobile]");
    const bornes = Object.fromEntries(["debut", "fin"].map(nom => {
        const occurrence = panneau.querySelector(`[data-editeur-occurrence=${nom}]`);
        return [nom, {
            texte: panneau.querySelector("#editeur-" + nom),
            curseur: panneau.querySelector(`[data-editeur-curseur=${nom}]`),
            occurrence, choix: occurrence.querySelector("select"),
        }];
    }));
    const catalogue = new Map(statuts.map(tuile => [tuile.dataset.editeurStatut, tuile]));
    const ind = panneau.querySelector("[data-statut-systeme]")?.dataset.editeurStatut;
    const ancreInitiale = configuration.ancre;
    let selection = {jour: ancreInitiale, heure: null, element: null, fragment: null};
    let instantane, historique, chargement, erreurOuverture, decalageVisible;
    let messageAction = "", revisionSelection = 0, geste, ignorerClic = false, saisie;
    const axes = new Map();
    const projection = () => historique?.courant.projection;
    const brouillonOuvert = () => Boolean(saisie || historique?.courant.intentions.length || historique?.attente);
    const selectionEditable = () => selection.fragment && etatFragment(selection.fragment, instantane.reference) !== "passe";
    const jourEditable = () => {
        const jour = projection()?.jours.get(selection.jour);
        return jour?.visible && jour.intervalle && comparerInstantsUtc(jour.intervalle[1], instantane.reference) > 0;
    };
    const placement = insertion => jourEditable() && proposerAjout(
        projection().jours.get(selection.jour), axes.get(selection.jour), instantane.reference, selection, insertion,
    );
    const depart = evenement => {
        evenement.preventDefault();
        evenement.returnValue = true;
    };

    function instantsSelection() {
        const {fragment} = selection;
        const debut = comparerInstantsUtc(fragment.debut, instantane.reference) < 0
            ? instantane.reference : fragment.debut;
        return {debut, fin: fragment.fin};
    }

    function lireBorne(nom) {
        return axes.get(selection.jour).repere(positionInstant(instantsSelection()[nom]));
    }

    function afficherBorne(nom, modifiable) {
        const {texte, curseur, occurrence, choix} = bornes[nom];
        const locale = saisie?.evaluation.bornes[nom];
        const originale = lireBorne(nom);
        const minute = locale?.minute ?? Math.floor(originale.minute);
        const repetition = locale ? locale.occurrence : originale.occurrence;
        const heure = afficherHeure(minute);
        const valeur = locale?.texte ?? heure;
        if (texte.value !== valeur) texte.value = valeur;
        texte.readOnly = !modifiable;
        texte.setAttribute("aria-invalid", String(Boolean(locale?.erreur || saisie?.evaluation.incoherente)));
        curseur.disabled = !modifiable;
        curseur.value = minute;
        occurrence.hidden = locale ? !locale.ambigue : !repetition;
        choix.disabled = !modifiable;
        choix.value = repetition ?? "";
        const heureCurseur = afficherHeure(curseur.valueAsNumber);
        curseur.setAttribute("aria-valuetext", repetition && minute === curseur.valueAsNumber
            ? `${heureCurseur} · ${repetition}ᵉ occurrence` : heureCurseur);
    }

    function signaler(message) {
        messageAction = message;
        afficher();
    }

    function actualiserSaisie(nom, texte, occurrence) {
        saisie ??= {valeurs: {}, masquer: false};
        saisie.valeurs[nom] = {texte, occurrence};
        const evaluation = evaluerSaisieBornes(axes.get(selection.jour), instantsSelection(), saisie.valeurs);
        if (!saisie.masquer && (evaluation.invalide || evaluation.incoherente)) {
            saisie.masquer = true;
            selection.element?.dispatchEvent(new Event("calendrier:fragment-selectionne", {bubbles: true}));
        }
        saisie.evaluation = evaluation;
        saisie.refusee = false;
        signaler("");
    }

    function projeterSaisie(interaction) {
        if (!saisie || historique.attente) return;
        const {bornes: valeurs, intention, incoherente, invalide} = saisie.evaluation;
        for (const [nom, valeur] of Object.entries(valeurs)) {
            if (!valeur.erreur && saisie.valeurs[nom]) {
                saisie.valeurs[nom].texte = valeur.texte = afficherHeure(valeur.minute);
            }
        }
        if (incoherente || invalide) return afficher();
        if (!Object.keys(intention).length) {
            saisie = null;
            return signaler("");
        }
        composer("modifier", {cible: selection.fragment, ...intention}, interaction, saisie);
    }

    function modifierBorne(nom, minute, occurrence, interaction) {
        if (!selectionEditable() || historique.attente) return;
        actualiserSaisie(nom, afficherHeure(minute), occurrence);
        projeterSaisie(interaction);
    }

    function abandonnerSaisie() {
        if (!saisie) return;
        historique.annulerProjection();
        saisie = null;
        signaler("");
    }

    function afficher() {
        const {jour, element, fragment, heure} = selection;
        const etatTemporel = fragment && etatFragment(fragment, instantane.reference);
        const modifiable = Boolean(fragment && etatTemporel !== "passe");
        const toutFutur = modifiable && etatTemporel === "futur";
        for (const [date, cadre] of cadres) {
            const actif = date === jour;
            cadre.ligne.classList.toggle("frise-selectionnee", actif);
            cadre.bouton.setAttribute("aria-pressed", String(actif));
            cadre.ligne.querySelector(".frise-ancre").hidden = !actif || cadre.ligne.classList.contains("frise-aujourdhui");
            for (const segment of cadre.fragments) {
                const choisi = Boolean(actif && fragment && selectionDeFragment(segment, jour, projection()) === fragment);
                segment.toggleAttribute("data-editeur-selectionne", choisi);
                segment.toggleAttribute("data-editeur-futur", choisi && modifiable);
                segment.toggleAttribute("data-editeur-borne-masquee", choisi && Boolean(saisie?.masquer));
                const {debutUtc, finUtc} = segment.dataset;
                segment.toggleAttribute("data-editeur-bord-debut",
                    choisi && toutFutur && Boolean(debutUtc) && comparerInstantsUtc(fragment.debut, debutUtc) === 0);
                segment.toggleAttribute("data-editeur-bord-fin",
                    choisi && modifiable && Boolean(finUtc) && comparerInstantsUtc(fragment.fin, finUtc) === 0);
                if (segment.matches('button, [role="button"]')) segment.setAttribute("aria-pressed", String(choisi));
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
            afficherBorne("debut", modifiable && !historique.attente);
            afficherBorne("fin", modifiable && !historique.attente);
            detailStatut.textContent = statut?.getAttribute("aria-label") ?? "Statut indisponible";
            for (const choix of statuts) {
                choix.setAttribute("aria-pressed", String(choix === statut));
                choix.hidden = choix.dataset.actif !== "true" && choix !== statut;
                choix.disabled = !modifiable || historique.attente || Boolean(saisie) || choix === statut || choix.dataset.actif !== "true";
            }
        }
        classique.hidden = !(modifiable && element?.matches("a[href]"));
        if (!classique.hidden) {
            const url = new URL(element.href);
            url.searchParams.set("ancre", jour);
            classique.href = url.href;
        }
        const attente = historique?.attente;
        const saisieEnCours = Boolean(saisie);
        commandes.ajouter.disabled = saisieEnCours || attente || !ind || !placement(false);
        commandes.inserer.disabled = saisieEnCours || attente || !ind || !heure || !placement(true);
        commandes.supprimer.disabled = saisieEnCours || attente || !modifiable;
        commandes.annuler.disabled = saisieEnCours || (!attente && !historique?.precedent);
        commandes.retablir.disabled = saisieEnCours || attente || !historique?.suivant;
        abandonSaisie.hidden = !saisieEnCours;
        const evaluation = saisie?.evaluation;
        const indication = evaluation?.incoherente ? "Le début doit précéder la fin. Les horaires saisis sont conservés."
            : evaluation?.bornes.debut.erreur || evaluation?.bornes.fin.erreur || "";
        if (indicationSaisie.textContent !== indication) indicationSaisie.textContent = indication;
        indicationSaisie.hidden = !indication;
        commandes.vider.disabled = !brouillonOuvert() && !historique?.suivant;
        const nombre = historique?.courant.intentions.length ?? 0;
        compteur.textContent = `${nombre} modification${nombre > 1 ? "s" : ""}${nombre ? " · Brouillon provisoire" : ""}`;
        bandeauMobile.hidden = !formatMobile.matches || !brouillonOuvert();
        if (brouillonOuvert()) window.addEventListener("beforeunload", depart);
        else window.removeEventListener("beforeunload", depart);
        const message = decalageVisible
            ? "Le créneau affiché a changé depuis le chargement de la page. Actualisez le calendrier."
            : erreurOuverture?.erreur ?? (chargement ? "Chargement de la semaine…" :
                attente ? "Calcul du brouillon…" : messageAction);
        erreur.hidden = !message;
        erreur.textContent = message;
        reprendre.hidden = !erreurOuverture?.reprendre;
    }

    function choisir(jour, heure = null, element = null) {
        const ancien = selection.jour;
        const champsDejaVisibles = Boolean(selection.fragment);
        const fragment = element && selectionDeFragment(element, jour, projection());
        if (saisie && fragment !== selection.fragment) {
            if (!window.confirm("Abandonner la saisie horaire en cours et changer de sélection ?")) return;
            abandonnerSaisie();
        }
        if (fragment !== selection.fragment || jour !== ancien) revisionSelection++;
        if (!saisie) messageAction = "";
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
            else {
                instantane = resultat;
                historique = historiqueBrouillon(resultat);
                for (const [jour, donnees] of resultat.jours) {
                    if (donnees.intervalle) axes.set(jour, axeCivil(jour, donnees.intervalle, configuration.fuseau));
                }
            }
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

    function retenirSelection(cible = selection.fragment, source) {
        const {jour} = selection;
        const cadre = cadres.get(jour);
        const exact = cible && projection().fragments.get(cleFragment(cible));
        const candidats = projection().jours.get(jour).fragments;
        const fragment = candidats.find(f => f.source === source) ?? exact ??
            candidats.find(f => cible && f.source === cible.source &&
                comparerInstantsUtc(f.debut, cible.fin) < 0 && comparerInstantsUtc(f.fin, cible.debut) > 0) ?? null;
        selection.fragment = fragment;
        selection.element = fragment && cadre.fragments.find(e => selectionDeFragment(e, jour, projection()) === fragment);
    }

    function libelleBorne(axe, ms) {
        const repere = axe.repere(ms);
        if (!repere) return "";
        return afficherHeure(Math.floor(repere.minute)) + (repere.occurrence ? ` (${repere.occurrence}ᵉ)` : "");
    }

    function creerSegment(fragment, segment, axe, provisoire) {
        const tuile = catalogue.get(fragment.statut);
        const bloc = document.createElement(segment ? "span" : "button");
        bloc.tabIndex = 0;
        if (!segment) bloc.type = "button";
        else bloc.setAttribute("role", "button");
        bloc.setAttribute("aria-pressed", "false");
        const horaires = `${libelleBorne(axe, positionInstant(fragment.debut))} – ${libelleBorne(axe, positionInstant(fragment.fin))}`;
        const libelle = [
            tuile?.getAttribute("aria-label") ?? "Statut indisponible",
            tuile?.dataset.mobilisable === "true" ? "Disponibilité déclarée" : "Indisponibilité déclarée",
            formatJour.format(jourUTC(fragment.jour)), horaires, provisoire && "Brouillon provisoire",
            etatFragment(fragment, instantane.reference) === "passe" && "Lecture seule",
        ].filter(Boolean).join(" · ");
        bloc.setAttribute("aria-label", libelle);
        Object.assign(bloc.dataset, {
            editeurFragment: "", creneau: fragment.source, statut: fragment.statut,
            portionDebut: fragment.debut, portionFin: fragment.fin,
            debutUtc: !segment || segment.debut ? fragment.debut : "",
            finUtc: !segment || segment.fin ? fragment.fin : "",
            occurrenceSegment: segment?.occurrence ?? "",
        });
        bloc.toggleAttribute("data-editeur-provisoire", provisoire);
        const code = tuile?.firstElementChild.textContent ?? "";
        if (!segment) {
            bloc.className = "dispo-bouton";
            bloc.textContent = `${code} · ${horaires}`;
            return bloc;
        }
        bloc.className = "frise-segment" + (segment.occurrence ? ` frise-occurrence-${segment.occurrence}` : "");
        bloc.style.setProperty("--gauche", `${segment.gauche / 14.4}%`);
        bloc.style.setProperty("--largeur", `${(segment.droite - segment.gauche) / 14.4}%`);
        for (const couleur of ["--couleur-statut", "--texte-statut"]) {
            bloc.style.setProperty(couleur, tuile?.style.getPropertyValue(couleur));
        }
        const texte = document.createElement("span");
        texte.className = "frise-texte";
        texte.setAttribute("aria-hidden", "true");
        const etiquette = document.createElement("strong"), plage = document.createElement("span");
        etiquette.textContent = code;
        plage.textContent = horaires;
        texte.append(etiquette, plage);
        bloc.append(texte);
        for (const classe of ["editeur-poignee editeur-poignee-debut", "editeur-zone-deplacement", "editeur-poignee editeur-poignee-fin"]) {
            const poignee = document.createElement("span");
            poignee.className = classe;
            poignee.setAttribute("aria-hidden", "true");
            bloc.append(poignee);
        }
        return bloc;
    }

    function rendreProjection() {
        for (const [jour, cadre] of cadres) {
            const vue = projection().jours.get(jour);
            const support = cadre.conteneur ?? cadre.liste;
            if (!support || cadre.vue === vue) continue;
            const original = instantane.jours.get(jour);
            const cle = donnees => JSON.stringify(donnees.fragments.map(cleFragment));
            const signature = cle(vue);
            const ancienne = cadre.vue ? cle(cadre.vue) : null;
            cadre.vue = vue;
            if (ancienne === signature) continue;
            const different = signature !== cle(original);
            if (!cadre.enfantsInitiaux) {
                cadre.enfantsInitiaux = [...support.childNodes];
                cadre.fragmentsInitiaux = cadre.fragments;
            }
            if (!different && cadre.fragments === cadre.fragmentsInitiaux) continue;
            const axe = axes.get(jour);
            const fragmentInitial = f => instantane.fragments.has(cleFragment(f));
            cadre.fragments = different ? vue.fragments.flatMap((f, index) => {
                if (!cadre.conteneur) return [creerSegment(f, null, axe, !fragmentInitial(f))];
                const joint = autre => autre?.statut === f.statut;
                const avant = vue.fragments[index - 1], apres = vue.fragments[index + 1];
                return axe.segments(f).map(segment => {
                    const bloc = creerSegment(f, segment, axe, !fragmentInitial(f));
                    bloc.toggleAttribute("data-editeur-joint-debut", segment.debut && joint(avant) &&
                        comparerInstantsUtc(avant.fin, f.debut) === 0);
                    bloc.toggleAttribute("data-editeur-joint-fin", segment.fin && joint(apres) &&
                        comparerInstantsUtc(apres.debut, f.fin) === 0);
                    return bloc;
                });
            }) : cadre.fragmentsInitiaux;
            support.replaceChildren(...(different
                ? [...(cadre.liste ? [cadre.enfantsInitiaux.find(e => e.nodeName === "SUMMARY")] : []), ...cadre.fragments]
                : cadre.enfantsInitiaux));
            if (cadre.conteneur) {
                let info = cadre.piste.querySelector(".frise-etat");
                if (!info) {
                    info = document.createElement("p");
                    info.className = "frise-etat";
                    info.textContent = "Non renseigné";
                    cadre.piste.prepend(info);
                }
                info.hidden = vue.fragments.length > 0;
            }
            cadre.ligne.dispatchEvent(new Event("calendrier:projection", {bubbles: true}));
        }
    }

    function messageServeur({code, statut}) {
        if (statut === 401) return "Votre session a expiré. Le brouillon reste ouvert dans cet onglet.";
        if (code === "brouillon_devenu_passe") return "Une partie de cette modification est désormais passée. Le brouillon est conservé.";
        if (code === "contexte_expire") return "La semaine doit être rouverte. Le brouillon reste dans cet onglet jusqu’à sa fermeture.";
        if (statut === 409) return "La semaine ou ses droits ont changé. Le brouillon est conservé. Vérifiez la semaine avant de reprendre.";
        if (statut === 503) return "La projection est temporairement indisponible. Réessayez.";
        return ({
            acces_refuse: "Vous ne disposez plus de l’accès à cette semaine.",
            csrf_invalide: "La protection de session a refusé la demande. Rechargez la page pour la rétablir.",
            debut_ecoule: "Le début doit se situer dans la partie future de la journée.",
            fragment_passe: "Ce créneau est entièrement écoulé.",
            heure_inexistante: "Cette heure locale n’existe pas ce jour-là.",
            occurrence_requise: "Choisissez la première ou la seconde occurrence de cette heure.",
            plage_hors_jour_cible: "Le créneau doit rester dans la journée sélectionnée.",
            duree_invalide: "La fin doit suivre le début.",
            duree_saisie_inferieure_minute: "La durée minimale est d’une minute.",
            statut_archive: "Un statut archivé ne peut pas être étendu à une nouvelle période.",
            trop_d_intentions: "Le brouillon a atteint la limite de 128 actions.",
            intentions_trop_volumineuses: "Le brouillon a atteint sa taille maximale.",
        })[code] ?? "Cette action a été refusée. Le brouillon est conservé.";
    }

    async function composer(type, champsAction, interaction, saisieProjetee) {
        if (!historique || historique.attente || (saisie && saisie !== saisieProjetee)) return;
        const historiqueActif = historique;
        const revision = revisionSelection;
        const cible = selection.fragment;
        try {
            const action = {type, id: uuidBrouillon(), ...champsAction};
            const enCours = historique.composer(action, async (intentions, signal) => {
                if (intentions.length > 128) return {code: "trop_d_intentions"};
                if (new TextEncoder().encode(JSON.stringify(intentions)).length > 64 * 1024) {
                    return {code: "intentions_trop_volumineuses"};
                }
                const reponse = await preparerProjection(configuration, instantane.contexte, intentions, interaction, signal);
                if (reponse.code) return reponse;
                const vue = lireProjection(reponse.donnees, [...cadres.keys()], true);
                for (const [date, jour] of vue.jours) {
                    if (JSON.stringify(jour.intervalle) !== JSON.stringify(instantane.jours.get(date).intervalle)) {
                        throw new Error("Bornes de journée inattendues.");
                    }
                }
                return {projection: vue};
            });
            signaler("");
            const resultat = await enCours;
            if (!resultat || historique !== historiqueActif) return;
            if (resultat.code) {
                if (saisieProjetee) saisieProjetee.refusee = true;
                return signaler(messageServeur(resultat));
            }
            if (saisie === saisieProjetee) saisie = null;
            const focusARestaurer = document.activeElement?.closest("[data-editeur-fragment]");
            rendreProjection();
            if (revision === revisionSelection && type === "supprimer") {
                selection.fragment = selection.element = null;
            } else {
                retenirSelection(revision === revisionSelection ? cible : selection.fragment,
                    revision === revisionSelection ? action.id : undefined);
            }
            if (focusARestaurer && !focusARestaurer.isConnected) {
                (selection.element ?? cadres.get(selection.jour).bouton).focus({preventScroll: true});
            }
            signaler("");
        } catch {
            if (saisieProjetee) saisieProjetee.refusee = true;
            signaler("La projection est indisponible. Le brouillon est conservé. Réessayez.");
        }
    }

    function historiqueAction(pas) {
        if (!historique) return;
        const {fragment} = selection;
        const ancienneAction = historique.courant.intentions.at(-1);
        saisie = null;
        const focus = document.activeElement?.closest("[data-editeur-fragment]");
        if (!pas) historique.vider();
        else if (pas < 0 && historique.attente) historique.annulerProjection();
        else historique.naviguer(pas);
        rendreProjection();
        const nouvelleAction = historique.courant.intentions.at(-1);
        const cible = pas < 0 && fragment?.source === ancienneAction?.id ? ancienneAction?.cible : fragment;
        const source = pas > 0 && fragment && nouvelleAction?.cible &&
            cleFragment(fragment) === cleFragment(nouvelleAction.cible) ? nouvelleAction.id : undefined;
        retenirSelection(cible, source);
        if (focus && !focus.isConnected) (selection.element ?? cadres.get(selection.jour).bouton).focus({preventScroll: true});
        signaler("");
    }

    for (const [nom, {texte, curseur, choix}] of Object.entries(bornes)) {
        let saisieHumaine = false;
        const peutSaisir = () => selectionEditable() && !historique.attente;
        const appliquerTexte = evenement => {
            if (!peutSaisir() || !saisie?.valeurs[nom]) return;
            if (evenement.type === "blur" && (saisie.refusee ||
                evenement.relatedTarget === abandonSaisie || evenement.relatedTarget === commandes.vider)) return;
            const interaction = evenement.isTrusted && (evenement.type === "keydown" || saisieHumaine);
            saisieHumaine = false;
            projeterSaisie(interaction);
        };
        texte.addEventListener("blur", appliquerTexte);
        texte.addEventListener("keydown", evenement => {
            if (evenement.key !== "Enter") return;
            evenement.preventDefault();
            appliquerTexte(evenement);
        });
        texte.addEventListener("input", evenement => {
            if (!peutSaisir()) return;
            saisieHumaine = evenement.isTrusted;
            const minute = lireHeure(texte.value, nom === "fin");
            const precedente = saisie?.evaluation.bornes[nom];
            const originale = lireBorne(nom);
            const occurrence = precedente?.minute === minute ? precedente.occurrence
                : Math.floor(originale.minute) === minute ? originale.occurrence : null;
            actualiserSaisie(nom, texte.value, occurrence);
        });
        curseur.addEventListener("input", () => {
            if (!peutSaisir()) return;
            const minute = curseur.valueAsNumber;
            const repetee = axes.get(selection.jour).candidats(minute).length > 1;
            const occurrence = repetee ? (saisie?.evaluation.bornes[nom] ?? lireBorne(nom)).occurrence : null;
            actualiserSaisie(nom, afficherHeure(minute), occurrence);
        });
        curseur.addEventListener("change", evenement => {
            if (peutSaisir()) projeterSaisie(evenement.isTrusted);
        });
        choix.addEventListener("change", evenement => {
            if (!peutSaisir()) return;
            actualiserSaisie(nom, texte.value, Number(choix.value));
            projeterSaisie(evenement.isTrusted);
        });
    }
    abandonSaisie.addEventListener("click", () => {
        abandonnerSaisie();
        bornes.debut.texte.focus();
    });

    for (const insertion of [false, true]) {
        commandes[insertion ? "inserer" : "ajouter"].addEventListener("click", evenement => {
            const plage = placement(insertion);
            if (plage) composer("ajouter", {jour: selection.jour, statut: ind, ...plage}, evenement.isTrusted);
        });
    }
    commandes.supprimer.addEventListener("click", evenement => {
        if (selectionEditable()) composer("supprimer", {cible: selection.fragment}, evenement.isTrusted);
    });
    for (const [id, tuile] of catalogue) {
        tuile.addEventListener("click", evenement => {
            if (selectionEditable()) composer("modifier", {cible: selection.fragment, statut: id}, evenement.isTrusted);
        });
    }
    commandes.annuler.addEventListener("click", () => historiqueAction(-1));
    commandes.retablir.addEventListener("click", () => historiqueAction(1));
    commandes.vider.addEventListener("click", () => {
        if (window.confirm("Abandonner toutes les modifications du brouillon ?")) historiqueAction(0);
    });
    document.addEventListener("keydown", evenement => {
        if (formatMobile.matches || evenement.defaultPrevented || evenement.altKey ||
            !(evenement.ctrlKey || evenement.metaKey) ||
            evenement.target.closest?.("input, textarea, select, [contenteditable]:not([contenteditable=false])")) return;
        const touche = evenement.key.toLowerCase();
        const reprendre = touche === "y" || (touche === "z" && evenement.shiftKey);
        if (!(reprendre ? !commandes.retablir.disabled : touche === "z" && !commandes.annuler.disabled)) return;
        evenement.preventDefault();
        historiqueAction(reprendre ? 1 : -1);
    });

    semaine.addEventListener("pointerdown", evenement => {
        if (formatMobile.matches || !evenement.isPrimary || evenement.button !== 0 ||
            !selectionEditable() || historique.attente || saisie) return;
        const poignee = evenement.target.closest(".editeur-poignee, .editeur-zone-deplacement");
        const bloc = poignee?.closest("[data-editeur-selectionne]");
        if (!bloc) return;
        const cadre = cadres.get(selection.jour);
        const nom = poignee.classList.contains("editeur-poignee-debut") ? "debut"
            : poignee.classList.contains("editeur-poignee-fin") ? "fin" : null;
        const rectangle = cadre.piste.getBoundingClientRect();
        const fantome = bloc.cloneNode(false);
        fantome.removeAttribute("tabindex");
        fantome.removeAttribute("role");
        fantome.removeAttribute("data-editeur-fragment");
        fantome.setAttribute("aria-hidden", "true");
        fantome.setAttribute("data-editeur-visualise", "");
        fantome.hidden = true;
        cadre.conteneur.append(fantome);
        geste = {bloc, rectangle, nom, fantome, id: evenement.pointerId, x: evenement.clientX, y: evenement.clientY,
            debut: lireBorne(nom ?? "debut"), jour: selection.jour, cible: selection.fragment};
        bloc.setPointerCapture(evenement.pointerId);
        bloc.focus({preventScroll: true});
        bloc.dispatchEvent(new Event("calendrier:fragment-selectionne", {bubbles: true}));
        evenement.preventDefault();
    });

    function cibleGeste(evenement) {
        const {rectangle, nom, debut, jour, x} = geste;
        const distance = (evenement.clientX - x) / rectangle.width * 1440;
        const minute = Math.round((debut.minute + distance) / 15) * 15;
        if (minute < 0 || minute > (nom === "fin" ? 1440 : 1439)) return null;
        const candidats = axes.get(jour).candidats(minute);
        if (!candidats.length) return null;
        const occurrence = candidats.length > 1
            ? (evenement.clientY < rectangle.top + rectangle.height / 2 ? 1 : 2) : null;
        return {minute, occurrence};
    }

    semaine.addEventListener("pointermove", evenement => {
        if (geste?.id !== evenement.pointerId ||
            (!geste.bouge && Math.hypot(evenement.clientX - geste.x, evenement.clientY - geste.y) < 3)) return;
        geste.bouge = true;
        const repere = cibleGeste(evenement);
        const {bloc, nom, fantome, debut} = geste;
        fantome.hidden = !repere;
        if (!repere) return;
        const gauche = parseFloat(bloc.style.getPropertyValue("--gauche")) * 14.4;
        const largeur = parseFloat(bloc.style.getPropertyValue("--largeur")) * 14.4;
        const decalage = repere.minute - debut.minute;
        fantome.style.setProperty("--gauche", `${(nom === "fin" ? gauche : gauche + decalage) / 14.4}%`);
        fantome.style.setProperty("--largeur", `${Math.max(0, largeur + (nom ? (nom === "fin" ? decalage : -decalage) : 0)) / 14.4}%`);
    });

    function terminerGeste(evenement) {
        if (geste?.id !== evenement.pointerId) return;
        const {fantome, nom, cible, jour, bouge, debut} = geste;
        const gesteMinute = debut.minute, gesteOccurrence = debut.occurrence;
        const repere = bouge && evenement.type === "pointerup" ? cibleGeste(evenement) : null;
        geste = null;
        fantome.remove();
        if (!bouge || evenement.type !== "pointerup") return;
        ignorerClic = true;
        setTimeout(() => { ignorerClic = false; }, 0);
        if (selection.fragment !== cible) return;
        if (!repere) return signaler("Choisissez une heure valide dans cette journée.");
        if (nom) modifierBorne(nom, repere.minute, repere.occurrence, evenement.isTrusted);
        else if (repere.minute !== gesteMinute || repere.occurrence !== gesteOccurrence) composer("deplacer", {cible, jour, debut: borneSaisie(repere.minute, repere.occurrence)}, evenement.isTrusted);
    }
    for (const type of ["pointerup", "pointercancel", "lostpointercapture"]) {
        semaine.addEventListener(type, terminerGeste);
    }

    function traiterClic(evenement) {
        if (formatMobile.matches || !clicSimple(evenement)) return;
        if (ignorerClic) return evenement.preventDefault();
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
        if (formatMobile.matches && selection.jour !== ancreInitiale && !brouillonOuvert()) {
            window.location.replace(window.location.href);
        } else if (!formatMobile.matches && !erreurOuverture) charger(false);
        afficher();
    }
    formatMobile.addEventListener("change", adapter);
    adapter();
}

if (typeof document !== "undefined") {
    const panneau = document.querySelector("[data-editeur-hebdomadaire]");
    if (panneau) monterEditeur(panneau);
}
