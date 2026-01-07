from machine import ADC, Pin
import time

adc = ADC(Pin(34))
adc.atten(ADC.ATTN_11DB)
adc.width(ADC.WIDTH_12BIT)

def _ler():
    return sum(adc.read() for _ in range(5)) // 5

def mapear(v):
    if v > 3800: return None
    if v < 100: return "LEFT"
    if 300 <= v <= 420: return "UP"
    if 850 <= v <= 1050: return "DOWN"
    if 1550 <= v <= 1750: return "RIGHT"
    if 2600 <= v <= 2800: return "ENTER"
    return None

# ===============================
# TECLA POR EVENTO (menus)
# ===============================
_ultima = None
_livre = True

def tecla():
    global _ultima, _livre
    t = mapear(_ler())
    if t is None:
        _livre = True
    elif t != _ultima and _livre:
        _ultima = t
        _livre = False
        return t
    return None

# ===============================
# TECLA BRUTA (edição contínua)
# ===============================
def tecla_bruta():
    return mapear(_ler())
