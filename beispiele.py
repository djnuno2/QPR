"""Lehrbeispiele zu QPR11. Python 3, ohne externe Pakete."""
import struct

# 1
def bf16_lesen(wort):
    # BF16 belegt die oberen 16 Bits eines IEEE-Float32.
    vier_bytes = (wort << 16).to_bytes(4, "big")
    return struct.unpack(">f", vier_bytes)[0]

assert bf16_lesen(0x3BE0) == 0.0068359375
assert bf16_lesen(0x3BE1) == 0.006866455078125

# 2
def lernen(beta, P, z, ziel, korrektur=0.0):
    # Eine Referenz. P beschreibt die verbleibende Unsicherheit.
    prognose = korrektur + beta * z
    faktor = P * z / (1 + P * z * z)
    beta_neu = beta + faktor * (ziel - prognose)
    P_neu = P - faktor * P * z
    return prognose, beta_neu, P_neu

vorher, beta, P = lernen(0.0, 0.25, 2.0, 1.0)
assert (vorher, beta, P) == (0.0, 0.25, 0.125)

# 3
def einpacken(zustand, start, breite, M):
    q, rest = divmod(zustand, breite)
    return q * M + start + rest

def auspacken(zustand, start, breite, M):
    q, position = divmod(zustand, M)
    assert start <= position < start + breite
    return q * breite + position - start

code = einpacken(23, 5, 4, 16)
assert code == 88
assert auspacken(code, 5, 4, 16) == 23

# 4
def differenz(wort, vorlage):
    # In das vorzeichenbehaftete 16-Bit-Intervall abbilden.
    d = (wort - vorlage + 32768) % 65536 - 32768
    return 2 * d if d >= 0 else -2 * d - 1

def wiederherstellen(code, vorlage):
    betrag = code // 2
    d = betrag if code % 2 == 0 else -betrag - 1
    return (vorlage + d) % 65536

assert differenz(0x3BE1, 0x3BE0) == 2
assert wiederherstellen(2, 0x3BE0) == 0x3BE1

# Ende
if __name__ == "__main__":
    for basis in [0, 0x3BE0, 0x8000, 0xFFFF]:
        for wort in range(65536):
            assert wiederherstellen(differenz(wort, basis), basis) == wort
    for start in range(16):
        for breite in range(1, 17 - start):
            for x in range(256):
                assert auspacken(einpacken(x,start,breite,16),start,breite,16)==x
    print("Alle Tests bestanden.")
