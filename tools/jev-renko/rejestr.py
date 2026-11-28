#!/usr/bin/env python3
"""
rejestr.py — rejestr zamkniętych transakcji i licznik dnia (profil R11 2.4-trading-r3,
rejestr_transakcji.rejestr_glowny i dyscyplina_wykonania.8_limit_strat_dziennych).

Użycie:
    python rejestr.py dodaj --plik renko_rejestr.jsonl --czas "2026-11-12 22:40" \
        --instr GOLD --kier S --wejscie FIRE --kapital 5000 --wynik-pln -38.5 \
        [--entry 3878 --entry-real 3877.6 --sl 3884 --tp 3866 --rr-plan 2.0 --rr-real 1.9 \
         --ryzyko-plan 1.0 --ryzyko-real 1.1 --czas-trwania 35m --filtry "-" \
         --naruszenia "-" --uwagi "-"]
    python rejestr.py licznik --plik renko_rejestr.jsonl --dzien 2026-11-12

Otwarte pozycje (osobny plik; ryzyko do SL i łączna ekspozycja):
    python rejestr.py otwarta --otwarte renko_otwarte.jsonl --czas "2026-11-22 10:00" \
        --instr ANTHROPIC --kier L --entry 92.2 --lot 1 --wartosc-punktu 5.0 [--sl 90.1 --tp ...]
    python rejestr.py sl --otwarte renko_otwarte.jsonl --id 1 --sl 90.1
    python rejestr.py otwarte --otwarte renko_otwarte.jsonl [--kapital 5000]
    python rejestr.py zamknij --otwarte renko_otwarte.jsonl --plik renko_rejestr.jsonl --id 1 \
        --czas "2026-11-28 15:00" --wejscie wyjątek --kapital 5000 --wynik-pln -10.5 [--uwagi ...]

`wartosc-punktu` = PLN za 1 pkt przy 1 locie (jak dane.wartosc_punktu w jev_renko.py).
Ryzyko pozycji = lot × |entry − SL| × wartość punktu; pozycja bez SL ma ryzyko nieokreślone.
Pliki rejestru i otwartych pozycji zawierają dane rachunku i nie trafiają do repozytorium.
"""

import argparse
import json
import sys
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

TZ = ZoneInfo("Europe/Warsaw")
BREAKEVEN_PROC = 0.1      # |wynik| < 0,1% kapitału = transakcja neutralna [r3-C]
LIMIT_STRAT_Z_RZEDU = 2   # 2 zamknięte straty z rzędu → SESJA ZAKOŃCZONA
LIMIT_WYNIKU_DNIA = -2.6  # wynik dnia ≤ −2,6% → SESJA ZAKOŃCZONA


def pl(x, nd=1, sign=False) -> str:
    """Liczba z przecinkiem dziesiętnym (format wklejki)."""
    s = f"{x:+.{nd}f}" if sign else f"{x:.{nd}f}"
    return s.replace(".", ",")


def parse_czas(s: str) -> datetime:
    return datetime.strptime(s, "%Y-%m-%d %H:%M").replace(tzinfo=TZ)


def wczytaj(plik: Path) -> list[dict]:
    if not plik.exists():
        return []
    return [json.loads(line) for line in plik.read_text(encoding="utf-8").splitlines()
            if line.strip()]


def licznik_dnia(wpisy: list[dict], dzien: str, do_czasu: datetime | None = None) -> dict:
    """Straty z rzędu i wynik dnia (%) dla dnia kalendarzowego Europe/Warsaw.
    Strata ≤ −0,1% zwiększa licznik, zysk ≥ 0,1% go zeruje, breakeven nic nie zmienia."""
    dnia = sorted((w for w in wpisy if w["czas"].startswith(dzien)), key=lambda w: w["czas"])
    if do_czasu is not None:
        dnia = [w for w in dnia if parse_czas(w["czas"]) <= do_czasu]
    straty, wynik = 0, 0.0
    for w in dnia:
        p = w["wynik_proc"]
        wynik += p
        if p <= -BREAKEVEN_PROC:
            straty += 1
        elif p >= BREAKEVEN_PROC:
            straty = 0
    zakonczona = straty >= LIMIT_STRAT_Z_RZEDU or wynik <= LIMIT_WYNIKU_DNIA
    return {"dzien": dzien, "transakcje": len(dnia), "straty_z_rzedu": straty,
            "wynik_proc": round(wynik, 3), "sesja_zakonczona": zakonczona}


def wklejka(w: dict) -> str:
    c = parse_czas(w["czas"])
    rr = (f"RR 1:{pl(w['rr_plan'])}→1:{pl(w['rr_real'])}"
          if w.get("rr_plan") is not None and w.get("rr_real") is not None else "RR —")
    ry = (f"ryzyko {pl(w['ryzyko_plan'])}%→{pl(w['ryzyko_real'])}%"
          if w.get("ryzyko_plan") is not None and w.get("ryzyko_real") is not None
          else "ryzyko —")
    lk = w["licznik_po"]
    uwagi = "; ".join(x for x in (w.get("uwagi"), w.get("naruszenia") and
                                  f"naruszenie: {w['naruszenia']}") if x and x != "-")
    return (f"REJESTR │ #{w['id']} │ {c:%d.%m %H:%M} │ {w['instrument']} │ {w['kierunek']} │ "
            f"wejście: {w['wejscie']} │ {rr} │ {ry} │ wynik {pl(w['wynik_pln'], 2, True)} PLN "
            f"({pl(w['wynik_proc'], 1, True)}%) │ czas {w.get('czas_trwania') or '—'} │ "
            f"filtry: {w.get('filtry') or '—'} │ licznik: {lk['straty_z_rzedu']}/"
            f"{pl(lk['wynik_proc'], 1, True)}% │ uwagi: {uwagi or '—'}")


def dodaj(a) -> None:
    plik = Path(a.plik)
    wpisy = wczytaj(plik)
    parse_czas(a.czas)  # walidacja formatu
    if a.kapital <= 0:
        sys.exit("--kapital musi być dodatni")
    w = {
        "id": max((x["id"] for x in wpisy), default=0) + 1,
        "czas": a.czas, "instrument": a.instr, "kierunek": a.kier, "wejscie": a.wejscie,
        "entry": a.entry, "entry_real": a.entry_real, "sl": a.sl, "tp": a.tp,
        "rr_plan": a.rr_plan, "rr_real": a.rr_real,
        "ryzyko_plan": a.ryzyko_plan, "ryzyko_real": a.ryzyko_real,
        "wynik_pln": a.wynik_pln, "wynik_proc": round(a.wynik_pln / a.kapital * 100, 3),
        "kapital": a.kapital, "czas_trwania": a.czas_trwania, "filtry": a.filtry,
        "naruszenia": a.naruszenia, "uwagi": a.uwagi,
    }
    w["licznik_po"] = licznik_dnia(wpisy + [w], a.czas[:10])
    with plik.open("a", encoding="utf-8") as f:
        f.write(json.dumps(w, ensure_ascii=False) + "\n")
    print(wklejka(w))
    if w["licznik_po"]["sesja_zakonczona"]:
        print("SESJA ZAKOŃCZONA – zakaz nowych wejść do 00:00 Europe/Warsaw "
              "(dozwolone warianty 4, 5, 6).")


def ryzyko_pozycji(o: dict) -> float | None:
    """PLN do SL (None, gdy brak SL)."""
    if o.get("sl") is None:
        return None
    return round(o["lot"] * abs(o["entry"] - o["sl"]) * o["wartosc_punktu"], 2)


def ekspozycja(otwarte: list[dict], kapital: float | None = None,
               instrument: str | None = None) -> dict:
    """Łączne ryzyko otwartych pozycji do SL (opcjonalnie dla jednego instrumentu)."""
    poz = [o for o in otwarte if instrument is None or o["instrument"] == instrument]
    bez_sl = [o["id"] for o in poz if o.get("sl") is None]
    pln = round(sum(ryzyko_pozycji(o) or 0 for o in poz), 2)
    return {"pozycje": len(poz), "ryzyko_pln": pln, "bez_sl": bez_sl,
            "ryzyko_proc": round(pln / kapital * 100, 3) if kapital else None}


def zapisz(plik: Path, wpisy: list[dict]) -> None:
    plik.write_text("".join(json.dumps(w, ensure_ascii=False) + "\n" for w in wpisy),
                    encoding="utf-8")


def opis_otwartej(o: dict, kapital: float | None) -> str:
    r = ryzyko_pozycji(o)
    if r is None:
        ry = "ryzyko NIEOKREŚLONE (brak SL)"
    else:
        ry = f"ryzyko do SL {pl(r, 2)} PLN" + (f" ({pl(r / kapital * 100, 2)}%)" if kapital else "")
    return (f"OTWARTA │ #{o['id']} │ od {parse_czas(o['czas']):%d.%m %H:%M} │ {o['instrument']} │ "
            f"{o['kierunek']} │ entry {o['entry']} │ lot {o['lot']} │ SL {o.get('sl') or '—'} │ "
            f"TP {o.get('tp') or '—'} │ {ry}")


def otwarta(a) -> None:
    plik = Path(a.otwarte)
    wpisy = wczytaj(plik)
    parse_czas(a.czas)
    if a.lot <= 0 or a.wartosc_punktu <= 0:
        sys.exit("--lot i --wartosc-punktu muszą być dodatnie")
    if a.sl is not None and (a.kier == "L" and a.sl >= a.entry or a.kier == "S" and a.sl <= a.entry):
        sys.exit(f"SL {a.sl} po złej stronie entry {a.entry} dla kierunku {a.kier}")
    o = {"id": max((x["id"] for x in wpisy), default=0) + 1, "czas": a.czas,
         "instrument": a.instr, "kierunek": a.kier, "entry": a.entry, "lot": a.lot,
         "wartosc_punktu": a.wartosc_punktu, "sl": a.sl, "tp": a.tp, "uwagi": a.uwagi}
    zapisz(plik, wpisy + [o])
    print(opis_otwartej(o, None))


def ustaw_sl(a) -> None:
    plik = Path(a.otwarte)
    wpisy = wczytaj(plik)
    o = next((x for x in wpisy if x["id"] == a.id), None)
    if o is None:
        sys.exit(f"brak otwartej pozycji #{a.id}")
    if o["kierunek"] == "L" and a.sl >= o["entry"] or o["kierunek"] == "S" and a.sl <= o["entry"]:
        print(f"Uwaga: SL {a.sl} po stronie zysku względem entry {o['entry']} (stop chroniący zysk).")
    o["sl"] = a.sl
    zapisz(plik, wpisy)
    print(opis_otwartej(o, None))


def lista_otwartych(a) -> None:
    wpisy = wczytaj(Path(a.otwarte))
    for o in wpisy:
        print(opis_otwartej(o, a.kapital))
    e = ekspozycja(wpisy, a.kapital)
    proc = f" ({pl(e['ryzyko_proc'], 2)}%)" if e["ryzyko_proc"] is not None else ""
    bez = f" │ bez SL: #{', #'.join(map(str, e['bez_sl']))}" if e["bez_sl"] else ""
    if e["pozycje"] and len(e["bez_sl"]) == e["pozycje"]:
        ry = "NIEOKREŚLONE"
    else:
        ry = ("co najmniej " if e["bez_sl"] else "") + f"{pl(e['ryzyko_pln'], 2)} PLN{proc}"
    print(f"RAZEM │ pozycje {e['pozycje']} │ ryzyko do SL {ry}{bez}")


def zamknij(a) -> None:
    plik = Path(a.otwarte)
    wpisy = wczytaj(plik)
    o = next((x for x in wpisy if x["id"] == a.id), None)
    if o is None:
        sys.exit(f"brak otwartej pozycji #{a.id}")
    for k, v in (("instr", o["instrument"]), ("kier", o["kierunek"]), ("entry", o["entry"]),
                 ("sl", o.get("sl")), ("tp", o.get("tp"))):
        if getattr(a, k, None) is None:
            setattr(a, k, v)
    if a.ryzyko_plan is None and ryzyko_pozycji(o) is not None:
        a.ryzyko_plan = round(ryzyko_pozycji(o) / a.kapital * 100, 3)
    if a.czas_trwania is None:
        m = int((parse_czas(a.czas) - parse_czas(o["czas"])).total_seconds() // 60)
        a.czas_trwania = (f"{m // 1440}d " if m >= 1440 else "") + f"{m % 1440 // 60}h{m % 60:02d}m"
    dodaj(a)
    zapisz(plik, [x for x in wpisy if x["id"] != a.id])
    print(f"Pozycja #{a.id} usunięta z {plik}")


def _opcje_zamkniecia(d) -> None:
    for opt in ("entry", "entry-real", "sl", "tp", "rr-plan", "rr-real",
                "ryzyko-plan", "ryzyko-real"):
        d.add_argument(f"--{opt}", type=float)
    for opt in ("czas-trwania", "filtry", "naruszenia", "uwagi"):
        d.add_argument(f"--{opt}")


def main() -> None:
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    d = sub.add_parser("dodaj", help="dopisz zamkniętą transakcję")
    d.add_argument("--plik", default="renko_rejestr.jsonl")
    d.add_argument("--czas", required=True, help="zamknięcie: 'RRRR-MM-DD GG:MM' Europe/Warsaw")
    d.add_argument("--instr", required=True)
    d.add_argument("--kier", required=True, choices=["L", "S"])
    d.add_argument("--wejscie", required=True, choices=["FIRE", "wyjątek", "naruszenie"])
    d.add_argument("--kapital", type=float, required=True, help="kapitał wolny, PLN")
    d.add_argument("--wynik-pln", type=float, required=True)
    _opcje_zamkniecia(d)
    lk = sub.add_parser("licznik", help="licznik dnia")
    lk.add_argument("--plik", default="renko_rejestr.jsonl")
    lk.add_argument("--dzien", required=True, help="RRRR-MM-DD")
    ot = sub.add_parser("otwarta", help="dopisz otwartą pozycję")
    ot.add_argument("--otwarte", default="renko_otwarte.jsonl")
    ot.add_argument("--czas", required=True, help="otwarcie: 'RRRR-MM-DD GG:MM' Europe/Warsaw")
    ot.add_argument("--instr", required=True)
    ot.add_argument("--kier", required=True, choices=["L", "S"])
    ot.add_argument("--entry", type=float, required=True)
    ot.add_argument("--lot", type=float, required=True)
    ot.add_argument("--wartosc-punktu", type=float, required=True, help="PLN za 1 pkt przy 1 locie")
    ot.add_argument("--sl", type=float)
    ot.add_argument("--tp", type=float)
    ot.add_argument("--uwagi")
    sl = sub.add_parser("sl", help="ustaw / przesuń SL otwartej pozycji")
    sl.add_argument("--otwarte", default="renko_otwarte.jsonl")
    sl.add_argument("--id", type=int, required=True)
    sl.add_argument("--sl", type=float, required=True)
    ls = sub.add_parser("otwarte", help="lista otwartych pozycji i łączne ryzyko")
    ls.add_argument("--otwarte", default="renko_otwarte.jsonl")
    ls.add_argument("--kapital", type=float, help="kapitał wolny, PLN (ryzyko w %%)")
    z = sub.add_parser("zamknij", help="zamknij otwartą pozycję i dopisz ją do rejestru")
    z.add_argument("--otwarte", default="renko_otwarte.jsonl")
    z.add_argument("--plik", default="renko_rejestr.jsonl")
    z.add_argument("--id", type=int, required=True)
    z.add_argument("--czas", required=True, help="zamknięcie: 'RRRR-MM-DD GG:MM' Europe/Warsaw")
    z.add_argument("--wejscie", required=True, choices=["FIRE", "wyjątek", "naruszenie"])
    z.add_argument("--kapital", type=float, required=True, help="kapitał wolny, PLN")
    z.add_argument("--wynik-pln", type=float, required=True)
    z.add_argument("--instr")
    z.add_argument("--kier", choices=["L", "S"])
    _opcje_zamkniecia(z)
    a = ap.parse_args()
    {"dodaj": dodaj, "otwarta": otwarta, "sl": ustaw_sl, "otwarte": lista_otwartych,
     "zamknij": zamknij}.get(a.cmd, lambda a: print(json.dumps(
         licznik_dnia(wczytaj(Path(a.plik)), a.dzien), ensure_ascii=False)))(a)


if __name__ == "__main__":
    main()
