/* Adaptateur du calendrier transitoire. La période et les données viennent du serveur. */
(() => {
    const element = document.getElementById("calendrier-personnel");
    const urlSemaine = document.getElementById("calendrier-page")?.dataset.urlSemaine;
    const mobile = urlSemaine || element?.dataset.scriptCalendrier
        ? window.matchMedia("(max-width: 800px), (max-width: 950px) and (max-height: 540px) and (orientation: landscape)")
        : null;

    if (urlSemaine) {
        let bascule = false;
        function ouvrirSemaineSurOrdinateur() {
            if (!mobile.matches && !bascule) {
                bascule = true;
                window.location.replace(urlSemaine);
            }
            return bascule;
        }
        mobile.addEventListener("change", ouvrirSemaineSurOrdinateur);
        window.addEventListener("pageshow", ouvrirSemaineSurOrdinateur);
        if (ouvrirSemaineSurOrdinateur()) return;
    }

    if (!element) return;

    const contexte = JSON.parse(document.getElementById("donnees-calendrier-personnel").textContent);
    const evenements = JSON.parse(document.getElementById("evenements-calendrier").textContent);
    const vues = {jour: "timeGridDay", semaine: "timeGridWeek", mois: "dayGridMonth"};
    const urlAjout = element.dataset.urlAjout;

    function ouvrirAjout(info) {
        if (!urlAjout) return;
        const valeur = info.dateStr || info.startStr;
        const url = new URL(urlAjout, window.location.origin);
        url.searchParams.set("date", valeur.slice(0, 10));
        url.searchParams.set("heure", info.allDay ? "08:00" : valeur.slice(11, 16));
        if (info.endStr) {
            url.searchParams.set("fin_date", info.endStr.slice(0, 10));
            url.searchParams.set("fin_heure", info.endStr.slice(11, 16));
        }
        window.location.assign(url);
    }

    let calendrier;
    function afficher() {
        if (!window.FullCalendar) return;
        if (calendrier) {
            calendrier.updateSize();
            return;
        }
        calendrier = new window.FullCalendar.Calendar(element, {
            locale: "fr",
            timeZone: contexte.fuseau,
            now: contexte.aujourd_hui,
            initialView: vues[contexte.vue],
            initialDate: contexte.ancre,
            firstDay: 1,
            allDaySlot: false,
            fixedWeekCount: false,
            selectable: Boolean(urlAjout),
            selectMirror: true,
            slotDuration: "00:30:00",
            height: "auto",
            dayMaxEvents: 3,
            headerToolbar: false,
            // Le rendu transitoire a un axe civil simple. Le détail reste
            // disponible lorsque cet axe ne peut représenter un retour d'heure.
            events: evenements.filter(e => e.end.slice(0, 19) > e.start.slice(0, 19)),
            eventDidMount(info) {
                info.el.title = info.event.title;
                info.el.setAttribute("aria-label", [info.timeText, info.event.title].filter(Boolean).join(" · "));
                if (info.view.type === "timeGridWeek" && info.event.extendedProps.codeStatut) {
                    const contenu = info.el.querySelector(".fc-event-main");
                    if (contenu) contenu.dataset.codeStatut = info.event.extendedProps.codeStatut;
                }
            },
            dateClick: ouvrirAjout,
            select: ouvrirAjout,
        });
        calendrier.render();
    }

    if (mobile) {
        let chargement;
        const charger = adresse => new Promise((ok, erreur) => {
            const script = document.createElement("script");
            script.src = adresse;
            script.onload = ok;
            script.onerror = erreur;
            document.head.append(script);
        });
        async function adapter() {
            if (!mobile.matches) return;
            try {
                chargement ??= charger(element.dataset.scriptCalendrier).then(() => charger(element.dataset.scriptLangue));
                await chargement;
                if (mobile.matches) afficher();
            } catch {
                // La liste détaillée et les actions par liens restent accessibles.
                chargement = null;
            }
        }
        mobile.addEventListener("change", adapter);
        adapter();
    } else {
        afficher();
    }
})();
