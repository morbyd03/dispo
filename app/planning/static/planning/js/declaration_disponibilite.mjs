import {afficherHeure, lireHeure} from "./composition_hebdomadaire.mjs";
import {libelleDate, monterSelecteurRoues} from "./selecteur_roues.mjs";
import {cleConfirmationClassique, lireConfirmationClassique, ecrireConfirmationClassique,
    effacerConfirmationClassique, confirmationHebdomadaireEnCours, confirmationClassiqueEnCours}
    from "./confirmation_classique.mjs";

export function monterDeclaration(page, {fermer, succes} = {}) {
    const cycle = new AbortController();
    const {signal} = cycle;
    const entete = page.querySelector("[data-entete-declaration]");
    const fermetureRoues = [];
    const protection = fermer && window.protegerModifications(page);
    const compte = document.body.dataset.compteBrouillon;
    const formulaire = page.querySelector("[data-formulaire-declaration]");
    const apercu = page.querySelector("[data-zone-apercu]");
    const endpoint = page.dataset.urlConfirmer;
    const erreurs = formulaire?.querySelector("[data-erreurs-declaration]");
    const duree = formulaire?.querySelector("[data-duree-declaration]");
    const enregistrer = formulaire?.querySelector("[data-enregistrer-declaration]");
    const bornes = [...page.querySelectorAll("[data-borne]")];
    const retour = page.querySelector(".declaration-actions a, [data-retour-declaration]")?.href;
    const soumission = formulaire ?? apercu.querySelector("form");
    let enCours = false, confirmationEnCours = false;
    let attente = null;
    let stockageLisible = false;
    let cleCrypto;
    let mesure;
    let version = 0;
    let minuteHorloge = null;

    // G17 : sur mobile, les bornes s'ouvrent dans le sélecteur à trois roues ; la saisie au
    // clavier reste disponible en alternative repliée. Le PC garde sa saisie actuelle.
    const dialogueRoues = page.querySelector("[data-selecteur-roues]");
    const selecteurRoues = formulaire && dialogueRoues
        ? monterSelecteurRoues(dialogueRoues, {aujourdhui: page.dataset.aujourdHui, fuseau: page.dataset.fuseau || "Europe/Paris"})
        : null;
    const heures = bornes.map(borne => borne.querySelector('input[type="text"]'));
    const dates = bornes.map(borne => borne.querySelector('input[type="date"]'));
    const parts = () => heures.map((champ, index) => lireHeure(champ.value, index === 1));
    const formatDate = new Intl.DateTimeFormat("fr-FR", {dateStyle: "short", timeZone: "UTC"});

    function csrf() {
        return (formulaire ?? apercu.querySelector("form"))?.elements.csrfmiddlewaretoken.value ?? "";
    }

    function urlConfirmer(url) {
        const cible = new URL(url, location.href);
        if (cible.origin !== location.origin || cible.pathname !== endpoint || cible.hash) throw new Error("Destination invalide");
        return cible;
    }

    function fermerSelecteurs() {
        fermetureRoues.forEach(fermerRoue => fermerRoue());
        for (const borne of bornes) {
            borne.querySelector("[data-mini-calendrier]").dispatchEvent(new Event("calendrier:fermer"));

        }
    }

    function majChamps() {
        if (!formulaire) return;
        if (enCours || attente || !stockageLisible) enregistrer.disabled = true;
        formulaire.setAttribute("aria-busy", String(enCours));
        formulaire.inert = enCours;
    }

    function messageOrdinaire(message) {
        if (erreurs && !formulaire.hidden) erreurs.textContent = message;
        else {
            const texte = document.createElement("p");
            texte.setAttribute("role", "alert");
            texte.textContent = message;
            apercu.prepend(texte);
        }
    }

    function paquet(html, selecteur) {
        return new DOMParser().parseFromString(html, "text/html").querySelector(selecteur);
    }

    function voirApercu(contenu) {
        if (formulaire) {
            fermerSelecteurs();
            formulaire.hidden = true;
            entete.hidden = true;
            formulaire.setAttribute("data-previsualisation", "");
            formulaire.dispatchEvent(new Event("change"));
            if (!attente) {
                const revenir = document.createElement("button");
                revenir.type = "button";
                revenir.dataset.revenirSaisie = "";
                revenir.className = "dispo-bouton dispo-bouton-neutre";
                revenir.textContent = "Revenir à la saisie";
                const actions = contenu.querySelector("[data-actions-apercu]");
                if (actions) actions.insertBefore(revenir, actions.querySelector("[data-annuler-declaration]"));
                else contenu.append(revenir);
            }
        }
        apercu.replaceChildren(contenu);
        apercu.hidden = false;
        page.dispatchEvent(new Event("saisie:actualiser"));
        const titre = apercu.querySelector("h1, h2");
        nommerModale(titre);
        titre?.focus({preventScroll: true});
        apercu.scrollIntoView({block: "nearest"});
    }

    function voirAttente(message) {
        const contenu = document.createElement("div");
        const titre = document.createElement("h1");
        titre.tabIndex = -1;
        titre.textContent = "Confirmation à vérifier";
        const avertissement = document.createElement("p");
        avertissement.setAttribute("role", "status");
        avertissement.textContent = message;
        const reprise = document.createElement("button");
        reprise.type = "button";
        reprise.dataset.reprendreConfirmation = "";
        reprise.className = "dispo-bouton dispo-bouton-principal";
        reprise.textContent = "Vérifier le résultat";
        contenu.append(titre, avertissement, reprise);
        if (!formulaire) {
            // Le formulaire de suppression autonome porte le jeton de la page.
            const jeton = csrf();
            const support = document.createElement("form");
            support.setAttribute("data-previsualisation", "");
            const champ = document.createElement("input");
            champ.name = "csrfmiddlewaretoken";
            champ.value = jeton;
            support.hidden = true;
            support.append(champ);
            contenu.append(support);
        }
        if (retour) {
            const sortie = document.createElement("a");
            sortie.className = "dispo-bouton dispo-bouton-neutre";
            sortie.href = retour;
            sortie.textContent = "Fermer";
            sortie.dataset.annulerDeclaration = "";
            contenu.append(sortie);
        }
        voirApercu(contenu);
    }

    async function confirmer(envoi, premiere) {
        if (enCours || signal.aborted) return;
        let url;
        enCours = confirmationEnCours = true;
        majChamps();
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
            majChamps();
            validation();
            messageOrdinaire("Aucun envoi effectué. Vérifiez le stockage de cet onglet ou la confirmation déjà en cours.");
            return;
        }

        attente = envoi;
        const jeton = csrf();
        const bouton = apercu.querySelector("button");
        if (bouton) bouton.disabled = true;
        try {
            const reponse = await fetch(url, {
                method: "POST", redirect: "error", cache: "no-store",
                headers: {"Accept": "application/json", "X-Requested-With": "XMLHttpRequest",
                          "X-Dispo-Affichage": fermer ? "modale" : "page"},
                body: new URLSearchParams({
                    csrfmiddlewaretoken: jeton, parcours: "classique",
                    preuve: envoi.preuve, automatique: envoi.automatique ? "1" : "0",
                    // Reprise d'une copie confirmée avec l'accusé de décalage (lot E, Q4).
                    ...(envoi.accuseDecalage ? {accuse_decalage: "1"} : {}),
                }),
            });
            if (reponse.status === 200 && reponse.headers.get("Content-Type")?.includes("application/json")) {
                const resultat = await reponse.json();
                if (resultat.etat !== "confirme" || typeof resultat.retour !== "string" ||
                    !resultat.retour.startsWith("/") || resultat.retour.startsWith("//")) throw new Error();
                effacerConfirmationClassique(compte);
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
            if (reponse.status === 403 && reponse.headers.get("Content-Type")?.includes("application/json")) {
                const resultat = await reponse.json();
                if (resultat.etat === "acces_refuse" && premiere) {
                    effacerConfirmationClassique(compte);
                    attente = null;
                    revenirSaisie();
                    messageOrdinaire("Enregistrement refusé. Vos droits ou le contexte de la confirmation ont changé.");
                    return;
                }
            }
            throw new Error();
        } catch {
            voirAttente("Résultat inconnu. Vérifiez la même confirmation. Si la session a expiré, reconnectez-vous avec le même compte.");
        } finally {
            enCours = confirmationEnCours = false;
            if (!signal.aborted) {
                majChamps();
                validation();
            }
        }
    }

    function revenirSaisie() {
        if (!formulaire) return;
        formulaire.hidden = false;
        entete.hidden = false;
        nommerModale(entete.querySelector("h1"));
        formulaire.removeAttribute("data-previsualisation");
        formulaire.dispatchEvent(new Event("change"));
        apercu.hidden = true;
        apercu.replaceChildren();
        page.dispatchEvent(new Event("saisie:actualiser"));
        validation();
        heures[0].focus({preventScroll: true});
    }

    async function preparer(url, corps) {
        if (enCours || attente || signal.aborted) return;
        enCours = true;
        majChamps();
        try {
            const reponse = await fetch(url, {
                method: corps ? "POST" : "GET",
                body: corps, signal, redirect: "error", cache: "no-store",
                headers: {"Accept": "text/html", "X-Requested-With": "XMLHttpRequest"},
            });
            if (!reponse.ok) throw new Error();
            const html = await reponse.text();
            if (signal.aborted) return;
            const contenu = paquet(html, "[data-apercu-declaration]");
            if (contenu?.hasAttribute("data-direct")) {
                const confirmation = contenu.querySelector("form");
                if (!confirmation?.elements.preuve.value) throw new Error();
                enCours = false;
                await confirmer({url: confirmation.action, preuve: confirmation.elements.preuve.value, automatique: true}, true);
                return;
            }
            if (contenu) {
                voirApercu(contenu);
            } else {
                const serveur = paquet(html, "[data-erreurs-declaration]");
                if (!serveur?.textContent.trim()) throw new Error();
                erreurs.replaceChildren(...serveur.childNodes);
            }
        } catch {
            if (!signal.aborted) messageOrdinaire("La vérification n’a pas abouti. La saisie est conservée. Vérifiez la connexion et la session.");
        } finally {
            enCours = false;
            if (!signal.aborted) {
                majChamps();
                if (apercu.hidden) validation();
            }
        }
    }

    page.addEventListener("submit", evenement => {
        const cible = evenement.target;
        if (cible === formulaire) {
            evenement.preventDefault();
            fermerSelecteurs();
            if (!enregistrer.disabled) preparer(formulaire.action, new FormData(formulaire));
        } else if (apercu.contains(cible) && cible.hasAttribute("data-confirmer-declaration")) {
            evenement.preventDefault();
            if (attente) return;
            confirmer({url: cible.action, preuve: cible.elements.preuve.value, automatique: false}, true);
        }
    });

    page.addEventListener("click", evenement => {
        if (evenement.button || evenement.metaKey || evenement.ctrlKey || evenement.altKey || evenement.shiftKey) return;
        const cible = evenement.target.closest("button, a");
        if (fermer && cible?.hasAttribute("data-annuler-declaration")) {
            evenement.preventDefault();
            fermer();
            return;
        }
        if (cible?.hasAttribute("data-reprendre-confirmation")) confirmer(attente, false);
        if (cible?.hasAttribute("data-revenir-saisie")) revenirSaisie();
        if (cible?.hasAttribute("data-supprimer-declaration")) {
            evenement.preventDefault();
            fermerSelecteurs();
            preparer(cible.href);
        }
    });

    function libelleDuree(secondes) {
        const entieres = Math.floor(secondes);
        const heures = Math.floor(entieres / 3600);
        const minutes = Math.floor(entieres / 60) % 60;
        const reste = entieres % 60;
        return "Durée réelle · " + ([heures && heures + " h", minutes && minutes + " min", reste && reste + " s"]
            .filter(Boolean).join(" ") || "< 1 s");
    }

    function validation() {
        if (!formulaire || signal.aborted) return;
        const numero = ++version;
        clearTimeout(mesure);
        enregistrer.disabled = true;
        duree.hidden = true;
        const [debut, fin] = parts();
        if (attente || enCours || !stockageLisible || debut === null || fin === null ||
            dates.some(champ => !champ.value || !champ.validity.valid) ||
            !formulaire.querySelector('input[name="statut"]:checked')) return;
        mesure = setTimeout(async () => {
            const corps = new FormData(formulaire);
            corps.set("mesurer", "1");
            try {
                const reponse = await fetch(formulaire.action, {
                    method: "POST", body: corps, signal, cache: "no-store", redirect: "error",
                    headers: {"Accept": "application/json", "X-Requested-With": "XMLHttpRequest"},
                });
                const resultat = await reponse.json();
                if (signal.aborted || numero !== version || enCours || attente) return;
                if (reponse.ok && Number.isFinite(resultat.secondes) && resultat.secondes > 0) {
                    duree.textContent = libelleDuree(resultat.secondes)
                        + (resultat.debut_rabattu ? " · Le début tient compte de l’heure actuelle." : "");
                    duree.hidden = false;
                    enregistrer.disabled = false;
                    minuteHorloge = resultat.debut_rabattu ? Math.floor(Date.now() / 60000) : null;
                } else if (reponse.status === 422 && typeof resultat.erreur === "string") {
                    duree.textContent = resultat.erreur;
                    duree.hidden = false;
                }
            } catch {
                if (signal.aborted || numero !== version) return;
                duree.textContent = "Vérification indisponible. Vérifiez votre connexion ou votre session.";
                duree.hidden = false;
            }
        }, 160);
    }

    function dateDecalee(iso, pas) {
        const repere = new Date(iso + "T00:00:00Z");
        repere.setUTCDate(repere.getUTCDate() + pas);
        const annee = repere.getUTCFullYear();
        return annee >= 1 && annee <= 9999 ? repere.toISOString().slice(0, 10) : null;
    }

    function relierBorne(borne, index) {
        const date = dates[index], heure = heures[index];
        const calendrier = borne.querySelector("[data-mini-calendrier]");
        const commandeDate = borne.querySelector('[aria-controls="' + calendrier.id + '"]');
        const commandeHeure = borne.querySelector("[data-ouvrir-roues]");
        const roues = borne.querySelector("[data-roues]");
        const cadrans = [...roues.querySelectorAll("[data-roue]")];
        const pas = [60, 1];
        let valeur = null;
        commandeDate.hidden = commandeHeure.hidden = false;
        date.hidden = true;
        date.required = false;
        date.labels[0].htmlFor = commandeDate.id;

        function afficherDate() {
            const libelle = date.value ? formatDate.format(new Date(date.value + "T00:00:00Z")) : "Choisir";
            commandeDate.querySelector("[data-date-affichee]").textContent = libelle;
            commandeDate.setAttribute("aria-label", (index === 0 ? "Date de début · " : "Date de fin · ") + libelle);
        }

        for (const champ of dates) champ.addEventListener("input", afficherDate);
        afficherDate();

        function modifierDate() {
            if (index === 0 && date.value && (!dates[1].value || date.value > dates[1].value)) dates[1].value = date.value;
            date.dispatchEvent(new Event("input", {bubbles: true}));
        }

        commandeDate.addEventListener("click", () => {
            if (!calendrier.hidden) return;
            fermerSelecteurs();
            calendrier.dispatchEvent(new CustomEvent("calendrier:ancre", {detail: date.value || page.dataset.aujourdHui}));
        }, {capture: true});
        calendrier.addEventListener("calendrier:choisir-date", evenement => {
            evenement.preventDefault();
            date.value = evenement.detail;
            modifierDate();
        });
        if (index === 0) date.addEventListener("change", modifierDate);
        heure.addEventListener("blur", () => {
            const minute = lireHeure(heure.value, index === 1);
            if (minute !== null) heure.value = afficherHeure(minute);
        });

        function decaler(nombre) {
            const total = valeur + nombre;
            const jour = Math.floor(total / 1440);
            if (jour) {
                const resultat = dateDecalee(date.value || page.dataset.aujourdHui, jour);
                if (!resultat) return colonnes.forEach(colonne => colonne.centrer());
                date.value = resultat;
                modifierDate();
            }
            valeur = (total % 1440 + 1440) % 1440;
            heure.value = afficherHeure(valeur);
            heure.dispatchEvent(new Event("input", {bubbles: true}));
            colonnes.forEach(colonne => colonne.centrer());
        }

        function stabiliser() {
            const changement = colonnes.reduce((total, colonne) => total + colonne.ecart(), 0);
            if (changement) decaler(changement);
        }

        const colonnes = cadrans.map((roue, numero) => {
            const taille = numero === 0 ? 24 : 60;
            const fragment = document.createDocumentFragment();
            for (let ligne = 0; ligne < taille * 3; ligne++) {
                const chiffre = document.createElement("div");
                chiffre.textContent = String(ligne % taille).padStart(2, "0");
                chiffre.setAttribute("aria-hidden", "true");
                fragment.append(chiffre);
            }
            roue.append(fragment);
            let ancre, delai;
            const hauteur = () => roue.firstElementChild.offsetHeight;
            const centrer = () => {
                clearTimeout(delai);
                const chiffre = numero === 0 ? Math.floor(valeur / 60) % 24 : valeur % 60;
                ancre = taille + chiffre;
                roue.scrollTop = ancre * hauteur();
                roue.setAttribute("aria-valuenow", chiffre);
            };
            const ecart = () => hauteur() ? (Math.round(roue.scrollTop / hauteur()) - ancre) * pas[numero] : 0;
            roue.addEventListener("scroll", () => {
                clearTimeout(delai);
                delai = setTimeout(() => { if (!roues.hidden && !signal.aborted) stabiliser(); }, 130);
            }, {passive: true});
            signal.addEventListener("abort", () => clearTimeout(delai), {once: true});
            roue.addEventListener("click", evenement => {
                const ligne = [...roue.children].indexOf(evenement.target);
                if (ligne >= 0 && ligne !== ancre) decaler((ligne - ancre) * pas[numero]);
                else if (!heure.value) decaler(0);
            });
            roue.addEventListener("keydown", evenement => {
                const deplacement = {ArrowUp: 1, ArrowDown: -1, PageUp: 5, PageDown: -5}[evenement.key];
                if (!deplacement) return;
                evenement.preventDefault();
                decaler(deplacement * pas[numero]);
            });
            return {centrer, ecart};
        });

        function fermerRoue(focus = false) {
            if (roues.hidden) return;
            stabiliser();
            roues.hidden = true;
            commandeHeure.setAttribute("aria-expanded", "false");
            if (focus === true) commandeHeure.focus({preventScroll: true});
        }
        fermetureRoues.push(fermerRoue);
        commandeHeure.addEventListener("click", () => {
            if (!roues.hidden) return fermerRoue(true);
            fermerSelecteurs();
            valeur = lireHeure(heure.value, index === 1) ?? 0;
            roues.hidden = false;
            commandeHeure.setAttribute("aria-expanded", "true");
            colonnes.forEach(colonne => colonne.centrer());
            cadrans[0].focus({preventScroll: true});
        });
        document.addEventListener("pointerdown", evenement => {
            if (evenement.isPrimary && !roues.contains(evenement.target) && !commandeHeure.contains(evenement.target)) {
                fermerRoue();
            }
        }, {signal});
        page.addEventListener("keydown", evenement => {
            if (evenement.key !== "Escape" || roues.hidden) return;
            evenement.preventDefault();
            evenement.stopPropagation();
            fermerRoue(true);
        });

        if (selecteurRoues) relierRoues(borne, index, modifierDate);
    }

    // Deux commandes par borne, Date et Heure, sans champ de saisie : aucun clavier virtuel.
    function relierRoues(borne, index, modifierDate) {
        const date = dates[index], heure = heures[index], fin = index === 1;
        const nom = fin ? "Fin" : "Début";
        const commandes = document.createElement("div");
        commandes.className = "declaration-bornes-roues";
        const creer = (cle, titre, icone) => {
            const bouton = document.createElement("button");
            bouton.type = "button";
            bouton.className = "declaration-champ-roue";
            bouton.dataset.roueInitiale = cle;
            const libelle = document.createElement("span");
            libelle.className = "declaration-champ-titre";
            libelle.textContent = titre;
            const valeur = document.createElement("span");
            valeur.className = "declaration-champ-valeur";
            bouton.append(libelle, valeur, icone.cloneNode(true));
            commandes.append(bouton);
            return {bouton, valeur};
        };
        const boutonDate = creer("date", "Date", borne.querySelector(".declaration-date .dispo-icone"));
        const boutonHeure = creer("heure", "Heure", borne.querySelector("[data-ouvrir-roues] .dispo-icone"));
        borne.querySelector(".declaration-borne").after(commandes);

        function afficher() {
            const jour = date.value ? libelleDate(date.value, page.dataset.aujourdHui) : "Choisir";
            const minute = lireHeure(heure.value, fin);
            const texte = minute === null ? (heure.value ? heure.value : "--:--") : afficherHeure(minute);
            boutonDate.valeur.textContent = jour;
            boutonHeure.valeur.textContent = texte;
            boutonDate.bouton.setAttribute("aria-label", `Date de ${nom.toLowerCase()} · ${jour} · Ouvrir le sélecteur`);
            boutonHeure.bouton.setAttribute("aria-label", `Heure de ${nom.toLowerCase()} · ${minute === null ? "à choisir" : texte} · Ouvrir le sélecteur`);
        }
        for (const champ of [...dates, ...heures]) champ.addEventListener("input", afficher, {signal});
        afficher();

        for (const {bouton} of [boutonDate, boutonHeure]) {
            bouton.addEventListener("click", async () => {
                fermerSelecteurs();
                const choix = await selecteurRoues.ouvrir({
                    titre: nom, fin, declencheur: bouton, roueInitiale: bouton.dataset.roueInitiale,
                    date: date.value || page.dataset.aujourdHui, minutes: lireHeure(heure.value, fin) ?? 0,
                });
                if (!choix || signal.aborted) return;
                date.value = choix.date;
                modifierDate();
                heure.value = afficherHeure(choix.minutes);
                heure.dispatchEvent(new Event("input", {bubbles: true}));
            }, {signal});
        }
    }

    if (formulaire) {
        for (const [index, borne] of bornes.entries()) relierBorne(borne, index);
        const modeSaisie = formulaire.querySelector("[data-mode-saisie]");
        if (selecteurRoues && modeSaisie) {
            formulaire.classList.add("declaration-avec-roues");
            modeSaisie.hidden = false;
            modeSaisie.addEventListener("click", () => {
                const clavier = !formulaire.classList.contains("declaration-saisie-clavier");
                fermerSelecteurs();
                formulaire.classList.toggle("declaration-saisie-clavier", clavier);
                modeSaisie.setAttribute("aria-pressed", String(clavier));
                modeSaisie.querySelector("span").textContent = clavier ? "Utiliser le sélecteur" : "Saisir les horaires au clavier";
            }, {signal});
        }
        formulaire.addEventListener("input", () => {
            erreurs.textContent = "";
            formulaire.querySelector("[data-libelle-statut]").textContent =
                formulaire.querySelector('input[name="statut"]:checked')?.dataset.libelle ?? "";
            validation();
        });
        const minuterie = setInterval(() => {
            if (!document.hidden && !formulaire.hidden && minuteHorloge !== null &&
                minuteHorloge !== Math.floor(Date.now() / 60000)) {
                minuteHorloge = null;
                validation();
            }
        }, 15000);
        signal.addEventListener("abort", () => clearInterval(minuterie), {once: true});
        window.addEventListener("online", validation, {signal});
        document.addEventListener("visibilitychange", () => { if (!document.hidden) validation(); }, {signal});
    }

    function nommerModale(titre) {
        if (fermer && titre) page.closest("dialog").setAttribute("aria-label", titre.textContent.trim());
    }

    async function initialiser() {
        validation();
        try {
            cleCrypto = await cleConfirmationClassique(page.dataset.cleConfirmation);
            attente = await lireConfirmationClassique(compte, cleCrypto);
            if (signal.aborted) return;
            stockageLisible = true;
            if (attente) {
                urlConfirmer(attente.url);
                voirAttente("Vérifiez la confirmation précédente avant un nouvel enregistrement.");
            }
        } catch {
            if (signal.aborted) return;
            stockageLisible = false;
            messageOrdinaire("Le navigateur ne permet pas de retrouver la confirmation. L’enregistrement est indisponible.");
        }
        if (!formulaire && !attente && apercu.firstElementChild?.hasAttribute("data-direct")) {
            confirmer({url: soumission.action, preuve: soumission.elements.preuve.value, automatique: true}, true);
        }
        validation();
    }

    nommerModale(page.querySelector("h1"));
    initialiser();
    return {
        peutFermer() {
            if (confirmationEnCours) return false;
            fermerSelecteurs();
            if (attente) return window.confirm("Quitter et conserver la confirmation à vérifier dans cet onglet ?");
            return protection?.quitter() ?? true;
        },
        terminer() {
            cycle.abort();
            clearTimeout(mesure);
            protection?.arreter();
        },
    };
}

const autonome = document.querySelector("[data-declaration]");
if (autonome) monterDeclaration(autonome);
