"""Check what the Riemann hypothesis says, numerically, for the first zeros.
Mirrors Mathlib's definition: zeta(s) = 0, s not a trivial zero -2(n+1), s != 1  ->  Re(s) = 1/2."""
from mpmath import mp, zeta, zetazero, nzeros, pi, log, e
mp.dps = 20

print("trivial zeros (excluded by the definition):")
for n in range(3):
    s = -2 * (n + 1)
    print(f"  zeta({s}) = {mp.nstr(zeta(s), 5)}")

print("first 10 non-trivial zeros:")
for k in range(1, 11):
    rho = zetazero(k)
    print(f"  #{k:2d}  re={mp.nstr(rho.real, 6)}  im={mp.nstr(rho.imag, 10)}  |zeta|={mp.nstr(abs(zeta(rho)), 3)}")

print("off the line, zeta is not zero at the same height:")
t = zetazero(1).imag
for sigma in (0.4, 0.5, 0.6):
    print(f"  sigma={sigma}  |zeta(sigma + i*{mp.nstr(t, 8)})| = {mp.nstr(abs(zeta(sigma + 1j * t)), 4)}")

print("how many zeros up to height T (counted) vs Riemann-von Mangoldt estimate:")
for T in (50, 100, 200):
    est = T / (2 * pi) * log(T / (2 * pi * e)) + mp.mpf(7) / 8
    print(f"  T={T}  counted={nzeros(T)}  estimate={mp.nstr(est, 4)}")

print("zeros found ON the line below T=200 vs zeros counted in the whole strip:")
k = 1
while zetazero(k + 1).imag < 200:
    k += 1
print(f"  on the line: {k}  (zero #{k} at im={mp.nstr(zetazero(k).imag, 8)}, #{k+1} at im={mp.nstr(zetazero(k+1).imag, 8)})")
print(f"  in the strip: {nzeros(200)}")
