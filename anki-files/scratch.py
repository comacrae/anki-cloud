from anki.collection import Collection

col = Collection("anki-files/collection.anki2")
try:
    for deck in col.decks.all_names_and_ids():
        print(deck)
finally:
    col.close()