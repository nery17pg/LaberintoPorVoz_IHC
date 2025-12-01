import pygame
import speech_recognition as sr
import threading
import time
import sys
import queue

pygame.init()

# Dimensiones y diseño de pantalla
ANCHO = 1200
ALTO = 750
pantalla = pygame.display.set_mode((ANCHO, ALTO))
pygame.display.set_caption("Laberinto por voz")

# Colores
BLANCO = (255, 255, 255)
AZUL = (101, 178, 207)  
VERDE = (93, 186, 61)
ROJO = (255, 0, 0)
NEGRO = (0, 0, 0)
NARANJA = (230, 150, 41)
GRIS = (100, 100, 100)
GRIS_CLARO = (200, 200, 200)

# Matriz del laberinto
LABERINTO = [
    [-1, -1, -1, -1, -1, -1, -1, -1, -1, -1, -1, -1, -1, -1, -1, -1, -1, -1, -1],
    [-1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, -1],
    [-1, 0, 1, 1, 1, 1, 1, 0, 1, 1, 1, 1, 1, 0, 1, 1, 1, 1, 3],
    [-1, 0, 1, 0, 0, 0, 0, 0, 1, 0, 1, 0, 0, 0, 1, 0, 0, 0, -1],
    [-1, 0, 1, 1, 1, 1, 1, 1, 1, 0, 1, 0, 1, 1, 1, 0, 1, 0, -1],
    [-1, 0, 1, 0, 0, 0, 0, 0, 0, 0, 1, 0, 1, 0, 0, 0, 1, 0, -1],
    [-1, 0, 1, 1, 1, 0, 1, 1, 1, 1, 1, 0, 1, 0, 1, 1, 1, 0, -1],
    [-1, 0, 0, 0, 1 ,0, 1, 0, 0, 0, 0, 0, 1, 0, 0, 0, 1, 0, -1],
    [2, 1, 1, 0, 1, 0, 1, 1, 1, 1, 1, 0, 1, 1, 1, 0, 1, 0, -1],
    [-1, 0, 1, 0, 1, 0, 0, 0, 0, 0, 1, 0, 0, 0, 1, 0, 1, 0, -1],
    [-1, 0, 1, 0, 1, 1, 1, 0, 1, 1, 1, 0, 1, 0, 1, 1, 1, 0, -1],
    [-1, 0, 1, 0, 1, 0, 0, 0, 1, 0, 1, 0, 1, 0, 0, 0, 1, 0, -1],
    [-1, 0, 1, 1, 1, 0, 1, 1, 1, 0, 1, 1, 1, 1, 1, 0, 1, 0, -1],
    [-1, 0, 0, 0, 0, 0, 1, 0, 0, 0, 1, 0, 0, 0, 0, 0, 1, 0, -1],
    [-1, 0, 1, 1, 1, 1, 1, 0, 1, 1, 1, 0, 1, 1, 1, 1, 1, 0, -1],
    [-1, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0, -1],
    [-1, 0, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 0, -1],
    [-1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, -1],
    [-1, -1, -1, -1, -1, -1, -1, -1, -1, -1, -1, -1, -1, -1, -1, -1, -1, -1, -1]
]

# Configuración de elementos del laberinto
TAMAÑO_CELDA = 35
MARGEN_X = (ANCHO - len(LABERINTO[0]) * TAMAÑO_CELDA) // 2
MARGEN_Y = 45

# Estados del juego
ESTADO_TUTORIAL = "tutorial"
ESTADO_LISTO = "listo"
ESTADO_JUGANDO = "jugando"
ESTADO_GANADO = "ganado"

# Configuración del personaje
class Personaje:
    # Función: Creación del personaje
    def __init__(self):
        self.imagenes = {
            "inicial": pygame.transform.scale(pygame.image.load("images/capibara8_frente.png"), (30, 30)),
            "arriba": pygame.transform.scale(pygame.image.load("images/capibara8_arriba.png"), (30, 30)),
            "abajo": pygame.transform.scale(pygame.image.load("images/capibara8_abajo.png"), (30, 30)),
            "izquierda": pygame.transform.scale(pygame.image.load("images/capibara8_izquierda.png"), (30, 30)),
            "derecha": pygame.transform.scale(pygame.image.load("images/capibara8_derecha.png"), (30, 30))
            }

        self.imagen_actual = self.imagenes["inicial"]
        self.grid_x = 0
        self.grid_y = 8
        self.rect = self.imagen_actual.get_rect()
        self.actualizar_posicion()
        self.estado = "inicial"
        self.ganado = False

    # Función: Cambiar al personaje de posición
    def actualizar_posicion(self):
        self.rect.centerx = MARGEN_X + self.grid_x * TAMAÑO_CELDA + TAMAÑO_CELDA // 2
        self.rect.centery = MARGEN_Y + self.grid_y * TAMAÑO_CELDA + TAMAÑO_CELDA // 2

    # Función: No mover en límites no permitidos del laberinto
    def puede_moverse(self, nueva_x, nueva_y):
        if nueva_y < 0 or nueva_y >= len(LABERINTO):
            return False
        if nueva_x < 0 or nueva_x >= len(LABERINTO[0]):
            return False
        celda = LABERINTO[nueva_y][nueva_x]
        return celda > 0

    # Función: Movimientos del personaje
    def mover(self, direccion):
        if self.ganado:
            return False
            
        nueva_x = self.grid_x
        nueva_y = self.grid_y
        
        if direccion == "arriba":
            nueva_y -= 1
        elif direccion == "abajo":
            nueva_y += 1
        elif direccion == "izquierda":
            nueva_x -= 1
        elif direccion == "derecha":
            nueva_x += 1
        
        if self.puede_moverse(nueva_x, nueva_y):
            self.grid_x = nueva_x
            self.grid_y = nueva_y
            self.estado = direccion
            self.imagen_actual = self.imagenes[direccion]
            self.actualizar_posicion()
            
            # Al estar en cuadro verde de laberinto es que ganó
            if LABERINTO[nueva_y][nueva_x] == 3:
                self.ganado = True
                print("¡GANASTE!")
                pygame.event.post(pygame.event.Event(pygame.USEREVENT, {"ganaste": True}))
            
            threading.Timer(0.3, self.volver_inicial).start()
            return True
        else:
            print("¡No puedes moverte ahí! Hay una pared.")
            return False

    # Regresa al inicio
    def volver_inicial(self):
        if self.estado != "inicial" and not self.ganado:
            self.estado = "inicial"
            self.imagen_actual = self.imagenes["inicial"]

    def dibujar(self, superficie):
        superficie.blit(self.imagen_actual, self.rect)

# Configuración del micrófono 
class ReconocedorVoz:
    # Función: Calibrar micrófono
    def __init__(self):
        self.recognizer = sr.Recognizer()
        self.microphone = sr.Microphone()
        self.escuchando = False
        self.cola_comandos = queue.Queue()
        
        self.recognizer.energy_threshold = 4000
        self.recognizer.dynamic_energy_threshold = True
        self.recognizer.pause_threshold = 0.5
        self.recognizer.phrase_threshold = 0.1
        
        print("Calibrando micrófono...")
        try:
            with self.microphone as source:
                self.recognizer.adjust_for_ambient_noise(source, duration=2)
            print(f"Micrófono calibrado (umbral: {self.recognizer.energy_threshold})")
        except Exception as e:
            print(f"Error al calibrar: {e}")
        
        # Comandos autorizados
        self.comandos = {
            "arriba": ["arriba", "arri", "arr"],
            "abajo": ["abajo", "aba", "bajo"],
            "izquierda": ["izquierda", "izq", "izqui", "izquier"],
            "derecha": ["derecha", "der", "dere"],
            "siguiente": ["siguiente", "sigui", "siguien"],
            "empezar": ["empezar", "empe", "jugar"],
            "iniciar": ["iniciar", "ini"],
            "cerrar": ["cerrar", "ce", "cerra"]
        }
    
    # Función: Fluidez al detectar comandos
    def escuchar_continuamente(self):
        self.escuchando = True
        while self.escuchando:
            try:
                with self.microphone as source:
                    audio = self.recognizer.listen(source, timeout=2, phrase_time_limit=2)
                
                try:
                    comando = self.recognizer.recognize_google(audio, language='es-ES').lower()
                    print(f"Escuchado: '{comando}'")
                    
                    comando_procesado = self.procesar_comando(comando)
                    if comando_procesado:
                        self.cola_comandos.put(comando_procesado)
                        print(f"Comando reconocido: {comando_procesado.upper()}")
                    else:
                        # Guardar comando no procesado para mostrar
                        self.cola_comandos.put(("sin_procesar", comando))
                        print(f"Comando no reconocido: '{comando}'")
                        
                except sr.UnknownValueError:
                    pass
                except sr.RequestError as e:
                    print(f"Error del servicio: {e}")
                    time.sleep(1)
                    
            except sr.WaitTimeoutError:
                pass
            except Exception as e:
                print(f"Error inesperado: {e}")
                time.sleep(0.5)
    
    # Función: Procesamiento del comando comparando con las variaciones y comandos autorizados
    def procesar_comando(self, comando):
        for direccion, variantes in self.comandos.items():
            for variante in variantes:
                if variante in comando:
                    return direccion
        return None
    
    # Función: Revisar si el comando está dentro de las variaciones del comando principal
    def obtener_comando(self):
        try:
            resultado = self.cola_comandos.get_nowait()
            if isinstance(resultado, tuple):
                return resultado
            return resultado
        except queue.Empty:
            return None
    
    # Función: Detener micrófono
    def detener_escucha(self):
        self.escuchando = False

# Configuración total del juego
class Juego:
    # Función: Inicialización del juego con las configuraciones del personaje y micrófono
    def __init__(self):
        self.personaje = Personaje()
        self.reconocedor = ReconocedorVoz()
        self.ejecutando = True
        self.fuente_grande = pygame.font.Font(None, 48) 
        self.fuente = pygame.font.Font(None, 32)
        self.fuente_pequeña = pygame.font.Font(None, 24)
        self.fuente_muy_pequeña = pygame.font.Font(None, 20)
        self.ultimo_comando = ""
        self.tiempo_ultimo_comando = 0
        self.movimientos = 0
        
        # Estado del tutorial
        self.estado_juego = ESTADO_TUTORIAL
        self.pagina_tutorial = 0
        self.tutorial_paginas = [
            "images/inicio.png",
            "images/tutorial_1.png",
            "images/tutorial_2.png",
            "images/tutorial_3.png",
            "images/jugar.png"
        ]

        try:
            self.fondo = pygame.image.load("images/fondo.jpg")
            self.fondo = pygame.transform.scale(self.fondo, (ANCHO, ALTO))
        except:
            self.fondo = pygame.Surface((ANCHO, ALTO))
            self.fondo.fill((200, 230, 200))

        # Iniciar hilo de reconocimiento de voz
        self.hilo_voz = threading.Thread(target=self.reconocedor.escuchar_continuamente)
        self.hilo_voz.daemon = True
        self.hilo_voz.start()
        
        print("\n" + "="*50)
        print("LABERINTO POR VOZ")
        print("="*50)
        print("Sistema de control adaptativo activado")
        print("Tutorial interactivo disponible")
        print("="*50 + "\n")
    
    # Función: Aparición del tutorial
    def dibujar_tutorial(self):
        pantalla.blit(self.fondo, (0, 0))

        # Mostrar la imagen por página
        ruta_imagen = self.tutorial_paginas[self.pagina_tutorial]
        try:
            imagen = pygame.image.load(ruta_imagen)
            imagen = pygame.transform.scale(imagen, (ANCHO, ALTO))
            pantalla.blit(imagen, (0, 0))
        except:
            pantalla.fill((0, 0, 0)) 

        # Paginación del tutorial
        progreso = self.fuente_pequeña.render(
            f"Página {self.pagina_tutorial + 1} de {len(self.tutorial_paginas)}",
            True,
            NEGRO
        )
        pantalla.blit(progreso, (ANCHO//2 - progreso.get_width()//2, ALTO - 80))

        # Último comando detectado
        tiempo_transcurrido = time.time() - self.tiempo_ultimo_comando
        if tiempo_transcurrido < 2 and self.ultimo_comando:
            ultimo_text = self.fuente_muy_pequeña.render(
                f"Escuchado: '{self.ultimo_comando}'",
                True,
                NEGRO
            )
            pantalla.blit(ultimo_text, (ANCHO//2 - ultimo_text.get_width()//2, ALTO - 50))

        # Opción de ESPACIO para avanzar en el tutorial
        respaldo_text = self.fuente_muy_pequeña.render(
            "Respaldo: Presiona ESPACIO para continuar",
            True,
            GRIS
        )
        pantalla.blit(respaldo_text, (10, ALTO - 25))
    
    # Función: Dibujar el laberinto en su página
    def dibujar_laberinto(self):
        for fila in range(len(LABERINTO)):
            for col in range(len(LABERINTO[0])):
                x = MARGEN_X + col * TAMAÑO_CELDA
                y = MARGEN_Y + fila * TAMAÑO_CELDA
                celda = LABERINTO[fila][col]
                
                # Configuración de las celdas
                # 0 = pared, 1 = pasillo, 2 = salida, 3 = meta, -1 = límites de contorno
                if celda == 0:
                    pygame.draw.rect(pantalla, NEGRO, (x, y, TAMAÑO_CELDA, TAMAÑO_CELDA))
                    pygame.draw.rect(pantalla, GRIS, (x, y, TAMAÑO_CELDA, TAMAÑO_CELDA), 2)
                elif celda == 1:
                    pygame.draw.rect(pantalla, AZUL, (x, y, TAMAÑO_CELDA, TAMAÑO_CELDA))
                    pygame.draw.rect(pantalla, BLANCO, (x, y, TAMAÑO_CELDA, TAMAÑO_CELDA), 1)
                elif celda == 2:
                    pygame.draw.rect(pantalla, NARANJA, (x, y, TAMAÑO_CELDA, TAMAÑO_CELDA))
                    pygame.draw.rect(pantalla, BLANCO, (x, y, TAMAÑO_CELDA, TAMAÑO_CELDA), 2)
                elif celda == 3:
                    pygame.draw.rect(pantalla, VERDE, (x, y, TAMAÑO_CELDA, TAMAÑO_CELDA))
                    pygame.draw.rect(pantalla, BLANCO, (x, y, TAMAÑO_CELDA, TAMAÑO_CELDA), 2)
                elif celda == -1:
                    pygame.draw.rect(pantalla, BLANCO, (x, y, TAMAÑO_CELDA, TAMAÑO_CELDA))
    
    # Función: Estados del juego y acciones del personaje
    def manejar_eventos(self):
        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                self.ejecutando = False
            elif evento.type == pygame.USEREVENT:
                if "ganaste" in evento.dict and evento.dict["ganaste"]:
                    self.estado_juego = ESTADO_GANADO
                    return
            elif evento.type == pygame.KEYDOWN:
                if evento.key == pygame.K_ESCAPE:
                    self.ejecutando = False
                elif evento.key == pygame.K_SPACE:

                    # Durante el tutorial
                    if self.estado_juego == ESTADO_TUTORIAL:
                        self.pagina_tutorial += 1
                        print(f"[TECLADO] Avanzando a página {self.pagina_tutorial + 1}")
                        if self.pagina_tutorial >= len(self.tutorial_paginas):
                            print("Tutorial completado, iniciando juego...")
                            self.estado_juego = ESTADO_JUGANDO
                            return
                    elif self.estado_juego == ESTADO_LISTO:
                        print("\n[TECLADO] ¡Juego iniciado!\n")
                        self.estado_juego = ESTADO_JUGANDO
                        return

                # Jugando en el laberinto
                elif self.estado_juego == ESTADO_JUGANDO:
                    if evento.key == pygame.K_UP:
                        if self.personaje.mover("arriba"):
                            self.movimientos += 1
                    elif evento.key == pygame.K_DOWN:
                        if self.personaje.mover("abajo"):
                            self.movimientos += 1
                    elif evento.key == pygame.K_LEFT:
                        if self.personaje.mover("izquierda"):
                            self.movimientos += 1
                    elif evento.key == pygame.K_RIGHT:
                        if self.personaje.mover("derecha"):
                            self.movimientos += 1

    # Función: Cambiar comando cada que uno nuevo sea detectado y escuchado
    def actualizar(self):
        comando = self.reconocedor.obtener_comando()
        
        if comando:
            # Manejar comandos no procesados
            if isinstance(comando, tuple) and comando[0] == "sin_procesar":
                self.ultimo_comando = comando[1]
                self.tiempo_ultimo_comando = time.time()
                return
            
            # Guardar último comando
            self.ultimo_comando = comando
            self.tiempo_ultimo_comando = time.time()
            print(f"Estado: {self.estado_juego}, Comando: {comando}")

            # Cuando ya esté terminado el juego espera un comando para terminar
            if self.estado_juego == ESTADO_GANADO and comando == "cerrar":
                print("\n[VOZ] Comando 'cerrar' detectado. Cerrando juego...")
                self.ejecutando = False
                return

            if self.estado_juego == ESTADO_TUTORIAL:
                
                # Durante el tutorial recibe estos comandos
                if self.pagina_tutorial == 0:
                    if comando == "iniciar":
                        self.pagina_tutorial = 1
                        print("Página 1 completada. Avanzando a página 2...")
                    else:
                        print(f"Esperaba 'iniciar', recibí '{comando}'")

                elif 1 <= self.pagina_tutorial <= 3:
                    if comando == "siguiente":
                        self.pagina_tutorial += 1
                        print(f"Avanzando a página {self.pagina_tutorial + 1}")
                    else:
                        print(f"Esperaba 'siguiente', recibí '{comando}'")

                elif self.pagina_tutorial == 4:
                    if comando == "empezar":
                        print("Tutorial completado. ¡Iniciando juego!")
                        self.estado_juego = ESTADO_JUGANDO
                    else:
                        print(f"Esperaba 'empezar', recibí '{comando}'")

            # Esperando comando para comenzar el juego
            elif self.estado_juego == ESTADO_LISTO:
                if comando == "empezar" or any(p in comando for p in ["empe", "empez", "empeza", "em"]):
                    self.estado_juego = ESTADO_JUGANDO
                    print("\n¡Juego iniciado! Buena suerte.\n")
                else:
                    print(f"Esperaba 'empezar', recibí '{comando}'")

            # Esperando comandos para mover al personaje
            elif self.estado_juego == ESTADO_JUGANDO and not self.personaje.ganado:
                if comando in ["arriba", "abajo", "izquierda", "derecha"]:
                    if self.personaje.mover(comando):
                        self.movimientos += 1
                    
                    if self.personaje.ganado:
                        self.estado_juego = ESTADO_GANADO

    # Función: Pantallas a aparecer dependiendo del estado del juego
    def dibujar(self):
        # Si está en el tutorial
        if self.estado_juego == ESTADO_TUTORIAL or self.estado_juego == ESTADO_LISTO:
            self.dibujar_tutorial()
        
        else:
            pantalla.blit(self.fondo, (0, 0))
            
            # Título
            titulo = self.fuente_grande.render("LABERINTO POR VOZ - CAPIBARA DEL 8", True, NEGRO)
            titulo_rect = titulo.get_rect(center=(ANCHO//2, 30))
            pantalla.blit(titulo, titulo_rect)
            
            # Dibujar laberinto
            self.dibujar_laberinto()
            
            # Dibujar personaje
            self.personaje.dibujar(pantalla)
            
            # Contador de movimientos
            movs = self.fuente_pequeña.render(f"Movimientos: {self.movimientos}", True, NEGRO)
            pantalla.blit(movs, (10, 10))
            
            # Último comando
            tiempo_transcurrido = time.time() - self.tiempo_ultimo_comando
            if tiempo_transcurrido < 1.5 and self.ultimo_comando:
                comando_text = self.fuente.render(
                    f"{self.ultimo_comando.upper()}",
                    True,
                    VERDE
                )
                comando_rect = comando_text.get_rect(center=(ANCHO//2, ALTO - 30))
                pygame.draw.rect(pantalla, BLANCO, comando_rect.inflate(20, 10))
                pantalla.blit(comando_text, comando_rect)
            
            # Mensaje de victoria
            if self.estado_juego == ESTADO_GANADO:
                overlay = pygame.Surface((ANCHO, ALTO))
                overlay.set_alpha(200)
                overlay.fill(BLANCO)
                pantalla.blit(overlay, (0, 0))
                
                victoria1 = self.fuente_grande.render("¡FELICIDADES!", True, VERDE)
                victoria2 = self.fuente.render(f"Completaste el laberinto en {self.movimientos} movimientos", True, NEGRO)
                victoria3 = self.fuente_pequeña.render("Di 'CERRAR' para salir del juego", True, NEGRO)

                pantalla.blit(victoria1, (ANCHO//2 - victoria1.get_width()//2, ALTO//2 - 60))
                pantalla.blit(victoria2, (ANCHO//2 - victoria2.get_width()//2, ALTO//2))
                pantalla.blit(victoria3, (ANCHO//2 - victoria3.get_width()//2, ALTO//2 + 40))

        pygame.display.flip()
    
    # Función: Ejecución del juego
    def ejecutar(self):
        reloj = pygame.time.Clock()
        
        while self.ejecutando:
            self.manejar_eventos()
            self.actualizar()
            self.dibujar()
            reloj.tick(60)
        
        print("\nCerrando el juego...")
        self.reconocedor.detener_escucha()
        pygame.quit()
        sys.exit()

if __name__ == "__main__":
    print("Iniciando laberinto...")
    print()
    
    try:
        juego = Juego()
        juego.ejecutar()
    except KeyboardInterrupt:
        print("\n\nJuego interrumpido por el usuario")
        pygame.quit()
        sys.exit()
    except Exception as e:
        print(f"\nError al ejecutar el juego: {e}")
        pygame.quit()
        sys.exit(1)