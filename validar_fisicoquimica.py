from math import log

F, R, T = 96485.33212, 8.314462618, 298.15

# Caso de referencia
C_V, V_LADO, DSOC = 1.6, 1.0, 0.8
I, Q_ML_MIN, H, V_DESC = 10.0, 38.866, 3.0, 1.25
ETA_C, ETA_V = 0.95, 0.85
V_ALGAS, PROD = 10.0, 0.5
PAR, AREA, HORAS = 200.0, 0.25, 12.0

checks = []
def check(nombre, valor, ok):
    checks.append(ok)
    print(f"{'PASS' if ok else 'FAIL'} | {nombre}: {valor}")

E = lambda soc: 1.26 + 2*R*T/F*log(soc/(1-soc)) + R*T/F*log(H**2)
Ah = F*C_V*V_LADO*DSOC/3600
Wh = Ah*V_DESC
u = I/(F*C_V*(Q_ML_MIN/60000))

res_vrfb = abs((2+1+2)-(3+2)) + abs(2-2) + abs(2-2) + abs(2-2)
res_algas = abs(1-1) + abs(1.2+0.6-1.8) + abs(2.6-0.5-2.1) + abs(0.2-0.2)

M_BIO = 12.011 + 1.8*1.008 + 0.5*15.999 + 0.2*14.007
bio = V_ALGAS*PROD
co2 = bio*44.009/M_BIO
o2 = bio*1.05*31.998/M_BIO
eta_par = (bio*20)/(PAR*AREA*HORAS*3.6)

check("Balance VRFB", f"residuo={res_vrfb:.2e}", res_vrfb < 1e-12)
check("Balance algas", f"residuo={res_algas:.2e}", res_algas < 1e-12)
check("E SOC 0.1/0.5/0.9", f"{E(.1):.3f}/{E(.5):.3f}/{E(.9):.3f} V", E(.1) < E(.5) < E(.9))
check("Capacidad VRFB", f"{Ah:.2f} Ah, {Wh:.2f} Wh/L-lado", Ah > 0 and Wh > 0)
check("Utilizacion por paso", f"{u:.3f}", 0 < u <= 0.20)
check("Eficiencia ida-vuelta supuesta", f"{ETA_C*ETA_V:.3f}", 0 < ETA_C*ETA_V <= 1)
check("CO2/O2 algas", f"{co2:.2f} g CO2/d, {o2:.2f} g O2/d",
      1.6 < co2/bio < 1.9 and 1.2 < o2/bio < 1.5)
check("Eficiencia PAR", f"{eta_par:.2%}", 0 < eta_par <= 0.10)

print("\nVEREDICTO:", "CONSISTENTE" if all(checks) else "NO CONSISTENTE")
