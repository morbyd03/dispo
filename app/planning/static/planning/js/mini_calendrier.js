"use strict";

(() => {
    const formatMois = new Intl.DateTimeFormat("fr-FR", {month: "long", year: "numeric", timeZone: "UTC"});
    const formatNomMois = new Intl.DateTimeFormat("fr-FR", {month: "long", timeZone: "UTC"});
    const formatMoisCourt = new Intl.DateTimeFormat("fr-FR", {month: "short", timeZone: "UTC"});
    const formatJour = new Intl.DateTimeFormat("fr-FR", {dateStyle: "full", timeZone: "UTC"});
    const preference = "dispo-mini-calendrier-replie";
    const tailleGroupeAnnees = 12;
    const derniereAnnee = 9999;
    const dernierGroupe = Math.floor((derniereAnnee - 1) / tailleGroupeAnnees);

    const depuisIso = iso => new Date(iso + "T00:00:00Z");
    const isoCivil = jour => jour.toISOString().slice(0, 10);

    function dateCivile(annee, mois, jour = 1) {
        const date = new Date(0);
        date.setUTCFullYear(annee, mois, jour);
        return date;
    }

    function decalerJour(date, pas) {
        return dateCivile(date.getUTCFullYear(), date.getUTCMonth(), date.getUTCDate() + pas);
    }

    function estValide(date) {
        const annee = date.getUTCFullYear();
        return annee >= 1 && annee <= derniereAnnee;
    }

    function monterMiniCalendrier(calendrier, signal) {
        const bouton = document.getElementById(calendrier.id + "-bouton");
        const emplacement = calendrier.parentElement;
        const supportBouton = bouton.parentElement;
        const boutonPanneau = document.getElementById(calendrier.id + "-panneau");
        const commandesMobiles = [...document.querySelectorAll(`[data-commande-mini="${calendrier.id}"]`)];
        const commandes = [bouton, ...(boutonPanneau ? [boutonPanneau] : []), ...commandesMobiles];
        const secoursMobiles = document.querySelectorAll(`[data-secours-mini="${calendrier.id}"]`);
        const secours = document.getElementById(calendrier.id + "-secours");
        const formulaire = secours?.querySelector("form");
        const saisie = calendrier.hasAttribute("data-calendrier-saisie");
        const boutonMois = calendrier.querySelector("[data-choisir-mois]");
        const boutonAnnee = calendrier.querySelector("[data-choisir-annee]");
        const libelleGroupeAnnees = calendrier.querySelector("[data-groupe-annees]");
        const choixMois = document.getElementById(calendrier.id + "-choix-mois");
        const choixAnnees = document.getElementById(calendrier.id + "-choix-annee");
        const grille = calendrier.querySelector("table");
        const corps = grille.tBodies[0];
        const precedent = calendrier.querySelector('[data-pas="-1"]');
        const suivant = calendrier.querySelector('[data-pas="1"]');
        const libelleMois = calendrier.querySelector("[data-mois-affiche]");
        const {aujourdHui, semaine} = calendrier.dataset;
        let ancre = calendrier.dataset.ancre;
        let jourReference = depuisIso(ancre);
        const finSemaine = semaine ? decalerJour(depuisIso(semaine), 6) : null;
        const destination = new URL(formulaire?.action ?? window.location.href);
        if (formulaire) destination.search = new URLSearchParams(new FormData(formulaire)).toString();
        let mois = dateCivile(jourReference.getUTCFullYear(), jourReference.getUTCMonth());
        let mode, panneau, vue = "jours", dernierDeclencheur;
        let groupeAnnees;
        let replie = false;
        try { replie = localStorage.getItem(preference) === "true"; } catch {}

        const moisAuChoix = Array.from({length: 12}, (_, numero) => {
            const date = dateCivile(2000, numero);
            const option = choixMois.appendChild(document.createElement("button"));
            option.type = "button";
            option.className = "dispo-bouton";
            option.textContent = formatMoisCourt.format(date);
            option.setAttribute("aria-label", formatNomMois.format(date));
            option.addEventListener("click", () => {
                mois = dateCivile(mois.getUTCFullYear(), numero);
                dessiner();
                afficherVue("jours").focus({preventScroll: true});
            });
            return option;
        });

        const anneesAuChoix = Array.from({length: tailleGroupeAnnees}, () => {
            const option = choixAnnees.appendChild(document.createElement("button"));
            option.type = "button";
            option.className = "dispo-bouton";
            option.addEventListener("click", () => {
                mois = dateCivile(Number(option.dataset.annee), mois.getUTCMonth());
                dessiner();
                afficherVue("mois").focus();
            });
            return option;
        });

        function dessinerAnnees() {
            const debut = Math.min(1 + groupeAnnees * tailleGroupeAnnees, derniereAnnee - tailleGroupeAnnees + 1);
            libelleMois.textContent = `Années ${debut} à ${debut + tailleGroupeAnnees - 1}`;
            libelleGroupeAnnees.textContent = `${debut}–${debut + tailleGroupeAnnees - 1}`;
            let focus = anneesAuChoix[0];
            for (const [index, option] of anneesAuChoix.entries()) {
                const annee = debut + index;
                option.dataset.annee = annee;
                option.textContent = annee;
                if (annee === mois.getUTCFullYear()) {
                    option.setAttribute("aria-current", "true");
                    focus = option;
                } else {
                    option.removeAttribute("aria-current");
                }
            }
            return focus;
        }

        function afficherJourFocus(lien) {
            corps.querySelector('[tabindex="0"]')?.setAttribute("tabindex", "-1");
            lien.tabIndex = 0;
            lien.focus({preventScroll: true});
        }

        function dessiner(isoFocus) {
            const annee = mois.getUTCFullYear();
            const numeroMois = mois.getUTCMonth();
            const lundi = decalerJour(mois, -(mois.getUTCDay() + 6) % 7);
            const dernier = dateCivile(annee, numeroMois + 1, 0);
            libelleMois.textContent = formatMois.format(mois);
            boutonMois.textContent = formatMois.format(mois);
            boutonMois.setAttribute("aria-label", `Choisir un mois · ${boutonMois.textContent}`);
            boutonAnnee.textContent = annee;
            boutonAnnee.setAttribute("aria-label", `Choisir une année · ${annee}`);
            for (const [numero, option] of moisAuChoix.entries()) {
                if (numero === numeroMois) option.setAttribute("aria-current", "true");
                else option.removeAttribute("aria-current");
            }
            synchroniserFleches();

            const lignes = document.createDocumentFragment();
            for (let debut = lundi; debut <= dernier; debut = decalerJour(debut, 7)) {
                const ligne = lignes.appendChild(document.createElement("tr"));
                for (let i = 0; i < 7; i++) {
                    const cellule = ligne.insertCell();
                    const date = decalerJour(debut, i);
                    if (!estValide(date)) continue;

                    const iso = isoCivil(date);
                    const lien = cellule.appendChild(document.createElement("a"));
                    destination.searchParams.set("date", iso);
                    lien.href = destination.href;
                    lien.dataset.date = iso;
                    lien.textContent = date.getUTCDate();
                    lien.tabIndex = -1;
                    const dansSemaine = Boolean(finSemaine && iso >= semaine && date <= finSemaine);
                    const selectionnee = iso === ancre;
                    lien.setAttribute("aria-label", [
                        formatJour.format(date), selectionnee ? "Date sélectionnée" : "",
                        dansSemaine ? "Semaine affichée" : "",
                    ].filter(Boolean).join(" · "));
                    cellule.toggleAttribute("data-semaine-affichee", dansSemaine);
                    lien.toggleAttribute("data-autre-mois", date.getUTCMonth() !== numeroMois);
                    lien.toggleAttribute("data-selectionnee", selectionnee);
                    if (iso === aujourdHui) lien.setAttribute("aria-current", "date");
                }
            }
            corps.replaceChildren(lignes);
            const choisie = isoFocus || (jourReference.getUTCMonth() === numeroMois &&
                jourReference.getUTCFullYear() === annee ? ancre : isoCivil(mois));
            const lien = corps.querySelector(`[data-date="${choisie}"]`);
            lien.tabIndex = 0;
            if (isoFocus) afficherJourFocus(lien);
        }

        function synchroniserFleches() {
            const parGroupe = vue === "annee";
            const libellePrecedent = parGroupe ? "Groupe d’années précédent" : vue === "mois" ? "Année précédente" : "Mois précédent";
            const libelleSuivant = parGroupe ? "Groupe d’années suivant" : vue === "mois" ? "Année suivante" : "Mois suivant";
            precedent.setAttribute("aria-label", libellePrecedent);
            precedent.title = libellePrecedent;
            suivant.setAttribute("aria-label", libelleSuivant);
            suivant.title = libelleSuivant;
            precedent.disabled = parGroupe ? groupeAnnees === 0
                : !estValide(decalerMois(-1));
            suivant.disabled = parGroupe ? groupeAnnees === dernierGroupe
                : !estValide(decalerMois(1));
        }

        function decalerMois(pas) {
            return dateCivile(mois.getUTCFullYear(), mois.getUTCMonth() + pas * (vue === "mois" ? 12 : 1));
        }

        function afficherVue(nouvelleVue) {
            vue = nouvelleVue;
            grille.hidden = vue !== "jours";
            choixMois.hidden = vue !== "mois";
            choixAnnees.hidden = vue !== "annee";
            boutonMois.hidden = vue !== "jours";
            boutonAnnee.hidden = vue !== "mois";
            libelleGroupeAnnees.hidden = vue !== "annee";
            boutonMois.setAttribute("aria-expanded", String(vue === "mois"));
            boutonAnnee.setAttribute("aria-expanded", String(vue === "annee"));
            if (vue === "annee") {
                groupeAnnees = Math.floor((mois.getUTCFullYear() - 1) / tailleGroupeAnnees);
                synchroniserFleches();
                return dessinerAnnees();
            }
            libelleMois.textContent = formatMois.format(mois);
            synchroniserFleches();
            if (vue === "mois") return moisAuChoix[mois.getUTCMonth()];
            return corps.querySelector('[tabindex="0"]');
        }

        function positionnerSousBouton() {
            if (mode !== "ancre" || calendrier.hidden) return;
            const support = supportBouton.getBoundingClientRect();
            const largeur = calendrier.getBoundingClientRect().width;
            const marge = parseFloat(getComputedStyle(document.documentElement).fontSize) / 2;
            const decalage = Math.min(0, document.documentElement.clientWidth - marge - support.left - largeur);
            calendrier.style.setProperty("--mini-calendrier-decalage", `${decalage}px`);
            calendrier.style.setProperty("--mini-calendrier-hauteur", `${Math.max(0, window.innerHeight - support.bottom - 2 * marge)}px`);
        }

        function ouvrir(visible) {
            calendrier.hidden = !visible;
            for (const commande of commandes) commande.setAttribute("aria-expanded", String(visible));
            if (boutonPanneau) {
                const libelle = visible ? "Replier le mini-calendrier" : "Ouvrir le mini-calendrier";
                boutonPanneau.setAttribute("aria-label", libelle);
                boutonPanneau.title = libelle;
            }
            if (visible) positionnerSousBouton();
            else afficherVue("jours");
            if (saisie) calendrier.dispatchEvent(new CustomEvent("calendrier:visibilite", {detail: visible}));
        }

        function adapter() {
            const nouveauMode = saisie ? "saisie" : getComputedStyle(emplacement).getPropertyValue("--mini-calendrier-mode").trim();
            if (mode === nouveauMode) {
                positionnerSousBouton();
                return;
            }
            mode = nouveauMode;
            panneau = mode === "panneau";
            const conteneur = mode === "ancre" ? supportBouton : emplacement;
            if (calendrier.parentElement !== conteneur) conteneur.append(calendrier);
            bouton.hidden = panneau && Boolean(boutonPanneau);
            if (boutonPanneau) boutonPanneau.hidden = !panneau;
            ouvrir(panneau && !replie);
        }

        function fermerEtRevenir() {
            ouvrir(false);
            [dernierDeclencheur, ...commandes].find(commande => commande?.getClientRects().length)?.focus();
        }

        function basculer(evenement) {
            const commande = evenement.currentTarget;
            const options = commande.closest(".calendrier-options");
            if (options) options.open = false;
            dernierDeclencheur = options ? options.querySelector("summary") : commande;
            const visible = calendrier.hidden;
            ouvrir(visible);
            if (panneau) {
                replie = !visible;
                try { localStorage.setItem(preference, String(replie)); } catch {}
            } else if (visible) {
                corps.querySelector('[tabindex="0"]').focus({preventScroll: true});
            }
        }
        for (const commande of commandes) commande.addEventListener("click", basculer);
        document.addEventListener("pointerdown", evenement => {
            if (!panneau && !calendrier.hidden && !calendrier.contains(evenement.target) &&
                !commandes.some(commande => commande.contains(evenement.target))) ouvrir(false);
        }, {signal});
        supportBouton.addEventListener("focusout", evenement => {
            if (mode === "ancre" && !calendrier.hidden && evenement.relatedTarget &&
                !supportBouton.contains(evenement.relatedTarget)) ouvrir(false);
        });
        calendrier.addEventListener("keydown", evenement => {
            if (evenement.key !== "Escape") return;
            if (saisie) {
                evenement.preventDefault();
                evenement.stopPropagation();
            }
            if (mode === "ancre" && emplacement.classList.contains("calendrier-disposition-editeur")) {
                fermerEtRevenir();
            } else if (vue !== "jours") {
                const retour = vue === "mois" ? "jours" : "mois";
                afficherVue(retour);
                (retour === "jours" ? boutonMois : boutonAnnee).focus();
            } else if (!panneau) fermerEtRevenir();
        });
        boutonMois.addEventListener("click", () => afficherVue("mois").focus());
        boutonAnnee.addEventListener("click", () => afficherVue("annee").focus());
        for (const fleche of [precedent, suivant]) {
            fleche.addEventListener("click", () => {
                const pas = Number(fleche.dataset.pas);
                if (vue === "annee") {
                    groupeAnnees += pas;
                    const choix = dessinerAnnees();
                    synchroniserFleches();
                    if (fleche.disabled) choix.focus();
                    return;
                }
                mois = decalerMois(pas);
                dessiner();
                if (fleche.disabled) (vue === "mois" ? boutonAnnee : corps.querySelector('[tabindex="0"]')).focus();
            });
        }
        corps.addEventListener("keydown", evenement => {
            const lien = evenement.target.closest("[data-date]");
            if (!lien) return;
            const date = depuisIso(lien.dataset.date);
            const lundi = (date.getUTCDay() + 6) % 7;
            const pas = {ArrowLeft: -1, ArrowRight: 1, ArrowUp: -7, ArrowDown: 7, Home: -lundi, End: 6 - lundi};
            if (!(evenement.key in pas)) return;
            evenement.preventDefault();
            const destination = decalerJour(date, pas[evenement.key]);
            if (!estValide(destination)) return;
            if (destination.getUTCMonth() === mois.getUTCMonth()) {
                afficherJourFocus(corps.querySelector(`[data-date="${isoCivil(destination)}"]`));
            } else {
                mois = dateCivile(destination.getUTCFullYear(), destination.getUTCMonth());
                dessiner(isoCivil(destination));
            }
        });
        corps.addEventListener("click", evenement => {
            const lien = evenement.target.closest("[data-date]");
            if (!lien || evenement.ctrlKey || evenement.metaKey || evenement.shiftKey || evenement.altKey) return;
            const navigation = calendrier.dispatchEvent(new CustomEvent("calendrier:choisir-date", {
                detail: lien.dataset.date, cancelable: true,
            }));
            if (!navigation) {
                evenement.preventDefault();
                if (!panneau) fermerEtRevenir();
            } else if (!panneau) ouvrir(false);
        });
        calendrier.addEventListener("calendrier:ancre", evenement => {
            ancre = calendrier.dataset.ancre = evenement.detail;
            jourReference = depuisIso(ancre);
            const garderFocus = corps.contains(document.activeElement);
            mois = dateCivile(jourReference.getUTCFullYear(), jourReference.getUTCMonth());
            dessiner(garderFocus ? ancre : undefined);
            afficherVue("jours");
        });
        if (saisie) calendrier.addEventListener("calendrier:fermer", () => ouvrir(false));
        window.addEventListener("pageshow", evenement => {
            if (evenement.persisted && !panneau) ouvrir(false);
        }, {signal});

        dessiner();
        if (secours) secours.hidden = true;
        for (const repli of secoursMobiles) repli.hidden = true;
        for (const commande of commandesMobiles) commande.hidden = false;
        adapter();
        const observateur = new ResizeObserver(adapter);
        observateur.observe(emplacement);
        if (emplacement.closest(".calendrier-avec-mois")) {
            window.addEventListener("resize", adapter, {signal});
            window.addEventListener("scroll", positionnerSousBouton, {passive: true, signal});
        }
        return observateur;
    }

    window.monterMiniCalendriers = function (racine) {
        const ecoutes = new AbortController();
        const observateurs = [...racine.querySelectorAll("[data-mini-calendrier]")]
            .map(calendrier => monterMiniCalendrier(calendrier, ecoutes.signal));
        return () => {
            ecoutes.abort();
            for (const observateur of observateurs) observateur.disconnect();
        };
    };
    window.monterMiniCalendriers(document);
})();
