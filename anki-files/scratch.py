from anki.collection import Collection

col = Collection("anki-files/collection.anki2")
deck_name = "System Design"
try:
    did = col.decks.id_for_name(deck_name)
    if did is None:
        raise RuntimeError(f"Deck Id for name {deck_name} none")
    col.decks.select(did)  # select deck with current id
    new, learning, review = col.sched.counts()
    print(f"New: {new} Learning: {learning} Review: {review}")
    first_card = col.sched.getCard()
    if first_card is not None:
        print(first_card.question())
        print(first_card.answer())
        col.sched.answerCard(first_card, 3)

    second_card = col.sched.getCard()
    if second_card is not None:
        print(second_card.question())
        assert first_card.id != second_card.id
        note = second_card.note()
        print(note["Question"])


finally:
    col.close()
