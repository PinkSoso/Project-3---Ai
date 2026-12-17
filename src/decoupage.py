import re


def decouper_texte(texte, taille=1000, chevauchement=200):
    """Découpe un texte en morceaux d'environ `taille` caractères,
    en coupant entre les phrases, avec un chevauchement."""
    phrases = re.split(r"(?<=[.!?])\s+", texte)
    chunks = []
    courant = []
    for phrase in phrases:
        longueur = sum(len(p) + 1 for p in courant)
        if courant and longueur + len(phrase) > taille:
            chunks.append(" ".join(courant))
            # on garde les dernières phrases pour le chevauchement
            reprise = []
            while courant and sum(len(p) + 1 for p in reprise) < chevauchement:
                reprise.insert(0, courant.pop())
            courant = reprise
        courant.append(phrase)
    if courant:
        chunks.append(" ".join(courant))
    return chunks


if __name__ == "__main__":
    test = " ".join(f"Phrase numéro {i} sur la recherche en France." for i in range(60))
    morceaux = decouper_texte(test)
    print("Longueur du texte :", len(test))
    print("Nombre de chunks :", len(morceaux))
    print("Tailles :", [len(m) for m in morceaux])
    print("Fin du 1er  :", morceaux[0][-90:])
    print("Début du 2e :", morceaux[1][:90])