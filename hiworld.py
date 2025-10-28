text = "Hallo, dies ist ein Beispieltext."

with open("ausgabe.txt", "w", encoding="utf-8") as f:
    f.write(text)