from machine import I2C

class DS1307:
    def __init__(self, i2c, addr=0x68):
        self.i2c = i2c
        self.addr = addr

    def _bcd2dec(self, val):
        return (val >> 4) * 10 + (val & 0x0F)

    def _dec2bcd(self, val):
        return ((val // 10) << 4) | (val % 10)

    def datetime(self, dt=None):
        if dt is None:
            data = self.i2c.readfrom_mem(self.addr, 0x00, 7)
            ss = self._bcd2dec(data[0] & 0x7F)
            mm = self._bcd2dec(data[1])
            hh = self._bcd2dec(data[2])
            wd = self._bcd2dec(data[3])
            dd = self._bcd2dec(data[4])
            mo = self._bcd2dec(data[5])
            yy = self._bcd2dec(data[6]) + 2000
            return (yy, mo, dd, wd, hh, mm, ss)
        else:
            yy, mo, dd, wd, hh, mm, ss = dt
            data = bytearray(7)
            data[0] = self._dec2bcd(ss)
            data[1] = self._dec2bcd(mm)
            data[2] = self._dec2bcd(hh)
            data[3] = self._dec2bcd(wd)
            data[4] = self._dec2bcd(dd)
            data[5] = self._dec2bcd(mo)
            data[6] = self._dec2bcd(yy - 2000)
            self.i2c.writeto_mem(self.addr, 0x00, data)
