#!/usr/bin/env python3
import csv
import re
import sys
from pathlib import Path

try:
    import openpyxl
except ImportError:
    openpyxl = None

REF_FILE = "REF FOUR ARTICLE .xLSx"
_refaef_index = None


def load_refaef_index(base):
    global _refaef_index
    if _refaef_index is not None:
        return _refaef_index
    _refaef_index = {}
    ref_path = base / REF_FILE
    if openpyxl is None or not ref_path.exists():
        return _refaef_index
    wb = openpyxl.load_workbook(ref_path, read_only=True, data_only=True)
    ws = wb.worksheets[0]
    rows = ws.iter_rows(values_only=True)
    next(rows, None)
    for r in rows:
        if not r or len(r) < 5:
            continue
        nartef, refaef, nfouef = r[1], r[3], r[4]
        if nartef is None or nfouef is None:
            continue
        key = (str(nartef).strip(), str(nfouef).strip())
        _refaef_index[key] = str(refaef).strip() if refaef is not None else ""
    return _refaef_index


def find_col_positions(separator_line):
    return [i for i, c in enumerate(separator_line) if c in "!+"]


def slice_fields(line, positions):
    return [line[positions[i] + 1:positions[i + 1]] for i in range(len(positions) - 1)]


def parse_doc_info(lines):
    dossier_line = next((l for l in lines if l.strip().startswith("Dossier")), "")
    fournisseur_line = next((l for l in lines if l.strip().startswith("Fournisseur")), "")

    m = re.search(r"Dossier\s+(\S+)\s+du\s+(\S+)\s+pour livraison le\s+(\S+)", dossier_line)
    numero_dossier = m.group(1) if m else ""
    date_dossier = m.group(2) if m else ""

    m = re.search(r"Fournisseur\s+(\S+)", fournisseur_line)
    code_fournisseur = m.group(1).lstrip("0") if m else ""

    return code_fournisseur, numero_dossier


def parse_file(path, refaef_index):
    lines = path.read_text(encoding="utf-8").splitlines()

    sep_indices = [i for i, l in enumerate(lines) if l.startswith("!---------+")]
    if not sep_indices:
        raise ValueError("Aucun separateur de tableau trouve")

    first_sep = sep_indices[0]
    positions = find_col_positions(lines[first_sep])

    code_line = slice_fields(lines[first_sep - 3], positions)
    enseigne_line = slice_fields(lines[first_sep - 1], positions)

    code_fournisseur, numero_dossier = parse_doc_info(lines)

    fixed_cols = ["Article", "Designation", "PCB\nSPCB", "Unite"]
    store_cols = []
    for code, ens in zip(code_line[4:], enseigne_line[4:]):
        code = code.strip()
        ens = ens.strip()
        if not code and not ens:
            continue
        label = f"{code} {ens}".strip() if code else ens
        if not label:
            continue
        store_cols.append(label)

    tail_cols = ["Code reference fournisseur", "Code Four", "Numero de dossier"]
    header = fixed_cols + store_cols + tail_cols

    rows = []
    i = first_sep + 1
    while i < len(lines):
        line = lines[i]

        if line.startswith("<="):
            # debut d'une nouvelle page : on saute le bloc d'entete repete
            # jusqu'au prochain separateur de tableau (ou fin de fichier)
            next_sep = next((s for s in sep_indices if s > i), None)
            i = (next_sep + 1) if next_sep is not None else len(lines)
            continue

        if not line.startswith("!") or line.startswith("!---------+"):
            i += 1
            continue
        if len(line) < positions[-1] + 1:
            i += 1
            continue

        fields = slice_fields(line, positions)
        article = fields[0].strip()
        if not article:
            i += 1
            continue

        designation = fields[1].strip().replace(",", ".")
        pcb = fields[2].strip()
        unite_colis = fields[3].strip()
        values_colis = [f.strip() for f in fields[4:4 + len(store_cols)]]

        next_fields = slice_fields(lines[i + 1], positions) if i + 1 < len(lines) else None
        pcb2 = next_fields[2].strip() if next_fields else ""
        unite_uc = next_fields[3].strip() if next_fields else ""
        values_uc = [f.strip() for f in next_fields[4:4 + len(store_cols)]] if next_fields else [""] * len(store_cols)

        refaef = refaef_index.get((article, code_fournisseur), "")

        rows.append([article, designation, pcb, unite_colis] + values_colis
                     + [refaef, code_fournisseur, numero_dossier])
        rows.append(["", "", pcb2, unite_uc] + values_uc
                     + ["", "", ""])

        i += 2

    return header, rows


def main():
    base = Path(__file__).parent
    out_folder = base / "csv_genere"

    if len(sys.argv) > 1:
        files = [Path(p) for p in sys.argv[1:]]
    else:
        folder = base / "a_traiter"
        files = sorted(folder.glob("*.txt"))

    if not files:
        print("Aucun fichier .txt a traiter.")
        return

    out_folder.mkdir(exist_ok=True)
    refaef_index = load_refaef_index(base)

    for f in files:
        try:
            header, rows = parse_file(f, refaef_index)
        except Exception as e:
            print(f"ERREUR: {f.name} -> {e}")
            continue
        out_path = out_folder / (f.stem + ".csv")
        with out_path.open("w", newline="", encoding="utf-8") as out:
            writer = csv.writer(out, delimiter=";")
            writer.writerow(header)
            writer.writerows(rows)
        print(f"OK: {f.name} -> csv_genere/{out_path.name}")


if __name__ == "__main__":
    main()
