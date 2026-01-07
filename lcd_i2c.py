from machine import I2C
import time

class LCD:
    def __init__(self, i2c, addr=0x27):
        self.i2c = i2c
        self.addr = addr
        self.BL = 0x08
        time.sleep_ms(50)
        self.cmd(0x33)
        self.cmd(0x32)
        self.cmd(0x28)
        self.cmd(0x0C)
        self.cmd(0x06)
        self.cmd(0x01)
        time.sleep_ms(50)

    def _pulse(self, d):
        self.i2c.writeto(self.addr, bytes([d | 0x04 | self.BL]))
        time.sleep_us(40)
        self.i2c.writeto(self.addr, bytes([d | self.BL]))
        time.sleep_us(40)

    def _send4(self, d, rs):
        b = (d & 0xF0) | rs | self.BL
        self.i2c.writeto(self.addr, bytes([b]))
        self._pulse(b)

    def cmd(self, c):
        self._send4(c & 0xF0, 0)
        self._send4(c << 4, 0)

    def write(self, c):
        self._send4(c & 0xF0, 1)
        self._send4(c << 4, 1)

    def texto(self, msg):
        for ch in msg:
            self.write(ord(ch))

    def clear(self):
        self.cmd(0x01)
        time.sleep_ms(40)

    def cursor(self, r, c):
        base = [0x00, 0x40, 0x14, 0x54]
        self.cmd(0x80 | (base[r] + c))
