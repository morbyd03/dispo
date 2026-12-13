const parametres = new URLSearchParams(location.search);
const style = parametres.get('style');
const sombre = parametres.get('theme') === 'dark';
const b08 = style === 'b08';
const racine = document.documentElement;
racine.dataset.theme = b08 ? (sombre ? 'sombre' : 'clair') : (sombre ? 'dark' : 'light');
if (style === 'proposition') racine.dataset.variation = 'proposition';

const carte = document.querySelector('article');
carte.className = b08 ? 'card' : 'dispo-surface';
document.querySelector('summary').className = b08 ? 'btn secondaire' : 'dispo-bouton';

const feuille = document.createElement('link');
feuille.rel = 'stylesheet';
feuille.href = b08 ? '../mission-04-sexies-b/galerie.css' : '../../../app/planning/static/planning/css/theme.css';
feuille.addEventListener('load', () => { document.querySelector('main').hidden = false; }, {once: true});
feuille.addEventListener('error', () => {
    const message = document.createElement('p');
    message.textContent = 'La feuille de styles locale est introuvable.';
    document.body.append(message);
}, {once: true});
document.head.prepend(feuille);
