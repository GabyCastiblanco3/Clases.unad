# Sistema Integral Orientado a Objetos - Software FJ


from abc import ABC, abstractmethod
from datetime import datetime
import logging

# ==========================================
# CONFIGURACIÓN DE LOGS
# ==========================================
logging.basicConfig(
    filename="software_fj.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

# ==========================================
# EXCEPCIONES PERSONALIZADAS
# ==========================================
class ClienteError(Exception):
    pass


class ServicioError(Exception):
    pass


class ReservaError(Exception):
    pass


# ==========================================
# CLASE ABSTRACTA PERSONA
# ==========================================
class Persona(ABC):

    def __init__(self, nombre, documento):
        self.nombre = nombre
        self.documento = documento

    @abstractmethod
    def mostrar_info(self):
        pass


# ==========================================
# CLASE CLIENTE
# ==========================================
class Cliente(Persona):

    def __init__(self, nombre, documento, correo, telefono):
        super().__init__(nombre, documento)

        self.__correo = None
        self.__telefono = None

        self.correo = correo
        self.telefono = telefono

    # Encapsulación
    @property
    def correo(self):
        return self.__correo

    @correo.setter
    def correo(self, valor):
        if "@" not in valor:
            raise ClienteError("Correo inválido")
        self.__correo = valor

    @property
    def telefono(self):
        return self.__telefono

    @telefono.setter
    def telefono(self, valor):

        # Validación estricta de teléfono
        if not valor.isdigit():
            raise ClienteError("El teléfono solo debe contener números")

        # En Colombia normalmente son 10 dígitos
        if len(valor) != 10:
            raise ClienteError(
                "El teléfono debe tener exactamente 10 dígitos"
            )

        # Validar que inicie correctamente
        if not valor.startswith("3"):
            raise ClienteError(
                "El número celular debe iniciar por 3"
            )

        # Evitar números repetitivos falsos
        if len(set(valor)) == 1:
            raise ClienteError(
                "Número telefónico inválido o repetitivo"
            )

        self.__telefono = valor

    def mostrar_info(self):
        return f"Cliente: {self.nombre} - Documento: {self.documento}"


# ==========================================
# CLASE ABSTRACTA SERVICIO
# ==========================================
class Servicio(ABC):

    def __init__(self, nombre, tarifa_base):
        self.nombre = nombre

        if tarifa_base <= 0:
            raise ServicioError("La tarifa debe ser mayor que cero")

        self.tarifa_base = tarifa_base

    @abstractmethod
    def calcular_costo(self, cantidad_horas, impuesto=0, descuento=0):
        pass

    @abstractmethod
    def descripcion(self):
        pass


# ==========================================
# SERVICIO 1 - RESERVA DE SALAS
# ==========================================
class ReservaSala(Servicio):

    def __init__(self, nombre, tarifa_base, capacidad):
        super().__init__(nombre, tarifa_base)

        if capacidad <= 0:
            raise ServicioError("Capacidad inválida")

        self.capacidad = capacidad

    # Polimorfismo
    def calcular_costo(self, cantidad_horas, impuesto=0, descuento=0):
        subtotal = self.tarifa_base * cantidad_horas
        subtotal += subtotal * impuesto
        subtotal -= subtotal * descuento
        return subtotal

    def descripcion(self):
        return f"Sala con capacidad para {self.capacidad} personas"


# ==========================================
# SERVICIO 2 - ALQUILER DE EQUIPOS
# ==========================================
class AlquilerEquipo(Servicio):

    def __init__(self, nombre, tarifa_base, tipo_equipo):
        super().__init__(nombre, tarifa_base)
        self.tipo_equipo = tipo_equipo

    def calcular_costo(self, cantidad_horas, impuesto=0, descuento=0):
        subtotal = self.tarifa_base * cantidad_horas

        # Recargo adicional
        subtotal += 5000

        subtotal += subtotal * impuesto
        subtotal -= subtotal * descuento

        return subtotal

    def descripcion(self):
        return f"Alquiler de equipo tipo: {self.tipo_equipo}"


# ==========================================
# SERVICIO 3 - ASESORÍA ESPECIALIZADA
# ==========================================
class AsesoriaEspecializada(Servicio):

    def __init__(self, nombre, tarifa_base, experto):
        super().__init__(nombre, tarifa_base)
        self.experto = experto

    def calcular_costo(self, cantidad_horas, impuesto=0, descuento=0):
        subtotal = self.tarifa_base * cantidad_horas

        # Bono por asesoría especializada
        subtotal += 20000

        subtotal += subtotal * impuesto
        subtotal -= subtotal * descuento

        return subtotal

    def descripcion(self):
        return f"Asesoría realizada por: {self.experto}"


# ==========================================
# CLASE RESERVA
# ==========================================
class Reserva:

    ESTADOS_VALIDOS = ["Pendiente", "Confirmada", "Cancelada"]

    def __init__(self, cliente, servicio, horas):

        if not isinstance(cliente, Cliente):
            raise ReservaError("Cliente inválido")

        if not isinstance(servicio, Servicio):
            raise ReservaError("Servicio inválido")

        if horas <= 0:
            raise ReservaError("Las horas deben ser mayores a cero")

        self.cliente = cliente
        self.servicio = servicio
        self.horas = horas
        self.estado = "Pendiente"

    def confirmar(self):
        self.estado = "Confirmada"
        logging.info(f"Reserva confirmada para {self.cliente.nombre}")

    def cancelar(self):
        self.estado = "Cancelada"
        logging.warning(f"Reserva cancelada para {self.cliente.nombre}")

    def procesar_reserva(self, impuesto=0.19, descuento=0):

        try:
            if self.estado == "Cancelada":
                raise ReservaError("No se puede procesar una reserva cancelada")

            costo = self.servicio.calcular_costo(
                self.horas,
                impuesto,
                descuento
            )

        except Exception as e:
            logging.error(f"Error procesando reserva: {e}")
            raise ReservaError("Falló el procesamiento de la reserva") from e

        else:
            logging.info(
                f"Reserva procesada correctamente para {self.cliente.nombre}"
            )
            return costo

        finally:
            logging.info("Finalizó el proceso de reserva")


# ==========================================
# CLASE SISTEMA
# ==========================================
class SistemaSoftwareFJ:

    def __init__(self):
        self.clientes = []
        self.servicios = []
        self.reservas = []

    def agregar_cliente(self, cliente):
        self.clientes.append(cliente)
        logging.info(f"Cliente agregado: {cliente.nombre}")

    def agregar_servicio(self, servicio):
        self.servicios.append(servicio)
        logging.info(f"Servicio agregado: {servicio.nombre}")

    def agregar_reserva(self, reserva):
        self.reservas.append(reserva)
        logging.info("Reserva registrada")


# ==========================================
# MENÚ INTERACTIVO DEL SISTEMA
# ==========================================

sistema = SistemaSoftwareFJ()


def mostrar_menu():
    print("===== SOFTWARE FJ =====")
    print("1. Registrar cliente")
    print("2. Crear servicio")
    print("3. Crear reserva")
    print("4. Ver clientes")
    print("5. Ver servicios")
    print("6. Ver reservas")
    print("7. Salir")


while True:

    mostrar_menu()

    try:
        opcion = input("Seleccione una opción: ")

        # ==========================================
        # REGISTRAR CLIENTE
        # ==========================================
        if opcion == "1":

            try:
                nombre = input("Ingrese el nombre: ")
                documento = input("Ingrese el documento: ")
                correo = input("Ingrese el correo: ")
                telefono = input("Ingrese el teléfono: ")

                cliente = Cliente(
                    nombre,
                    documento,
                    correo,
                    telefono
                )

                sistema.agregar_cliente(cliente)

                print("Cliente registrado correctamente")

            except ClienteError as e:
                print(f"Error registrando cliente: {e}")
                logging.error(e)

        # ==========================================
        # CREAR SERVICIO
        # ==========================================
        elif opcion == "2":

            print("Tipos de servicio")
            print("1. Reserva de Sala")
            print("2. Alquiler de Equipo")
            print("3. Asesoría Especializada")

            tipo = input("Seleccione el tipo: ")

            try:
                nombre = input("Nombre del servicio: ")
                tarifa = float(input("Tarifa base: "))

                # SALA
                if tipo == "1":
                    capacidad = int(input("Capacidad de la sala: "))

                    servicio = ReservaSala(
                        nombre,
                        tarifa,
                        capacidad
                    )

                # EQUIPO
                elif tipo == "2":
                    tipo_equipo = input("Tipo de equipo: ")

                    servicio = AlquilerEquipo(
                        nombre,
                        tarifa,
                        tipo_equipo
                    )

                # ASESORÍA
                elif tipo == "3":
                    experto = input("Nombre del experto: ")

                    servicio = AsesoriaEspecializada(
                        nombre,
                        tarifa,
                        experto
                    )

                else:
                    raise ServicioError("Tipo de servicio inválido")

                sistema.agregar_servicio(servicio)

                print("Servicio registrado correctamente")

            except (ServicioError, ValueError) as e:
                print(f"Error creando servicio: {e}")
                logging.error(e)

        # ==========================================
        # CREAR RESERVA
        # ==========================================
        elif opcion == "3":

            try:

                if len(sistema.clientes) == 0:
                    raise ReservaError("No hay clientes registrados")

                if len(sistema.servicios) == 0:
                    raise ReservaError("No hay servicios registrados")

                print("CLIENTES DISPONIBLES")
                for i, cliente in enumerate(sistema.clientes):
                    print(f"{i + 1}. {cliente.nombre}")

                cliente_index = int(input("Seleccione cliente: ")) - 1

                print("SERVICIOS DISPONIBLES")
                for i, servicio in enumerate(sistema.servicios):
                    print(f"{i + 1}. {servicio.nombre}")

                servicio_index = int(input("Seleccione servicio: ")) - 1

                horas = int(input("Cantidad de horas: "))

                cliente = sistema.clientes[cliente_index]
                servicio = sistema.servicios[servicio_index]

                reserva = Reserva(cliente, servicio, horas)

                sistema.agregar_reserva(reserva)

                reserva.confirmar()

                descuento = float(
                    input("Ingrese descuento (ejemplo 0.10): ")
                )

                total = reserva.procesar_reserva(
                    impuesto=0.19,
                    descuento=descuento
                )

                print(f"Reserva creada exitosamente")
                print(f"Total a pagar: ${total}")

            except (
                ReservaError,
                ValueError,
                IndexError
            ) as e:

                print(f"Error creando reserva: {e}")
                logging.error(e)

        # ==========================================
        # VER CLIENTES
        # ==========================================
        elif opcion == "4":

            print("===== CLIENTES =====")

            if len(sistema.clientes) == 0:
                print("No hay clientes registrados")

            for cliente in sistema.clientes:
                print(cliente.mostrar_info())

        # ==========================================
        # VER SERVICIOS
        # ==========================================
        elif opcion == "5":

            print("===== SERVICIOS =====")

            if len(sistema.servicios) == 0:
                print("No hay servicios registrados")

            for servicio in sistema.servicios:
                print(servicio.descripcion())

        # ==========================================
        # VER RESERVAS
        # ==========================================
        elif opcion == "6":

            print("===== RESERVAS =====")

            if len(sistema.reservas) == 0:
                print("No hay reservas registradas")

            for reserva in sistema.reservas:
                print(
                    f"Cliente: {reserva.cliente.nombre} | "
                    f"Servicio: {reserva.servicio.nombre} | "
                    f"Horas: {reserva.horas} | "
                    f"Estado: {reserva.estado}"
                )

        # ==========================================
        # SALIR
        # ==========================================
        elif opcion == "7":
            print("Saliendo del sistema...")
            break

        else:
            print("Opción inválida")

    except Exception as e:
        print(f"Error inesperado: {e}")
        logging.error(e)




