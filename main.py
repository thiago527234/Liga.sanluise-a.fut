"""Liga del Pueblo: partidos en vivo, resultados, estadísticas y entradas."""

MINUTO_MAXIMO = 130  # 90 reglamentarios + alargue y descuento
SIN_IDENTIFICAR = "Sin identificar"

partidos = []
siguiente_id = 1


# ---------------------------------------------------------------- Validaciones

def pedir_texto(mensaje):
    """Pide un texto no vacío, sin espacios de más."""
    while True:
        texto = " ".join(input(mensaje).split())
        if texto:
            return texto
        print("Error: este campo no puede quedar vacío.")


def pedir_entero(mensaje, minimo=0, maximo=None):
    """Pide un número entero dentro del rango indicado."""
    while True:
        try:
            valor = int(input(mensaje))
        except ValueError:
            print("Error: tenés que escribir un número entero.")
            continue
        if valor < minimo:
            print(f"Error: el número mínimo es {minimo}.")
        elif maximo is not None and valor > maximo:
            print(f"Error: el número máximo es {maximo}.")
        else:
            return valor


def es_numero(texto):
    """Indica si el texto está formado solo por dígitos del 0 al 9."""
    return texto != "" and all(c in "0123456789" for c in texto)


def pedir_precio(mensaje):
    """Pide un precio con hasta 2 decimales, usando punto o coma."""
    while True:
        texto = input(mensaje).strip().replace(",", ".")
        entero, punto, decimales = texto.partition(".")
        decimales_ok = not punto or (es_numero(decimales) and len(decimales) <= 2)
        if es_numero(entero) and len(entero) <= 9 and decimales_ok:
            return float(texto)
        print("Error: escribilo sin puntos de miles (ej. 1500 o 2500,50).")


def confirmar(mensaje):
    """Hace una pregunta de sí o no."""
    while True:
        respuesta = input(f"{mensaje} (s/n): ").strip().lower()
        if respuesta in ("s", "si", "sí"):
            return True
        if respuesta in ("n", "no"):
            return False
        print("Error: respondé s o n.")


# ---------------------------------------------------------------- Consultas

def buscar_partido_por_id(id_buscado):
    """Devuelve el partido con ese ID, o None si no existe."""
    for partido in partidos:
        if partido["id"] == id_buscado:
            return partido
    return None


def elegir_partido():
    """Muestra los partidos y devuelve el elegido, o None."""
    if not partidos:
        print("Todavía no hay partidos cargados.")
        return None
    print()
    for partido in partidos:
        print(resumen(partido))
    id_buscado = pedir_entero("ID del partido (0 para volver): ")
    if id_buscado == 0:
        return None
    partido = buscar_partido_por_id(id_buscado)
    if partido is None:
        print("No existe un partido con ese ID.")
    return partido


def contar_goles(partido, lado):
    """Cuenta los goles a favor de 'local' o 'visitante'."""
    return sum(
        1 for e in partido["eventos"] if e["tipo"] == "gol" and e["lado"] == lado
    )


def contar_tarjetas(partido, lado, tipo):
    """Cuenta las tarjetas de un tipo para un equipo."""
    return sum(
        1 for e in partido["eventos"] if e["tipo"] == tipo and e["lado"] == lado
    )


def esta_expulsado(partido, lado, jugador):
    """Indica si el jugador tiene una roja o dos amarillas."""
    if jugador == SIN_IDENTIFICAR:
        return False
    tarjetas = [
        e["tipo"]
        for e in partido["eventos"]
        if e["lado"] == lado and e["jugador"] == jugador and e["tipo"] != "gol"
    ]
    return "roja" in tarjetas or tarjetas.count("amarilla") >= 2


def resumen(partido):
    """Devuelve una línea con ID, marcador y estado."""
    estado = partido["estado"]
    if estado == "en juego":
        estado += f", {partido['minuto']}'"
    return (
        f"#{partido['id']} {partido['local']} {contar_goles(partido, 'local')} - "
        f"{contar_goles(partido, 'visitante')} {partido['visitante']} ({estado})"
    )


def mostrar_detalle(partido):
    """Muestra marcador, tarjetas, incidencias, planteles y entradas."""
    print(f"\n=== {resumen(partido)} ===")
    for lado in ("local", "visitante"):
        jugadores = ", ".join(partido["jugadores"][lado]) or "Sin cargar"
        print(
            f"{partido[lado]}: amarillas {contar_tarjetas(partido, lado, 'amarilla')}"
            f" | rojas directas {contar_tarjetas(partido, lado, 'roja')}"
        )
        print(f"  Juegan: {jugadores}")
        expulsados = [
            j for j in partido["jugadores"][lado] if esta_expulsado(partido, lado, j)
        ]
        if expulsados:
            print(f"  Expulsados: {', '.join(expulsados)}")
    if partido["eventos"]:
        print("Incidencias:")
        # sorted() es estable: respeta el orden de carga dentro del mismo minuto
        for e in sorted(partido["eventos"], key=lambda ev: ev["minuto"]):
            print(f"  {describir_evento(partido, e)}")
    recaudado = partido["vendidas"] * partido["precio"]
    print(
        f"Entradas: {partido['disponibles']} libres | {partido['vendidas']} vendidas"
        f" | Recaudado: ${recaudado:.2f}"
    )


def describir_evento(partido, evento):
    """Convierte un gol o tarjeta en una línea de texto."""
    if evento["en_contra"]:
        detalle = f"GOL para {partido[evento['lado']]}: {evento['jugador']} (en contra)"
    else:
        detalle = (
            f"{evento['tipo'].upper()} {partido[evento['lado']]}: {evento['jugador']}"
        )
    return f"{evento['minuto']}' {detalle}"


# ---------------------------------------------------------------- Alta

def cargar_jugadores(equipo):
    """Pide los jugadores de un equipo, sin nombres repetidos."""
    cantidad = pedir_entero(
        f"¿Cuántos jugadores vas a cargar de {equipo}? (0 a 30): ", 0, 30
    )
    jugadores = []
    while len(jugadores) < cantidad:
        nombre = pedir_texto(f"Jugador {len(jugadores) + 1} de {equipo}: ")
        if nombre.casefold() in [j.casefold() for j in jugadores]:
            print("Error: ya está cargado. Agregá apellido o número de camiseta.")
        else:
            jugadores.append(nombre)
    return jugadores


def crear_partido():
    """Crea un partido pendiente con sus jugadores y entradas."""
    global siguiente_id
    print("\n--- NUEVO PARTIDO ---")
    local = pedir_texto("Equipo local: ")
    visitante = pedir_texto("Equipo visitante: ")
    while local.casefold() == visitante.casefold():
        print("Error: un equipo no puede jugar contra sí mismo.")
        visitante = pedir_texto("Equipo visitante: ")
    partido = {
        "id": siguiente_id,
        "local": local,
        "visitante": visitante,
        "estado": "pendiente",
        "minuto": 0,
        "eventos": [],
        "jugadores": {
            "local": cargar_jugadores(local),
            "visitante": cargar_jugadores(visitante),
        },
        "disponibles": pedir_entero("Entradas a la venta: "),
        "vendidas": 0,
        "precio": pedir_precio("Precio de cada entrada ($): "),
    }
    partidos.append(partido)
    siguiente_id += 1
    print(f"Partido #{partido['id']} creado.")


# ---------------------------------------------------------------- En vivo

def elegir_lado(partido):
    """Pregunta por cuál de los dos equipos se registra algo."""
    print(f"1. {partido['local']}\n2. {partido['visitante']}")
    return "local" if pedir_entero("Equipo: ", 1, 2) == 1 else "visitante"


def elegir_jugador(partido, lado):
    """Elige un jugador habilitado (no expulsado) de un equipo."""
    habilitados = [
        j for j in partido["jugadores"][lado] if not esta_expulsado(partido, lado, j)
    ]
    for numero, jugador in enumerate(habilitados, start=1):
        print(f"{numero}. {jugador}")
    print(f"0. {SIN_IDENTIFICAR}")
    numero = pedir_entero("Jugador: ", 0, len(habilitados))
    return SIN_IDENTIFICAR if numero == 0 else habilitados[numero - 1]


def registrar_evento(partido, tipo):
    """Registra un gol, amarilla o roja en el minuto actual."""
    print("¿Para qué equipo es el gol?" if tipo == "gol" else "¿Qué equipo?")
    lado = elegir_lado(partido)
    en_contra = tipo == "gol" and confirmar("¿Fue gol en contra?")
    lado_jugador = lado
    if en_contra:
        lado_jugador = "visitante" if lado == "local" else "local"
    jugador = elegir_jugador(partido, lado_jugador)
    evento = {
        "tipo": tipo,
        "lado": lado,
        "jugador": jugador,
        "minuto": partido["minuto"],
        "en_contra": en_contra,
    }
    partido["eventos"].append(evento)
    print(f"Registrado: {describir_evento(partido, evento)}")
    if tipo == "amarilla" and esta_expulsado(partido, lado, jugador):
        print(f"Segunda amarilla: {jugador} queda expulsado.")


def avanzar_minutos(partido):
    """Suma minutos sin superar el máximo."""
    restantes = MINUTO_MAXIMO - partido["minuto"]
    if restantes == 0:
        print(f"El partido ya está en el minuto máximo ({MINUTO_MAXIMO}).")
        return
    partido["minuto"] += pedir_entero("¿Cuántos minutos avanzar?: ", 0, restantes)


def deshacer_ultimo(partido):
    """Borra la última incidencia cargada, previa confirmación."""
    if not partido["eventos"]:
        print("No hay incidencias para borrar.")
        return
    print(describir_evento(partido, partido["eventos"][-1]))
    if confirmar("¿Borrar esta incidencia?"):
        partido["eventos"].pop()
        print("Incidencia borrada.")


def controlar_partido():
    """Panel en vivo: minutos, goles, tarjetas y final del partido."""
    partido = elegir_partido()
    if partido is None:
        return
    if partido["estado"] == "pendiente":
        if not confirmar("¿Iniciar el partido?"):
            return
        partido["estado"] = "en juego"
    elif partido["estado"] == "finalizado":
        if not confirmar("Ya finalizó. ¿Reabrirlo para corregir?"):
            return
        partido["estado"] = "en juego"

    tipos = {"2": "gol", "3": "amarilla", "4": "roja"}
    while True:
        print(f"\n{resumen(partido)}")
        print("1. Avanzar minutos\n2. Gol\n3. Tarjeta amarilla\n4. Tarjeta roja")
        print("5. Borrar última incidencia\n6. Ver detalle\n7. Finalizar partido")
        print("0. Volver al menú")
        accion = input("Opción: ").strip()
        if accion == "1":
            avanzar_minutos(partido)
        elif accion in tipos:
            registrar_evento(partido, tipos[accion])
        elif accion == "5":
            deshacer_ultimo(partido)
        elif accion == "6":
            mostrar_detalle(partido)
        elif accion == "7":
            if confirmar("¿Confirmás el resultado final?"):
                partido["estado"] = "finalizado"
                print(f"Final: {resumen(partido)}")
                return
        elif accion == "0":
            return
        else:
            print("Opción no válida.")


# ---------------------------------------------------------------- Estadísticas

def ver_partidos():
    """Lista todos los partidos con su detalle."""
    if not partidos:
        print("Todavía no hay partidos cargados.")
    for partido in partidos:
        mostrar_detalle(partido)


def ver_resultados():
    """Muestra solo los partidos finalizados."""
    finalizados = [p for p in partidos if p["estado"] == "finalizado"]
    if not finalizados:
        print("Todavía no hay partidos finalizados.")
    for partido in finalizados:
        print(resumen(partido))


def calcular_tabla():
    """Arma la tabla (3 puntos por victoria, 1 por empate)."""
    tabla = {}
    for partido in partidos:
        if partido["estado"] != "finalizado":
            continue
        for lado, rival in (("local", "visitante"), ("visitante", "local")):
            clave = partido[lado].casefold()
            fila = tabla.setdefault(
                clave,
                {"equipo": partido[lado], "pj": 0, "g": 0, "e": 0, "p": 0,
                 "gf": 0, "gc": 0, "pts": 0},
            )
            favor = contar_goles(partido, lado)
            contra = contar_goles(partido, rival)
            fila["pj"] += 1
            fila["gf"] += favor
            fila["gc"] += contra
            if favor > contra:
                fila["g"] += 1
                fila["pts"] += 3
            elif favor == contra:
                fila["e"] += 1
                fila["pts"] += 1
            else:
                fila["p"] += 1
    # Desempate: puntos, diferencia de gol, goles a favor y nombre
    return sorted(
        tabla.values(),
        key=lambda f: (-f["pts"], -(f["gf"] - f["gc"]), -f["gf"], f["equipo"].casefold()),
    )


def ver_tabla():
    """Imprime la tabla de posiciones."""
    filas = calcular_tabla()
    if not filas:
        print("La tabla aparece cuando finalice al menos un partido.")
        return
    print(f"\n{'#':<3}{'Equipo':<16}{'PTS':>4}{'PJ':>4}{'G':>3}{'E':>3}{'P':>3}"
          f"{'GF':>4}{'GC':>4}{'DG':>4}")
    for puesto, f in enumerate(filas, start=1):
        print(f"{puesto:<3}{f['equipo'][:15]:<16}{f['pts']:>4}{f['pj']:>4}{f['g']:>3}"
              f"{f['e']:>3}{f['p']:>3}{f['gf']:>4}{f['gc']:>4}{f['gf'] - f['gc']:>+4}")


def ver_goleadores():
    """Ranking de goleadores (no cuenta goles en contra)."""
    goles = {}
    for partido in partidos:
        for e in partido["eventos"]:
            if e["tipo"] != "gol" or e["en_contra"] or e["jugador"] == SIN_IDENTIFICAR:
                continue
            equipo = partido[e["lado"]]
            clave = (e["jugador"].casefold(), equipo.casefold())
            fila = goles.setdefault(clave, [e["jugador"], equipo, 0])
            fila[2] += 1
    if not goles:
        print("Todavía no hay goleadores.")
        return
    ranking = sorted(goles.values(), key=lambda f: (-f[2], f[0].casefold()))
    for jugador, equipo, total in ranking:
        print(f"{total} - {jugador} ({equipo})")


# ---------------------------------------------------------------- Otras opciones

def comprar_entradas():
    """Vende entradas de un partido que no haya finalizado."""
    partido = elegir_partido()
    if partido is None:
        return
    if partido["estado"] == "finalizado":
        print("El partido ya finalizó: no se venden entradas.")
        return
    if partido["disponibles"] == 0:
        print("Entradas agotadas.")
        return
    print(f"Libres: {partido['disponibles']} | Precio: ${partido['precio']:.2f}")
    cantidad = pedir_entero("¿Cuántas querés? (0 para cancelar): ", 0, partido["disponibles"])
    if cantidad == 0:
        print("Compra cancelada.")
        return
    partido["disponibles"] -= cantidad
    partido["vendidas"] += cantidad
    print(f"Compra realizada. Total: ${cantidad * partido['precio']:.2f}")


def buscar_por_equipo():
    """Busca partidos por nombre de equipo, sin distinguir mayúsculas."""
    termino = pedir_texto("Equipo a buscar: ").casefold()
    encontrados = [
        p for p in partidos
        if termino in p["local"].casefold() or termino in p["visitante"].casefold()
    ]
    if not encontrados:
        print("No se encontraron partidos con ese equipo.")
    for partido in encontrados:
        print(resumen(partido))


def eliminar_partido():
    """Elimina un partido, previa confirmación."""
    partido = elegir_partido()
    if partido is None:
        return
    if confirmar(f"¿Eliminar definitivamente el partido #{partido['id']}?"):
        partidos.remove(partido)
        print("Partido eliminado.")


def main():
    """Menú principal."""
    opciones = {
        "1": ("Crear partido", crear_partido),
        "2": ("Ver partidos en detalle", ver_partidos),
        "3": ("Controlar partido en vivo", controlar_partido),
        "4": ("Resultados", ver_resultados),
        "5": ("Tabla de posiciones", ver_tabla),
        "6": ("Goleadores", ver_goleadores),
        "7": ("Comprar entradas", comprar_entradas),
        "8": ("Buscar por equipo", buscar_por_equipo),
        "9": ("Eliminar partido", eliminar_partido),
    }
    try:
        while True:
            print("\n=== LIGA DEL PUEBLO ===")
            for numero, (nombre, _) in opciones.items():
                print(f"{numero}. {nombre}")
            print("0. Salir")
            opcion = input("Elegí una opción: ").strip()
            if opcion == "0":
                break
            if opcion in opciones:
                opciones[opcion][1]()
            else:
                print("Opción no válida.")
    except (KeyboardInterrupt, EOFError):
        print("\nPrograma interrumpido.")
    print("¡Hasta la próxima fecha!")


if __name__ == "__main__":
    main()
