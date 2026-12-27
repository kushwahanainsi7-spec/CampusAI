import csv, json, sys

name = sys.argv[1]
path = f"results/{name}_results.csv"

with open(path, encoding="utf-8-sig", newline="") as f:
    reader = csv.DictReader(f)
    rows, fields = list(reader), reader.fieldnames

with open(f"results/{name}_raw.json", encoding="utf-8") as f:
    details = {r["id"]: r for r in json.load(f)["results"]}

def ask(text, allowed):
    while True:
        value = input(text).strip().lower()
        if value == "q":
            sys.exit("Saved. Run again to continue.")
        if value in allowed:
            return value
        print("Type only:", " / ".join(allowed))

for row in rows:
    if row["score"] in ("1", "0.5", "0") and row["hallucination"] in ("yes", "no"):
        continue
    d = details[row["id"]]
    print("\n" + "=" * 80)
    print(name.upper(), row["id"], row["difficulty"])
    print("\nQUESTION:", d["question"])
    print("\nEXPECTED (PDF page", d.get("expected_pdf_page"), "):", d["expected_answer"])
    print("\nMODEL ANSWER:", d["actual_answer"])
    print("\nPASSAGE (PDF page", d.get("source_pdf_page"), "):", d.get("source_passage"))
    row["score"] = ask("\nScore 1 / 0.5 / 0 : ", ["1", "0.5", "0"])
    row["hallucination"] = "yes" if ask("Made something up? y / n : ", ["y", "n"]) == "y" else "no"
    with open(path, "w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)

print("\nAll answers scored:", name)