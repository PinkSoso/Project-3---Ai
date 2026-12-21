import json

from recherche import rechercher


def charger_questions(chemin="eval/questions.json"):
    """Lit le jeu de questions de test."""
    with open(chemin, encoding="utf-8") as f:
        return json.load(f)


def evaluer_recherche(questions, k=3):
    """Mesure si la bonne source est dans les k extraits, et à quel rang."""
    trouvees = 0
    somme_rangs_reciproques = 0
    nb_questions = 0

    for q in questions:
        resultats = rechercher(q["question"], k=k)
        sources = [r["source"] for r in resultats]

        if not q["sources_attendues"]:
            print(f"[PIÈGE]       {q['question']}  meilleur score : {resultats[0]['score']:.3f}")
            continue

        nb_questions += 1
        rang = None
        for position, source in enumerate(sources, start=1):
            if source in q["sources_attendues"]:
                rang = position
                break

        if rang:
            trouvees += 1
            somme_rangs_reciproques += 1 / rang
            print(f"[OK rang {rang}]  {q['question']}  score : {resultats[rang - 1]['score']:.3f}")
        else:
            print(f"[RATÉ]        {q['question']}")
            print(f"              attendu : {q['sources_attendues']}")
            print(f"              obtenu  : {sources}")

    print(f"\nHit@{k} : {trouvees}/{nb_questions} = {trouvees / nb_questions:.1%}")
    print(f"MRR    : {somme_rangs_reciproques / nb_questions:.3f}")


if __name__ == "__main__":
    evaluer_recherche(charger_questions())