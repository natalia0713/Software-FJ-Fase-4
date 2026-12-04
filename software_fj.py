from abc import ABC, abstractmethod
import logging
import math
import re
from pathlib import Path

# El archivo registra eventos y errores, no almacena los clientes.
logging.basicConfig(filename=Path(__file__).with_name('eventos.log'), level=logging.INFO, format='%(asctime)s %(levelname)s %(message)s', encoding='utf-8')

class ErrorSistema(Exception):
    pass

class DatosInvalidos(ErrorSistema):
    pass

class OperacionNoPermitida(ErrorSistema):
    pass

# Convierte números y encadena la excepción original si falla.
def numero(valor, nombre, minimo=0):
    try:
        resultado = float(valor)
    except (ValueError, TypeError, OverflowError) as error:
        raise DatosInvalidos(f'{nombre}: debe ser numérico') from error
    if not math.isfinite(resultado) or resultado < minimo:
        raise DatosInvalidos(f'{nombre}: valor fuera de rango')
    return resultado

class Entidad(ABC):
    def __init__(self, codigo):
        if not isinstance(codigo, str) or not codigo.strip():
            raise DatosInvalidos('Código obligatorio')
        self.__codigo = codigo.strip()

    @property
    def codigo(self):
        return self.__codigo

    @abstractmethod
    def describir(self):
        pass

class Cliente(Entidad):
    def __init__(self, codigo, nombre, correo):
        super().__init__(codigo)
        if not isinstance(nombre, str) or not nombre.strip():
            raise DatosInvalidos('Nombre obligatorio')
        if not isinstance(correo, str) or not re.fullmatch(r'[^\s@]+@[^\s@]+\.[^\s@]+', correo):
            raise DatosInvalidos('Correo inválido')
        self.__nombre = nombre.strip()
        self.__correo = correo

    def describir(self):
        return f'Cliente {self.codigo}: {self.__nombre}'

class Servicio(Entidad):
    def __init__(self, codigo, tarifa):
        super().__init__(codigo)
        self._tarifa = numero(tarifa, 'Tarifa', 0.01)
        self._disponible = True

    @property
    def disponible(self):
        return self._disponible

    def ocupar(self):
        if not self._disponible:
            raise OperacionNoPermitida('Servicio no disponible')
        self._disponible = False

    def liberar(self):
        self._disponible = True

    @abstractmethod
    def validar(self, duracion):
        pass

    @abstractmethod
    def calcular_costo(self, duracion, impuesto=0, descuento=0):
        pass

    # Los parámetros opcionales permiten distintas variantes de cálculo.
    def _total(self, base, impuesto, descuento):
        i = numero(impuesto, 'Impuesto')
        d = numero(descuento, 'Descuento')
        if i > 100 or d > 100:
            raise DatosInvalidos('Porcentaje superior a 100')
        return round(numero(base * (1-d/100) * (1+i/100), 'Total'), 2)

class Sala(Servicio):
    def describir(self):
        return f'Sala {self.codigo}'

    def validar(self, duracion):
        h = numero(duracion, 'Horas', 1)
        if h > 12:
            raise DatosInvalidos('Sala: máximo 12 horas')
        return h

    def calcular_costo(self, duracion, impuesto=0, descuento=0):
        return self._total(self.validar(duracion)*self._tarifa, impuesto, descuento)

class Equipo(Servicio):
    def describir(self):
        return f'Equipo {self.codigo}'

    def validar(self, duracion):
        h = numero(duracion, 'Horas', 1)
        if h > 24:
            raise DatosInvalidos('Equipo: máximo 24 horas')
        return h

    def calcular_costo(self, duracion, impuesto=0, descuento=0):
        return self._total(self.validar(duracion)*self._tarifa + 5000, impuesto, descuento)

class Asesoria(Servicio):
    def describir(self):
        return f'Asesoría {self.codigo}'

    def validar(self, duracion):
        h = numero(duracion, 'Horas', 1)
        if h > 8:
            raise DatosInvalidos('Asesoría: máximo 8 horas')
        return h

    def calcular_costo(self, duracion, impuesto=0, descuento=0):
        return self._total(self.validar(duracion)*self._tarifa*1.10, impuesto, descuento)

class Reserva(Entidad):
    def __init__(self, codigo, cliente, servicio, duracion):
        super().__init__(codigo)
        if not isinstance(cliente, Cliente) or not isinstance(servicio, Servicio):
            raise DatosInvalidos('Cliente o servicio inválido')
        self._cliente = cliente
        self._servicio = servicio
        self._duracion = servicio.validar(duracion)
        self.__estado = 'Pendiente'
        self.__costo = 0

    def procesar(self, impuesto=0, descuento=0):
        if self.__estado != 'Pendiente':
            raise OperacionNoPermitida('Reserva no pendiente')
        return self._servicio.calcular_costo(self._duracion, impuesto, descuento)

    def confirmar(self, impuesto=0, descuento=0):
        costo = self.procesar(impuesto, descuento)
        self._servicio.ocupar()
        self.__costo = costo
        self.__estado = 'Confirmada'
        return self.describir()

    def cancelar(self):
        if self.__estado == 'Cancelada':
            raise OperacionNoPermitida('Reserva ya cancelada')
        if self.__estado == 'Confirmada':
            self._servicio.liberar()
        self.__estado = 'Cancelada'
        return self.describir()

    def describir(self):
        return f'Reserva {self.codigo}: {self.__estado}, costo ${self.__costo:,.2f}'

class Sistema:
    def __init__(self):
        self.__clientes = []
        self.__servicios = []
        self.__reservas = []

    def _agregar(self, lista, objeto):
        if any(x.codigo == objeto.codigo for x in lista):
            raise DatosInvalidos('Código duplicado')
        lista.append(objeto)
        return objeto.describir()

    def cliente(self, *datos):
        return self._agregar(self.__clientes, Cliente(*datos))

    def servicio(self, tipo, *datos):
        return self._agregar(self.__servicios, tipo(*datos))

    def _buscar(self, lista, codigo):
        for objeto in lista:
            if objeto.codigo == codigo:
                return objeto
        raise DatosInvalidos(f'Código inexistente: {codigo}')

    def reservar(self, codigo, cliente, servicio, horas, impuesto=0, descuento=0):
        if any(r.codigo == codigo for r in self.__reservas):
            raise DatosInvalidos('Reserva duplicada')
        r = Reserva(codigo, self._buscar(self.__clientes, cliente), self._buscar(self.__servicios, servicio), horas)
        resultado = r.confirmar(impuesto, descuento)
        self.__reservas.append(r)
        return resultado

    def cancelar(self, codigo):
        return self._buscar(self.__reservas, codigo).cancelar()

# Cada prueba controla errores sin detener las operaciones siguientes.
def ejecutar(nombre, operacion):
    try:
        resultado = operacion()
    except (ErrorSistema, TypeError, ValueError) as error:
        logging.exception('%s: %s', nombre, error)
        print(f'{nombre}: ERROR CONTROLADO - {error}')
        return False
    else:
        logging.info('%s: operación correcta', nombre)
        print(f'{nombre}: OK - {resultado}')
        return True
    finally:
        logging.info('Fin de operación: %s', nombre)

if __name__ == '__main__':
    s = Sistema()
    pruebas = [
        ('01 Cliente válido', lambda: s.cliente('C1', 'Ana Pérez', 'ana@example.com'), True),
        ('02 Correo inválido', lambda: s.cliente('C2', 'Luis', 'incorrecto'), False),
        ('03 Cliente duplicado', lambda: s.cliente('C1', 'Luis', 'luis@example.com'), False),
        ('04 Sala válida', lambda: s.servicio(Sala, 'S1', 30000), True),
        ('05 Equipo válido', lambda: s.servicio(Equipo, 'E1', 20000), True),
        ('06 Asesoría válida', lambda: s.servicio(Asesoria, 'A1', 50000), True),
        ('07 Tarifa inválida', lambda: s.servicio(Sala, 'S2', -100), False),
        ('08 Reserva sala', lambda: s.reservar('R1', 'C1', 'S1', 2, 19, 10), True),
        ('09 Sala ocupada', lambda: s.reservar('R2', 'C1', 'S1', 1), False),
        ('10 Duración inválida', lambda: s.reservar('R3', 'C1', 'E1', 'abc'), False),
        ('11 Reserva equipo', lambda: s.reservar('R4', 'C1', 'E1', 3), True),
        ('12 Cancelación', lambda: s.cancelar('R1'), True),
        ('13 Cancelación repetida', lambda: s.cancelar('R1'), False),
        ('14 Reserva asesoría', lambda: s.reservar('R5', 'C1', 'A1', 2), True),
        ('15 Descuento inválido', lambda: s.reservar('R6', 'C1', 'S1', 1, 0, 120), False),
        ('16 Parámetro faltante', lambda: s.cliente('C3', 'Eva'), False),
        ('17 Nueva reserva sala', lambda: s.reservar('R7', 'C1', 'S1', 1), True),
    ]
    aciertos = sum(ejecutar(n, f) == esperado for n, f, esperado in pruebas)
    print(f'Pruebas con resultado esperado: {aciertos}/{len(pruebas)}')
