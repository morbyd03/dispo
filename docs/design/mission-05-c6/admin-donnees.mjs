// Données fictives de l'espace 04. Matricules en chaînes, adresses non routables.
export const centre = 'Centre de secours de Valmont';

export const agents = [
    {matricule: '00017', nom: 'BERNARD', prenom: 'Hugo', grade: 'Lieutenant', fonctions: ['Chef de centre'], tel: '06 39 98 01 17', etat: 'actif'},
    {matricule: '00042', nom: 'MARTIN', prenom: 'Léa', grade: 'Sergente', fonctions: ['Cheffe d’agrès'], tel: '06 39 98 00 42', etat: 'actif'},
    {matricule: '00108', nom: 'PETIT', prenom: 'Inès', grade: 'Caporale', fonctions: ['Équipière'], tel: '', etat: 'actif'},
    {matricule: '00231', nom: 'ROUX', prenom: 'Karim', grade: 'Sapeur', fonctions: ['Équipier', 'Conducteur'], tel: '06 39 98 02 31', etat: 'activer'},
    {matricule: '00315', nom: 'FAURE', prenom: 'Camille', grade: 'Adjudante', fonctions: ['Gestionnaire'], tel: '06 39 98 03 15', etat: 'actif'},
    {matricule: '00402', nom: 'LEROY', prenom: 'Noé', grade: 'Caporal', fonctions: ['Conducteur'], tel: '', etat: 'actif'},
    {matricule: '00519', nom: 'GIRARD', prenom: 'Emma', grade: 'Sapeur', fonctions: [], tel: '06 39 98 05 19', etat: 'desactive'},
    {matricule: '00627', nom: 'MOREL', prenom: 'Lucas', grade: 'Sergent', fonctions: ['Chef d’agrès'], tel: '06 39 98 06 27', etat: 'actif'},
].map((agent) => ({...agent, email: `${agent.prenom.normalize('NFD').replace(/\p{M}/gu, '').toLowerCase()}.${agent.nom.toLowerCase()}@exemple.invalid`}));

export const etatsCompte = {actif: 'Actif', activer: 'À activer', desactive: 'Désactivé'};

export const moi = agents[0];

export const demande = {
    numero: 'D-2026-0148',
    agent: agents[1],
    depot: 'lundi 14 décembre 2026 à 18:42',
    elements: [
        {reference: 'Qualification · Secours routier', operation: 'Ajout', officielle: 'Non détenue', proposee: 'Détenue depuis le 2 décembre 2026'},
        {reference: 'Fonction · Conductrice', operation: 'Ajout', officielle: 'Non attribuée', proposee: 'Attribuée', blocage: 'Le permis requis n’est pas renseigné dans la fiche.'},
    ],
    commentaire: 'Attestation de stage transmise au secrétariat.',
};
