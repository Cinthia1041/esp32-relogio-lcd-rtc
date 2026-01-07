from machine import I2C, Pin
import time
from lcd_i2c import LCD
from teclado_adc import tecla, tecla_bruta
import ds1307

# ================================
# HARDWARE
# ================================
i2c = I2C(0, scl=Pin(22), sda=Pin(21))
lcd = LCD(i2c, 0x27)  # se não ligar, troque para 0x3F
rtc = ds1307.DS1307(i2c)

# ================================
# UTILIDADES
# ================================
def wrap(v, vmin, vmax):
    if v < vmin:
        return vmax
    if v > vmax:
        return vmin
    return v

def dias_mes(m, a):
    if m in (1,3,5,7,8,10,12): return 31
    if m in (4,6,9,11): return 30
    return 29 if a % 4 == 0 else 28

# ================================
# TELA PRINCIPAL
# ================================
def tela_principal(fmt24):
    y, m, d, wd, h, mi, s = rtc.datetime()
    lcd.clear()
    lcd.texto("Data: %02d/%02d/%04d" % (d, m, y))
    lcd.cursor(1, 0)

    if fmt24:
        lcd.texto("Hora: %02d:%02d:%02d" % (h, mi, s))
    else:
        suf = "AM" if h < 12 else "PM"
        hh = h if h <= 12 else h - 12
        hh = 12 if hh == 0 else hh
        lcd.texto("Hora: %02d:%02d:%02d %s" % (hh, mi, s, suf))

    lcd.cursor(3, 0)
    lcd.texto("ENTER p/ configurar")

# ================================
# CONFIGURA DATA
# ================================
def config_data():
    y, m, d, wd, h, mi, s = rtc.datetime()
    dia, mes, ano = d, m, y
    campo = 0
    blink = True
    t0 = time.ticks_ms()

    lcd.clear()
    lcd.texto("Ajuste DATA")

    while True:
        if time.ticks_diff(time.ticks_ms(), t0) > 350:
            blink = not blink
            t0 = time.ticks_ms()

        lcd.cursor(1, 0)
        lcd.texto(
            ("%02d" % dia if campo != 0 or blink else "  ") + "/" +
            ("%02d" % mes if campo != 1 or blink else "  ") + "/" +
            ("%04d" % ano if campo != 2 or blink else "    ")
        )

        t = tecla_bruta()
        if t == "RIGHT": campo = (campo + 1) % 3
        elif t == "LEFT": campo = (campo - 1) % 3
        elif t == "UP":
            if campo == 0:
                dia = wrap(dia + 1, 1, dias_mes(mes, ano))
            elif campo == 1:
                mes = wrap(mes + 1, 1, 12)
                dia = wrap(dia, 1, dias_mes(mes, ano))
            else:
                ano = wrap(ano + 1, 2025, 2027)
        elif t == "DOWN":
            if campo == 0:
                dia = wrap(dia - 1, 1, dias_mes(mes, ano))
            elif campo == 1:
                mes = wrap(mes - 1, 1, 12)
                dia = wrap(dia, 1, dias_mes(mes, ano))
            else:
                ano = wrap(ano - 1, 2025, 2027)

        if tecla() == "ENTER":
            break

        time.sleep_ms(80)

    rtc.datetime((ano, mes, dia, wd, h, mi, 0))

# ================================
# CONFIGURA HORA
# ================================
def config_hora():
    y, m, d, wd, h, mi, s = rtc.datetime()
    formato24 = True

    lcd.clear()
    lcd.texto("Formato Hora")

    while True:
        lcd.cursor(1, 0)
        lcd.texto("24 HORAS " if formato24 else "12 HORAS ")

        t = tecla()
        if t in ("UP", "DOWN"):
            formato24 = not formato24
        elif t == "ENTER":
            break

        time.sleep_ms(120)

    hora, minuto = h, mi
    campo = 0
    blink = True
    t0 = time.ticks_ms()

    lcd.clear()
    lcd.texto("Ajuste HORA")

    while True:
        if time.ticks_diff(time.ticks_ms(), t0) > 350:
            blink = not blink
            t0 = time.ticks_ms()

        lcd.cursor(1, 0)
        lcd.texto(
            ("%02d" % hora if campo != 0 or blink else "  ") + ":" +
            ("%02d" % minuto if campo != 1 or blink else "  ")
        )

        t = tecla_bruta()
        if t == "RIGHT": campo = (campo + 1) % 2
        elif t == "LEFT": campo = (campo - 1) % 2
        elif t == "UP":
            hora = wrap(hora + 1, 0, 23) if campo == 0 else hora
            minuto = wrap(minuto + 1, 0, 59) if campo == 1 else minuto
        elif t == "DOWN":
            hora = wrap(hora - 1, 0, 23) if campo == 0 else hora
            minuto = wrap(minuto - 1, 0, 59) if campo == 1 else minuto

        if tecla() == "ENTER":
            break

        time.sleep_ms(80)

    rtc.datetime((y, m, d, wd, hora, minuto, 0))
    return formato24

# ================================
# LOOP PRINCIPAL
# ================================
formato24 = True
ultimo = 0

while True:
    if time.ticks_diff(time.ticks_ms(), ultimo) > 1000:
        tela_principal(formato24)
        ultimo = time.ticks_ms()

    if tecla() == "ENTER":
        config_data()
        formato24 = config_hora()
        ultimo = 0

    time.sleep_ms(30)