const prefixe = "dispo.confirmation-classique.1/";
const cle = compte => prefixe + compte;
const decoder = new TextDecoder();
const encoder = new TextEncoder();
const base64 = octets => btoa(Array.from(octets, octet => String.fromCharCode(octet)).join(""));
const octets = texte => Uint8Array.from(atob(texte), caractere => caractere.charCodeAt(0));

export function cleConfirmationClassique(hexadecimal, crypto = globalThis.crypto) {
    if (!/^[0-9a-f]{64}$/.test(hexadecimal)) throw new Error("Clé indisponible");
    const brute = Uint8Array.from(hexadecimal.match(/../g), valeur => parseInt(valeur, 16));
    return crypto.subtle.importKey("raw", brute, "AES-GCM", false, ["encrypt", "decrypt"]);
}

export function confirmationClassiqueEnCours(compte, stockage = sessionStorage) {
    return stockage.getItem(cle(compte)) !== null;
}

export async function lireConfirmationClassique(compte, cleCrypto, stockage = sessionStorage, crypto = globalThis.crypto) {
    const brut = stockage.getItem(cle(compte));
    if (brut === null) return null;
    if (brut.length > 24000) throw new Error("Confirmation illisible");
    const [nonce, code] = brut.split(".");
    const clair = await crypto.subtle.decrypt({name: "AES-GCM", iv: octets(nonce)}, cleCrypto, octets(code));
    const envoi = JSON.parse(decoder.decode(clair));
    if (!envoi || typeof envoi.preuve !== "string" || envoi.preuve.length > 16384 ||
        !envoi.preuve || typeof envoi.automatique !== "boolean" ||
        typeof envoi.url !== "string" || envoi.url.length > 512) throw new Error("Confirmation illisible");
    return envoi;
}

export async function ecrireConfirmationClassique(compte, envoi, cleCrypto, stockage = sessionStorage, crypto = globalThis.crypto) {
    const texte = encoder.encode(JSON.stringify(envoi));
    if (texte.length > 17000) throw new Error("Confirmation trop volumineuse");
    const nonce = crypto.getRandomValues(new Uint8Array(12));
    const code = await crypto.subtle.encrypt({name: "AES-GCM", iv: nonce}, cleCrypto, texte);
    if (confirmationClassiqueEnCours(compte, stockage)) throw new Error("Confirmation déjà en cours");
    stockage.setItem(cle(compte), base64(nonce) + "." + base64(new Uint8Array(code)));
}

export function effacerConfirmationClassique(compte, stockage = sessionStorage) {
    stockage.removeItem(cle(compte));
}

export function confirmationHebdomadaireEnCours(compte, stockage = sessionStorage) {
    for (let index = 0; index < stockage.length; index++) {
        const entree = stockage.key(index);
        if (entree?.startsWith("dispo.brouillon.1/" + compte + "/") &&
            JSON.parse(stockage.getItem(entree))?.confirmation) return true;
    }
    return false;
}
