import RPi.GPIO as GPIO
import time

class DHT11Sensor:
    def __init__(self, data_pin=4):
        """
        初始化DHT11传感器，设置GPIO引脚和延时函数。
        :param data_pin: DHT11传感器连接的GPIO引脚，
        """
        self.data_pin = data_pin
        self.tmp = []
        GPIO.setmode(GPIO.BCM)
        GPIO.setwarnings(False)

    def delay_microsecond(self, t):
        """
        微秒级延时函数
        :param t: 延时时间（微秒）
        """
        start, end = 0, 0
        start = time.time()
        t = (t - 3) / 1000000  # 转换为秒并进行补偿
        while end - start < t:
            end = time.time()

    def read(self):
        """
        从DHT11传感器读取数据。
        :return: 返回温度（摄氏度）和湿度（百分比）。
        """
        self._init_gpio()
        self.tmp.clear()  # 清空数据列表

        self._send_start_signal()
        self._receive_data()

        # 将接收到的二进制数据分割成湿度、温度等部分
        humidity_int, humidity_point = self._convert_data(self.tmp[0:8], self.tmp[8:16])
        temperature_int, temperature_point = self._convert_data(self.tmp[16:24], self.tmp[24:32])
        check = self._convert_check(self.tmp[32:40])

        # 校验数据的正确性
        check_tmp = humidity_int + humidity_point + temperature_int + temperature_point
        if check == check_tmp and temperature_int != 0 and humidity_int != 0:
            humidity = humidity_int + humidity_point / 10
            temperature = temperature_int + temperature_point / 10
            return temperature, humidity
        else:
            return None, None  # 如果校验失败，返回无效数据

    def _init_gpio(self):
        """初始化GPIO引脚"""
        GPIO.setup(self.data_pin, GPIO.OUT)
        GPIO.output(self.data_pin, GPIO.HIGH)
        self.delay_microsecond(10 * 1000)
        GPIO.output(self.data_pin, GPIO.LOW)
        self.delay_microsecond(25 * 1000)
        GPIO.output(self.data_pin, GPIO.HIGH)
        GPIO.setup(self.data_pin, GPIO.IN)

    def _send_start_signal(self):
        """发送启动信号"""
        a, b = 0, 0
        a = time.time()
        while GPIO.input(self.data_pin):
            b = time.time()
            if (b - a) > 0.1:
                break

        a = time.time()
        while GPIO.input(self.data_pin) == 0:
            b = time.time()
            if (b - a) > 0.1:
                break

        a = time.time()
        while GPIO.input(self.data_pin):
            b = time.time()
            if (b - a) >= 0.1:
                break

    def _receive_data(self):
        """接收数据"""
        for i in range(40):
            a = time.time()
            while GPIO.input(self.data_pin) == 0:
                b = time.time()
                if (b - a) > 0.1:
                    break

            self.delay_microsecond(28)

            if GPIO.input(self.data_pin):
                self.tmp.append(1)
                a = time.time()
                while GPIO.input(self.data_pin):
                    b = time.time()
                    if (b - a) > 0.1:
                        break
            else:
                self.tmp.append(0)

    def _convert_data(self, integer_bits, decimal_bits):
        """
        将二进制转换为十进制。
        :param integer_bits: 整数部分的二进制数据
        :param decimal_bits: 小数部分的二进制数据
        :return: 转换后的整数和小数
        """
        integer_value = 0
        decimal_value = 0
        for i in range(8):
            integer_value += integer_bits[i] * 2 ** (7 - i)
            decimal_value += decimal_bits[i] * 2 ** (7 - i)
        return integer_value, decimal_value

    def _convert_check(self, check_bits):
        """将校验位的二进制数据转换为十进制"""
        check_value = 0
        for i in range(8):
            check_value += check_bits[i] * 2 ** (7 - i)
        return check_value

    def cleanup(self):
        """清理GPIO设置"""
        GPIO.cleanup()

def main():
    # 创建DHT11Sensor对象
    sensor = DHT11Sensor(data_pin=17)

    try:
        while True:
            temperature, humidity = sensor.read()
            if temperature is not None and humidity is not None:
                print(f"Temperature: {temperature}°C, Humidity: {humidity}%")
            else:
                print("Error reading data from DHT11 sensor.")
            time.sleep(0.5)
    except KeyboardInterrupt:
        print("Program terminated.")
    finally:
        sensor.cleanup()

if __name__ == "__main__":
    main()

