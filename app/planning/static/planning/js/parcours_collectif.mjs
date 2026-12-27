// Aperçu et confirmation des opérations collectives (lot E) : « Copie dates » (EB) et
// « Supprimer dates » (ED). Contrats du parcours classique (C5, D) : aperçu calculé par le
// serveur, confirmation chiffrée dans l'onglet, réponses 200, 409, 400, 403 et incertaines.
// Extrait de copie_dates.mjs en ED, sans changement de comportement.
import {monterApercuCollectif} from "./apercu_collectif.mjs";
import {cleConfirmationClassique, lireConfirmationClassique, ecrireConfirmationClassique,
    effacerConfirmationClassique, confirmationHebdomadaireEnCours, confirmationClassiqueEnCours}
    from "./confirmation_classique.mjs";

// ``nom`` : « copie » ou « suppression » dans les messages ; ``etapeSelection()`` : étape
// rouverte par « Revenir à la sélection » ; ``apresErreur(document)`` : complément propre au
// parcours lorsque le serveur renvoie la sélection avec une erreur.
export function monterConfirmationCollective(page, {
    formulaire, zoneApercu, erreurs, boutonApercu, signal, fermer, succes, etape, etapeSelection, majEtat,
    nom, selecteurAnnuler, apresErreur = null,
}) {
    const endpoint = page.dataset.urlConfirmer;
    const compte = document.body.dataset.compteBrouillon;
    let enCours = false, confirmationEnCours = false;
    let attente = null, cleCrypto = null, stockageLisible = false;

    function signaler(message) {
        erreurs.textContent = message;
    }


    function paquet(html, selecteur) {
        return new DOMParser().parseFromString(html, "text/html").querySelector(selecteur);
    }

    function csrf() {
        return formulaire.elements.csrfmiddlewaretoken.value;
    }

    function urlConfirmer(url) {
        const cible = new URL(url, location.href);
        if (cible.origin !== location.origin || cible.pathname !== endpoint || cible.hash) throw new Error("Destination invalide");
        return cible;
    }

    function nommerModale(titre) {
        if (fermer && titre) page.closest("dialog")?.setAttribute("aria-label", titre.textContent.trim());
    }

    function messageApercu(message) {
        const texte = document.createElement("p");
        texte.setAttribute("role", "alert");
        texte.className = "dispo-message dispo-ton-alerte";
        texte.textContent = message;
        const titre = zoneApercu.querySelector("h1");
        if (titre) titre.after(texte);
        else zoneApercu.prepend(texte);
    }

    function voirApercu(contenu) {
        formulaire.hidden = true;
        formulaire.setAttribute("data-previsualisation", "");
        if (!attente) {
            const revenir = document.createElement("button");
            revenir.type = "button";
            revenir.className = "dispo-bouton dispo-bouton-neutre";
            revenir.dataset.revenirSelection = "";
            revenir.textContent = "Revenir à la sélection";
            const actions = contenu.querySelector("[data-actions-apercu]");
            if (actions) actions.insertBefore(revenir, actions.querySelector("[data-annuler-declaration]"));
            else contenu.append(revenir);
        }
        zoneApercu.replaceChildren(contenu);
        zoneApercu.hidden = false;
        monterApercuCollectif(zoneApercu.querySelector("[data-apercu-collectif]"));
        etape("apercu");
        page.dispatchEvent(new Event("saisie:actualiser"));
        const titre = zoneApercu.querySelector("h1, h2");
        nommerModale(titre);
        titre?.focus({preventScroll: true});
        page.scrollIntoView?.({block: "start"});
    }

    function voirAttente(message) {
        const contenu = document.createElement("div");
        const titre = document.createElement("h1");
        titre.tabIndex = -1;
        titre.textContent = "Confirmation à vérifier";
        const avertissement = document.createElement("p");
        avertissement.setAttribute("role", "status");
        avertissement.textContent = message;
        const actions = document.createElement("div");
        actions.className = "declaration-actions";
        const reprise = document.createElement("button");
        reprise.type = "button";
        reprise.dataset.reprendreConfirmation = "";
        reprise.className = "dispo-bouton dispo-bouton-principal";
        reprise.textContent = "Vérifier le résultat";
        const sortie = document.createElement("button");
        sortie.type = "button";
        sortie.dataset.annulerDeclaration = "";
        sortie.className = "dispo-bouton dispo-bouton-neutre";
        sortie.textContent = "Fermer";
        actions.append(reprise, sortie);
        contenu.append(titre, avertissement, actions);
        voirApercu(contenu);
    }

    function revenirSelection() {
        formulaire.hidden = false;
        formulaire.removeAttribute("data-previsualisation");
        zoneApercu.hidden = true;
        zoneApercu.replaceChildren();
        nommerModale(page.querySelector("h1"));
        page.dispatchEvent(new Event("saisie:actualiser"));
        etape(etapeSelection(), {focus: false});
        majEtat();
        boutonApercu.focus({preventScroll: true});
    }

    async function preparer() {
        if (enCours || attente || signal.aborted) return;
        enCours = true;
        signaler("");
        majEtat();
        formulaire.setAttribute("aria-busy", "true");
        boutonApercu.textContent = "Calcul de l’aperçu…";
        try {
            const reponse = await fetch(formulaire.action, {
                method: "POST", body: new FormData(formulaire), signal, redirect: "error", cache: "no-store",
                headers: {"Accept": "text/html", "X-Requested-With": "XMLHttpRequest"},
            });
            if (reponse.status === 403) throw new Error("Accès refusé. Vos droits ont peut-être changé.");
            if (!reponse.ok) throw new Error();
            const html = await reponse.text();
            if (signal.aborted) return;
            const contenu = paquet(html, "[data-apercu-declaration]");
            if (contenu) {
                voirApercu(contenu);
                return;
            }
            const documentRecu = new DOMParser().parseFromString(html, "text/html");
            const message = documentRecu.querySelector(erreurs.dataset.erreursCollectif ? "[data-erreurs-collectif]" : "[data-erreurs-copie]")?.textContent.trim();
            if (!message) throw new Error();
            signaler(message);
            apresErreur?.(documentRecu);
        } catch (erreur) {
            if (!signal.aborted) signaler(erreur.message || "L’aperçu n’a pas pu être calculé. Les sélections sont conservées. Vérifiez la connexion et la session.");
        } finally {
            enCours = false;
            formulaire.removeAttribute("aria-busy");
            boutonApercu.textContent = "Prévisualiser";
            if (!signal.aborted) majEtat();
        }
    }

    async function confirmer(envoi, premiere) {
        if (enCours || signal.aborted) return;
        let url;
        enCours = confirmationEnCours = true;
        try {
            url = urlConfirmer(envoi.url);
            if (premiere) {
                if (confirmationClassiqueEnCours(compte) || confirmationHebdomadaireEnCours(compte)) {
                    throw new Error("Résolvez d’abord la confirmation déjà en cours dans cet onglet.");
                }
                await ecrireConfirmationClassique(compte, envoi, cleCrypto);
            }
        } catch {
            enCours = confirmationEnCours = false;
            messageApercu("Aucun envoi effectué. Vérifiez le stockage de cet onglet ou la confirmation déjà en cours.");
            return;
        }
        attente = envoi;
        for (const bouton of zoneApercu.querySelectorAll("button")) bouton.disabled = true;
        const corps = new URLSearchParams({
            csrfmiddlewaretoken: csrf(), parcours: "classique", preuve: envoi.preuve, automatique: "0",
        });
        if (envoi.accuseDecalage) corps.set("accuse_decalage", "1");
        try {
            const reponse = await fetch(url, {
                method: "POST", redirect: "error", cache: "no-store", body: corps,
                headers: {"Accept": "application/json", "X-Requested-With": "XMLHttpRequest",
                          "X-Dispo-Affichage": fermer ? "modale" : "page"},
            });
            const json = reponse.headers.get("Content-Type")?.includes("application/json");
            if (reponse.status === 200 && json) {
                const resultat = await reponse.json();
                if (resultat.etat !== "confirme" || typeof resultat.retour !== "string" ||
                    !resultat.retour.startsWith("/") || resultat.retour.startsWith("//")) throw new Error();
                effacerConfirmationClassique(compte);
                attente = null;
                page.dispatchEvent(new Event("saisie:enregistree"));
                if (succes) succes(resultat);
                else location.assign(resultat.retour);
                return;
            }
            if (reponse.status === 409) {
                const conflit = paquet(await reponse.text(), "[data-apercu-declaration][data-conflit]");
                if (conflit && !conflit.hasAttribute("data-restauration-base")) {
                    effacerConfirmationClassique(compte);
                    attente = null;
                    voirApercu(conflit);
                    return;
                }
                if (conflit) {
                    voirAttente("La base a été restaurée. L’ancien résultat ne peut être confirmé.");
                    return;
                }
            }
            if ([400, 403].includes(reponse.status) && json) {
                const resultat = await reponse.json();
                if (premiere && ["acces_refuse", "accuse_decalage_requis"].includes(resultat.etat)) {
                    effacerConfirmationClassique(compte);
                    attente = null;
                    if (resultat.etat === "acces_refuse") {
                        revenirSelection();
                        signaler("Enregistrement refusé. Vos droits ou le contexte de la confirmation ont changé.");
                    } else {
                        for (const bouton of zoneApercu.querySelectorAll("button")) bouton.disabled = false;
                        messageApercu("Confirmez explicitement la copie sur un jour de semaine différent.");
                    }
                    return;
                }
            }
            throw new Error();
        } catch {
            voirAttente("Résultat inconnu. Vérifiez la même confirmation. Si la session a expiré, reconnectez-vous avec le même compte.");
        } finally {
            enCours = confirmationEnCours = false;
            if (!signal.aborted) majEtat();
        }
    }

    formulaire.addEventListener("submit", evenement => {
        evenement.preventDefault();
        if (!boutonApercu.disabled) preparer();
    }, {signal});

    zoneApercu.addEventListener("submit", evenement => {
        const cible = evenement.target;
        if (!cible.hasAttribute("data-confirmer-declaration")) return;
        evenement.preventDefault();
        if (attente) return;
        confirmer({
            url: cible.action, preuve: cible.elements.preuve.value, automatique: false,
            accuseDecalage: Boolean(cible.elements.accuse_decalage?.checked),
        }, true);
    }, {signal});

    page.addEventListener("click", evenement => {
        if (evenement.button || evenement.metaKey || evenement.ctrlKey || evenement.altKey || evenement.shiftKey) return;
        const cible = evenement.target.closest("button, a");
        if (!cible) return;
        if (cible.matches(`${selecteurAnnuler}, [data-annuler-declaration]`)) {
            if (fermer) {
                evenement.preventDefault();
                fermer();
            } else if (cible.hasAttribute("data-annuler-declaration")) {
                // Page autonome : même sortie que la commande Annuler de la sélection.
                evenement.preventDefault();
                page.querySelector(selecteurAnnuler).click();
            }
        } else if (cible.hasAttribute("data-revenir-selection")) {
            revenirSelection();
        } else if (cible.hasAttribute("data-reprendre-confirmation") && attente) {
            confirmer(attente, false);
        }
    }, {signal});

    async function initialiser() {
        try {
            cleCrypto = await cleConfirmationClassique(page.dataset.cleConfirmation);
            attente = await lireConfirmationClassique(compte, cleCrypto);
            if (signal.aborted) return;
            stockageLisible = true;
            if (attente) {
                urlConfirmer(attente.url);
                voirAttente(`Vérifiez la confirmation précédente avant une nouvelle ${nom}.`);
            }
        } catch {
            if (signal.aborted) return;
            stockageLisible = false;
            signaler(`Le navigateur ne permet pas de retrouver la confirmation. La ${nom} est indisponible.`);
        }
        majEtat();
    }

    return {
        // Prévisualisation impossible : calcul ou confirmation en cours, confirmation à vérifier,
        // ou stockage de l'onglet illisible.
        occupe: () => enCours || Boolean(attente) || !stockageLisible,
        enConfirmation: () => confirmationEnCours,
        attente: () => attente,
        initialiser,
    };
}
