# Importa las herramientas para definir clases y métodos abstractos.
from abc import ABC, abstractmethod
# Importa el módulo que registra eventos y errores.
import logging
# Importa funciones para validar números finitos.
import math
# Importa expresiones regulares para validar correos.
import re
# Importa Path para localizar el archivo de registro.
from pathlib import Path

# El archivo registra eventos y errores, no almacena los clientes.
# Configura el registro junto al programa, con fecha, nivel y codificación UTF-8.
logging.basicConfig(filename=Path(__file__).with_name('eventos.log'), level=logging.INFO, format='%(asctime)s %(levelname)s %(message)s', encoding='utf-8')

# Define la excepción base del sistema.
class ErrorSistema(Exception):
    # Deja el cuerpo sin implementación adicional.
    pass

# Especializa los errores de datos incorrectos.
class DatosInvalidos(ErrorSistema):
    # Deja el cuerpo sin implementación adicional.
    pass

# Especializa los errores de operaciones prohibidas.
class OperacionNoPermitida(ErrorSistema):
    # Deja el cuerpo sin implementación adicional.
    pass

# Convierte números y encadena la excepción original si falla.
# Convierte y valida un valor numérico con un mínimo permitido.
def numero(valor, nombre, minimo=0):
    # Inicia el bloque de instrucciones que pueden generar excepciones.
    try:
        # Convierte el valor recibido a número decimal.
        resultado = float(valor)
    # Captura errores de conversión o desbordamiento.
    except (ValueError, TypeError, OverflowError) as error:
        # Genera la excepción indicada para informar el error de forma controlada.
        raise DatosInvalidos(f'{nombre}: debe ser numérico') from error
    # Rechaza números no finitos o inferiores al mínimo.
    if not math.isfinite(resultado) or resultado < minimo:
        # Genera la excepción indicada para informar el error de forma controlada.
        raise DatosInvalidos(f'{nombre}: valor fuera de rango')
    # Devuelve el resultado de la operación.
    return resultado

# Define la clase abstracta común a las entidades.
class Entidad(ABC):
    # Inicializa los atributos de la instancia.
    def __init__(self, codigo):
        # Comprueba la condición antes de continuar con la operación.
        if not isinstance(codigo, str) or not codigo.strip():
            # Genera la excepción indicada para informar el error de forma controlada.
            raise DatosInvalidos('Código obligatorio')
        # Guarda el código privado sin espacios externos.
        self.__codigo = codigo.strip()

    # Permite consultar el atributo mediante una propiedad.
    @property
    # Define la consulta del código de la entidad.
    def codigo(self):
        # Devuelve el código sin exponer su modificación directa.
        return self.__codigo

    # Obliga a las clases concretas a implementar este método.
    @abstractmethod
    # Define la descripción textual de la entidad.
    def describir(self):
        # Deja el cuerpo sin implementación adicional.
        pass

# Representa un cliente que hereda de Entidad.
class Cliente(Entidad):
    # Inicializa los atributos de la instancia.
    def __init__(self, codigo, nombre, correo):
        # Inicializa el código mediante la clase padre.
        super().__init__(codigo)
        # Comprueba la condición antes de continuar con la operación.
        if not isinstance(nombre, str) or not nombre.strip():
            # Genera la excepción indicada para informar el error de forma controlada.
            raise DatosInvalidos('Nombre obligatorio')
        # Comprueba la condición antes de continuar con la operación.
        if not isinstance(correo, str) or not re.fullmatch(r'[^\s@]+@[^\s@]+\.[^\s@]+', correo):
            # Genera la excepción indicada para informar el error de forma controlada.
            raise DatosInvalidos('Correo inválido')
        # Guarda el nombre en un atributo privado.
        self.__nombre = nombre.strip()
        # Guarda el correo en un atributo privado.
        self.__correo = correo

    # Define la descripción textual de la entidad.
    def describir(self):
        # Construye el texto descriptivo con los datos de la instancia.
        return f'Cliente {self.codigo}: {self.__nombre}'

# Define la base abstracta de los servicios.
class Servicio(Entidad):
    # Inicializa los atributos de la instancia.
    def __init__(self, codigo, tarifa):
        # Inicializa el código mediante la clase padre.
        super().__init__(codigo)
        # Valida y almacena la tarifa positiva.
        self._tarifa = numero(tarifa, 'Tarifa', 0.01)
        # Marca el servicio como disponible.
        self._disponible = True

    # Permite consultar el atributo mediante una propiedad.
    @property
    # Define la consulta de disponibilidad.
    def disponible(self):
        # Consulta la disponibilidad actual.
        return self._disponible

    # Intenta ocupar el servicio.
    def ocupar(self):
        # Comprueba la condición antes de continuar con la operación.
        if not self._disponible:
            # Genera la excepción indicada para informar el error de forma controlada.
            raise OperacionNoPermitida('Servicio no disponible')
        # Marca el servicio como ocupado.
        self._disponible = False

    # Restablece la disponibilidad del servicio.
    def liberar(self):
        # Marca el servicio como disponible.
        self._disponible = True

    # Obliga a las clases concretas a implementar este método.
    @abstractmethod
    # Define la validación de la duración del servicio.
    def validar(self, duracion):
        # Deja el cuerpo sin implementación adicional.
        pass

    # Obliga a las clases concretas a implementar este método.
    @abstractmethod
    # Define el cálculo del costo con impuesto y descuento opcionales.
    def calcular_costo(self, duracion, impuesto=0, descuento=0):
        # Deja el cuerpo sin implementación adicional.
        pass

    # Los parámetros opcionales permiten distintas variantes de cálculo.
    # Calcula el total aplicando descuento e impuesto.
    def _total(self, base, impuesto, descuento):
        # Valida el porcentaje de impuesto.
        i = numero(impuesto, 'Impuesto')
        # Valida el porcentaje de descuento.
        d = numero(descuento, 'Descuento')
        # Comprueba la condición antes de continuar con la operación.
        if i > 100 or d > 100:
            # Genera la excepción indicada para informar el error de forma controlada.
            raise DatosInvalidos('Porcentaje superior a 100')
        # Aplica descuento, impuesto y redondea a dos decimales.
        return round(numero(base * (1-d/100) * (1+i/100), 'Total'), 2)

# Implementa el servicio de reserva de salas.
class Sala(Servicio):
    # Define la descripción textual de la entidad.
    def describir(self):
        # Construye el texto descriptivo con los datos de la instancia.
        return f'Sala {self.codigo}'

    # Define la validación de la duración del servicio.
    def validar(self, duracion):
        # Valida que la duración sea numérica y al menos una hora.
        h = numero(duracion, 'Horas', 1)
        # Comprueba la condición antes de continuar con la operación.
        if h > 12:
            # Genera la excepción indicada para informar el error de forma controlada.
            raise DatosInvalidos('Sala: máximo 12 horas')
        # Devuelve la duración validada.
        return h

    # Define el cálculo del costo con impuesto y descuento opcionales.
    def calcular_costo(self, duracion, impuesto=0, descuento=0):
        # Calcula el total del servicio con su tarifa y ajustes particulares.
        return self._total(self.validar(duracion)*self._tarifa, impuesto, descuento)

# Implementa el alquiler de equipos.
class Equipo(Servicio):
    # Define la descripción textual de la entidad.
    def describir(self):
        # Construye el texto descriptivo con los datos de la instancia.
        return f'Equipo {self.codigo}'

    # Define la validación de la duración del servicio.
    def validar(self, duracion):
        # Valida que la duración sea numérica y al menos una hora.
        h = numero(duracion, 'Horas', 1)
        # Comprueba la condición antes de continuar con la operación.
        if h > 24:
            # Genera la excepción indicada para informar el error de forma controlada.
            raise DatosInvalidos('Equipo: máximo 24 horas')
        # Devuelve la duración validada.
        return h

    # Define el cálculo del costo con impuesto y descuento opcionales.
    def calcular_costo(self, duracion, impuesto=0, descuento=0):
        # Calcula el total del servicio con su tarifa y ajustes particulares.
        return self._total(self.validar(duracion)*self._tarifa + 5000, impuesto, descuento)

# Implementa las asesorías especializadas.
class Asesoria(Servicio):
    # Define la descripción textual de la entidad.
    def describir(self):
        # Construye el texto descriptivo con los datos de la instancia.
        return f'Asesoría {self.codigo}'

    # Define la validación de la duración del servicio.
    def validar(self, duracion):
        # Valida que la duración sea numérica y al menos una hora.
        h = numero(duracion, 'Horas', 1)
        # Comprueba la condición antes de continuar con la operación.
        if h > 8:
            # Genera la excepción indicada para informar el error de forma controlada.
            raise DatosInvalidos('Asesoría: máximo 8 horas')
        # Devuelve la duración validada.
        return h

    # Define el cálculo del costo con impuesto y descuento opcionales.
    def calcular_costo(self, duracion, impuesto=0, descuento=0):
        # Calcula el total del servicio con su tarifa y ajustes particulares.
        return self._total(self.validar(duracion)*self._tarifa*1.10, impuesto, descuento)

# Relaciona un cliente con un servicio y su duración.
class Reserva(Entidad):
    # Inicializa los atributos de la instancia.
    def __init__(self, codigo, cliente, servicio, duracion):
        # Inicializa el código mediante la clase padre.
        super().__init__(codigo)
        # Comprueba la condición antes de continuar con la operación.
        if not isinstance(cliente, Cliente) or not isinstance(servicio, Servicio):
            # Genera la excepción indicada para informar el error de forma controlada.
            raise DatosInvalidos('Cliente o servicio inválido')
        # Almacena la referencia al cliente.
        self._cliente = cliente
        # Almacena la referencia al servicio.
        self._servicio = servicio
        # Valida y guarda la duración solicitada.
        self._duracion = servicio.validar(duracion)
        # Inicializa la reserva como pendiente.
        self.__estado = 'Pendiente'
        # Inicializa el costo en cero.
        self.__costo = 0

    # Calcula el costo de una reserva pendiente.
    def procesar(self, impuesto=0, descuento=0):
        # Comprueba la condición antes de continuar con la operación.
        if self.__estado != 'Pendiente':
            # Genera la excepción indicada para informar el error de forma controlada.
            raise OperacionNoPermitida('Reserva no pendiente')
        # Delega el cálculo al servicio correspondiente.
        return self._servicio.calcular_costo(self._duracion, impuesto, descuento)

    # Confirma la reserva después de validar su costo.
    def confirmar(self, impuesto=0, descuento=0):
        # Calcula el costo antes de ocupar el servicio.
        costo = self.procesar(impuesto, descuento)
        # Comprueba y ocupa el servicio.
        self._servicio.ocupar()
        # Guarda el costo calculado.
        self.__costo = costo
        # Actualiza el estado a confirmado.
        self.__estado = 'Confirmada'
        # Devuelve la descripción del estado actual.
        return self.describir()

    # Solicita la cancelación de una reserva.
    def cancelar(self):
        # Comprueba la condición antes de continuar con la operación.
        if self.__estado == 'Cancelada':
            # Genera la excepción indicada para informar el error de forma controlada.
            raise OperacionNoPermitida('Reserva ya cancelada')
        # Comprueba la condición antes de continuar con la operación.
        if self.__estado == 'Confirmada':
            # Libera el servicio previamente reservado.
            self._servicio.liberar()
        # Actualiza el estado a cancelado.
        self.__estado = 'Cancelada'
        # Devuelve la descripción del estado actual.
        return self.describir()

    # Define la descripción textual de la entidad.
    def describir(self):
        # Construye el texto descriptivo con los datos de la instancia.
        return f'Reserva {self.codigo}: {self.__estado}, costo ${self.__costo:,.2f}'

# Administra las colecciones de objetos en memoria.
class Sistema:
    # Inicializa los atributos de la instancia.
    def __init__(self):
        # Inicializa la lista privada de clientes.
        self.__clientes = []
        # Inicializa la lista privada de servicios.
        self.__servicios = []
        # Inicializa la lista privada de reservas.
        self.__reservas = []

    # Agrega un objeto si su código no está repetido.
    def _agregar(self, lista, objeto):
        # Comprueba la condición antes de continuar con la operación.
        if any(x.codigo == objeto.codigo for x in lista):
            # Genera la excepción indicada para informar el error de forma controlada.
            raise DatosInvalidos('Código duplicado')
        # Incorpora el objeto a la lista correspondiente.
        lista.append(objeto)
        # Devuelve la descripción del objeto registrado.
        return objeto.describir()

    # Recibe los datos necesarios para registrar un cliente.
    def cliente(self, *datos):
        # Crea el cliente y lo incorpora a su lista.
        return self._agregar(self.__clientes, Cliente(*datos))

    # Recibe el tipo de servicio y sus datos.
    def servicio(self, tipo, *datos):
        # Crea el servicio especializado y lo registra.
        return self._agregar(self.__servicios, tipo(*datos))

    # Busca un objeto por su código.
    def _buscar(self, lista, codigo):
        # Recorre los objetos registrados.
        for objeto in lista:
            # Comprueba la condición antes de continuar con la operación.
            if objeto.codigo == codigo:
                # Devuelve el objeto encontrado.
                return objeto
        # Genera la excepción indicada para informar el error de forma controlada.
        raise DatosInvalidos(f'Código inexistente: {codigo}')

    # Crea y confirma una reserva con porcentajes opcionales.
    def reservar(self, codigo, cliente, servicio, horas, impuesto=0, descuento=0):
        # Comprueba la condición antes de continuar con la operación.
        if any(r.codigo == codigo for r in self.__reservas):
            # Genera la excepción indicada para informar el error de forma controlada.
            raise DatosInvalidos('Reserva duplicada')
        # Busca cliente y servicio y construye la reserva.
        r = Reserva(codigo, self._buscar(self.__clientes, cliente), self._buscar(self.__servicios, servicio), horas)
        # Confirma la reserva antes de guardarla.
        resultado = r.confirmar(impuesto, descuento)
        # Guarda únicamente la reserva confirmada.
        self.__reservas.append(r)
        # Devuelve el resultado de la operación.
        return resultado

    # Solicita la cancelación de una reserva.
    def cancelar(self, codigo):
        # Busca la reserva y solicita su cancelación.
        return self._buscar(self.__reservas, codigo).cancelar()

# Cada prueba controla errores sin detener las operaciones siguientes.
# Ejecuta una prueba y registra su resultado.
def ejecutar(nombre, operacion):
    # Inicia el bloque de instrucciones que pueden generar excepciones.
    try:
        # Ejecuta la función recibida.
        resultado = operacion()
    # Captura las excepciones previstas para continuar las pruebas.
    except (ErrorSistema, TypeError, ValueError) as error:
        # Registra el error y su traza en el archivo de logs.
        logging.exception('%s: %s', nombre, error)
        # Muestra el resultado de la operación en la consola.
        print(f'{nombre}: ERROR CONTROLADO - {error}')
        # Indica que la operación produjo un error.
        return False
    # Ejecuta este bloque si no hubo excepción.
    else:
        # Registra un evento informativo en el archivo de logs.
        logging.info('%s: operación correcta', nombre)
        # Muestra el resultado de la operación en la consola.
        print(f'{nombre}: OK - {resultado}')
        # Indica que la operación fue exitosa.
        return True
    # Registra el cierre tanto si hubo éxito como si hubo error.
    finally:
        # Registra un evento informativo en el archivo de logs.
        logging.info('Fin de operación: %s', nombre)

# Ejecuta la simulación solo al iniciar directamente este archivo.
if __name__ == '__main__':
    # Crea una instancia del sistema.
    s = Sistema()
    # Define las operaciones y sus resultados esperados.
    pruebas = [
        # Prueba Cliente válido; se espera éxito.
        ('01 Cliente válido', lambda: s.cliente('C1', 'Ana Pérez', 'ana@example.com'), True),
        # Prueba Correo inválido; se espera un error controlado.
        ('02 Correo inválido', lambda: s.cliente('C2', 'Luis', 'incorrecto'), False),
        # Prueba Cliente duplicado; se espera un error controlado.
        ('03 Cliente duplicado', lambda: s.cliente('C1', 'Luis', 'luis@example.com'), False),
        # Prueba Sala válida; se espera éxito.
        ('04 Sala válida', lambda: s.servicio(Sala, 'S1', 30000), True),
        # Prueba Equipo válido; se espera éxito.
        ('05 Equipo válido', lambda: s.servicio(Equipo, 'E1', 20000), True),
        # Prueba Asesoría válida; se espera éxito.
        ('06 Asesoría válida', lambda: s.servicio(Asesoria, 'A1', 50000), True),
        # Prueba Tarifa inválida; se espera un error controlado.
        ('07 Tarifa inválida', lambda: s.servicio(Sala, 'S2', -100), False),
        # Prueba Reserva sala; se espera éxito.
        ('08 Reserva sala', lambda: s.reservar('R1', 'C1', 'S1', 2, 19, 10), True),
        # Prueba Sala ocupada; se espera un error controlado.
        ('09 Sala ocupada', lambda: s.reservar('R2', 'C1', 'S1', 1), False),
        # Prueba Duración inválida; se espera un error controlado.
        ('10 Duración inválida', lambda: s.reservar('R3', 'C1', 'E1', 'abc'), False),
        # Prueba Reserva equipo; se espera éxito.
        ('11 Reserva equipo', lambda: s.reservar('R4', 'C1', 'E1', 3), True),
        # Prueba Cancelación; se espera éxito.
        ('12 Cancelación', lambda: s.cancelar('R1'), True),
        # Prueba Cancelación repetida; se espera un error controlado.
        ('13 Cancelación repetida', lambda: s.cancelar('R1'), False),
        # Prueba Reserva asesoría; se espera éxito.
        ('14 Reserva asesoría', lambda: s.reservar('R5', 'C1', 'A1', 2), True),
        # Prueba Descuento inválido; se espera un error controlado.
        ('15 Descuento inválido', lambda: s.reservar('R6', 'C1', 'S1', 1, 0, 120), False),
        # Prueba Parámetro faltante; se espera un error controlado.
        ('16 Parámetro faltante', lambda: s.cliente('C3', 'Eva'), False),
        # Prueba Nueva reserva sala; se espera éxito.
        ('17 Nueva reserva sala', lambda: s.reservar('R7', 'C1', 'S1', 1), True),
    ]
    # Cuenta las operaciones cuyo resultado coincide con lo esperado.
    aciertos = sum(ejecutar(n, f) == esperado for n, f, esperado in pruebas)
    # Muestra el número de pruebas que coincidieron con lo esperado.
    print(f'Pruebas con resultado esperado: {aciertos}/{len(pruebas)}')
