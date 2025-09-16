from machine import Pin, mem32, ADC, TouchPad
from time import sleep_ms, sleep

modo = 0  # 0 semaforo, 1 cardiaco

# Configuración pines de modo cardiaco
led = Pin(0, Pin.OUT)
buzzer = Pin(26, Pin.OUT)

touch = TouchPad(Pin(33))

# --- Pines de salida ---
salida = [25,17,16,27,14,12,13,5,23,19,18,21,22,2,4,0]
for i in range(0,16):
    Pin(salida[i], Pin.OUT)

# Configuración del potenciometro
potenciometro = ADC(39)
potenciometro.atten(ADC.ATTN_11DB)
potenciometro.width(ADC.WIDTH_12BIT)    

GPIO = 0x03FF44004

def cambiar_modo(pin):
    global modo
    modo = not modo
    print("Modo cambiado:", "Semaforo" if modo == 0 else "Cardiaco")
    sleep(2)

# Pulsador peatonal
bandera = 0

def interrupcion(pin):
    global bandera
    print("Solo peatonales verdes")
    bandera = 1

pulsador_peatonal = Pin(32, Pin.IN)
pulsador_peatonal.irq(trigger=Pin.IRQ_RISING, handler=interrupcion)

#Pulsador modo cardiaco    
pulsador_cardiaco = Pin(15, Pin.IN, Pin.PULL_DOWN)
pulsador_cardiaco.irq(trigger=Pin.IRQ_RISING, handler=cambiar_modo)

# Funcionamiento modo cardiaco
def modo_cardiaco():
    valor = touch.read()
    print("Touch valor:", valor)
    if valor < 100:
        print("Buzzer ON")
        buzzer.on()
        led.on()
        mem32[GPIO] = 0B0100000000000000000000000001
    else:
        print("Buzzer OFF")
        buzzer.off()
        led.off()
    sleep(0.1)

# Funcionamiento normal del semaforo
def modo_semaforo():
    global bandera
    valor = potenciometro.read()
    print("Valor del potenciometro:", valor)

# ================= SEMÁFORO 1-2 =================

    # PASO 1: Verde (autos 1-2)
    mem32[GPIO] = 0B0010101000010000000000100001 #V125, V223, R35, R421, P1R00, P2V17
    sleep_ms(6000) # Numero de cedula 

    # PARPADEO Verde 1 y 2 
    for i in range(3):
        mem32[GPIO] = 0B0000001000010000000000100001  # Verde apagado
        sleep_ms(500)
        mem32[GPIO] = 0B0010101000010000000000100001  # Verde encendido
        sleep_ms(500)
        
    mem32[GPIO] = 0B1000001010010000000000100001 # Amarillo 1 y 2
    sleep_ms(3000+valor)
    mem32[GPIO] = 0B0000011001100100000000100000 # Rojo 1, 2, 3, 4, peatonal 
    sleep_ms(5000+valor)
     
    for i in range(5):
        mem32[GPIO] = 0B0000001001000100000000100000 # Rojo 1, 2, 3, 4, peatonal V1, V2
        sleep_ms(400)
        mem32[GPIO] = 0B0000011001100100000000100000 # Rojo 1, 2, 3, 4, peatonal 
        sleep_ms(400)
         
    mem32[GPIO] = 0B0000001001010100000000100001 # Rojo 1, 2, 3, 4
    sleep_ms(9000+valor)
    mem32[GPIO] = 0B0000000001010101000000000101 # Verde 3 y 4
    sleep_ms(9000+valor)
    
    for i in range(3):
        mem32[GPIO] = 0B0000000001010100000000000101 # Verde 4, Titila 3 (Apaga)
        sleep_ms(500)
        mem32[GPIO] = 0B0000000001010101000000000101 # Verde 3 y 4 (Enciende)
        sleep_ms(500)
    
    mem32[GPIO] = 0B0000000001010110000000000101 
    sleep_ms(5000+valor)
    mem32[GPIO] = 0B0010000001010000000000100101 
    sleep_ms(5000+valor)
    
    for i in range(3):
        mem32[GPIO] = 0B0010000001010000000000100001 # Titila verde 4 (Apagado)
        sleep_ms(500)
        mem32[GPIO] = 0B0010000001010000000000100101 
        sleep_ms(500)
        
    mem32[GPIO] = 0B0010000001010000000000110001 
    sleep_ms(5000+valor)

    if bandera == 1:
        # Si se presiona el pulsador para los peatonales
        mem32[GPIO] = 0B1000110000010000000000100100
        sleep_ms(6000)
        for _ in range(3):
            mem32[GPIO] = 0B0000010000010000000000100100
            sleep_ms(1000)
            mem32[GPIO] = 0B1000110000010000000000100100
            sleep_ms(1000)
        bandera = 0
   


# --- Bucle principal ---
while True:
    if modo == 0:
        modo_semaforo()
    else:
        modo_cardiaco()

        