"use strict";

const dialogueDispo = document.getElementById("dispo-dialogue");

if (dialogueDispo?.showModal) {
    const titre = dialogueDispo.querySelector("h2");
    const contenu = dialogueDispo.querySelector("[data-contenu-dialogue]");
    const etat = dialogueDispo.querySelector("[data-etat-dialogue]");
    let declencheur;
    let controle;
    let lecture;
    let envoi = false;

    function annoncer(texte) {
        etat.textContent = texte;
        etat.hidden = !texte;
    }

    function afficherFormulaire(html) {
        const documentRecu = new DOMParser().parseFromString(html, "text/html");
        const formulaire = documentRecu.querySelector("[data-formulaire-dialogue]");
        if (!formulaire) return false;
        controle?.arreter();
        contenu.replaceChildren(formulaire);
        controle = formulaire.hasAttribute("data-modifications") ? protegerModifications(formulaire) : null;
        if (typeof activerFiltresChoix === "function") activerFiltresChoix(formulaire);
        const cible = formulaire.querySelector('[aria-invalid="true"]') ||
            formulaire.querySelector("[data-erreurs-formulaire]");
        (cible || titre).focus();
        return true;
    }

    function fermer() {
        if (!envoi && (!controle || controle.quitter())) dialogueDispo.close();
    }

    dialogueDispo.addEventListener("cancel", evenement => { evenement.preventDefault(); fermer(); });
    dialogueDispo.addEventListener("close", () => {
        lecture?.abort();
        controle?.arreter();
        controle = null;
        contenu.replaceChildren();
        (declencheur?.getClientRects().length ? declencheur : declencheur?.closest("details")?.querySelector("summary"))?.focus();
    });
    dialogueDispo.addEventListener("click", evenement => {
        if (evenement.target.closest("[data-fermer-composant]")) {
            evenement.preventDefault();
            fermer();
        }
    });

    document.addEventListener("click", async evenement => {
        const lien = evenement.target.closest("a[data-ouvrir-dialogue]");
        if (!lien || evenement.defaultPrevented || evenement.button !== 0 ||
            evenement.ctrlKey || evenement.shiftKey || evenement.altKey || evenement.metaKey) return;
        evenement.preventDefault();
        declencheur = lien;
        titre.textContent = lien.textContent.trim();
        dialogueDispo.dataset.variante = lien.dataset.ouvrirDialogue;
        dialogueDispo.showModal();
        titre.focus();
        annoncer("Chargement du formulaire…");
        const annulation = new AbortController();
        lecture = annulation;
        try {
            const reponse = await fetch(lien.href, {signal: annulation.signal, cache: "no-store"});
            const html = await reponse.text();
            if (annulation.signal.aborted) return;
            if (!reponse.ok || !afficherFormulaire(html)) {
                dialogueDispo.close();
                location.assign(lien.href);
                return;
            }
            annoncer("");
        } catch {
            if (!annulation.signal.aborted) {
                annoncer("Le formulaire n’a pas pu être chargé.");
                const repli = document.createElement("a");
                repli.textContent = "Ouvrir la page du formulaire";
                repli.href = lien.href;
                contenu.replaceChildren(repli);
            }
        }
    });

    dialogueDispo.addEventListener("submit", async evenement => {
        const formulaire = evenement.target;
        if (!formulaire.matches("[data-formulaire-dialogue]")) return;
        evenement.preventDefault();
        if (envoi) return;
        const bouton = evenement.submitter;
        const donnees = new FormData(formulaire, bouton);
        envoi = true;
        if (bouton) bouton.disabled = true;
        formulaire.setAttribute("aria-busy", "true");
        try {
            const reponse = await fetch(formulaire.action, {method: "POST", body: donnees, redirect: "manual"});
            if (reponse.type === "opaqueredirect") {
                controle?.arreter();
                location.assign(formulaire.dataset.apresDialogue);
                return;
            }
            if (!afficherFormulaire(await reponse.text())) {
                annoncer("Le résultat de l’enregistrement n’a pas pu être affiché. Vérifiez son état.");
            }
        } catch {
            annoncer("Le résultat de l’enregistrement est inconnu. Vérifiez son état avant de réessayer.");
        } finally {
            formulaire.removeAttribute("aria-busy");
            if (bouton) bouton.disabled = false;
            envoi = false;
        }
    });
}
