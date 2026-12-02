from machine import Pin, I2C, ADC, PWM
from time import sleep_ms, ticks_ms, ticks_diff, time
import random

MAX_DUTY = 1023
MAX_DIST = 14                   # distance de Manhattan max sur une grille 8x8
SEUIL_BAS, SEUIL_HAUT = 1200, 2900
ADDR = 0x70

# --- Passive Buzzer (indice de proximité) ---
buzzer = PWM(Pin(8, Pin.OUT))

# --- Joystick et Bouton ---
adc_x = ADC(Pin.board.A6); adc_x.atten(ADC.ATTN_11DB)
adc_y = ADC(Pin.board.A7); adc_y.atten(ADC.ATTN_11DB)
btn = Pin(5, Pin.IN, Pin.PULL_UP)

# --- Matrice HT16K33 ---
i2c = I2C(0, scl=Pin(Pin.board.A5), sda=Pin(Pin.board.A4))
i2c.writeto(ADDR, bytes([0x21]))   # oscillateur on
i2c.writeto(ADDR, bytes([0x81]))   # affichage on
i2c.writeto(ADDR, bytes([0xE4]))   # luminosité

# --- Digital Tilt Sensor  ---
tiltsensor = 2
tilt = Pin(Pin.board.D6, Pin.IN, Pin.PULL_UP)

# --- Variables de gestion du son non-bloquant ---
sound_start = 0
sound_duration = 0
sound_active = False

def play_tone(frequency, duration_ms):
    """Joue une note de manière bloquante (utile pour la fin du jeu)."""
    if frequency == 0:
        buzzer.duty(0)
    else:
        buzzer.freq(frequency)
        buzzer.duty(512)
    sleep_ms(duration_ms)
    buzzer.duty(0)

def start_tone_async(frequency, duration_ms):
    """Démarre un son immédiatement sans bloquer le reste du programme."""
    global sound_start, sound_duration, sound_active
    if frequency > 0:
        buzzer.freq(frequency)
        buzzer.duty(512)
        sound_start = ticks_ms()
        sound_duration = duration_ms
        sound_active = True

def check_sound_timeout():
    """Vérifie si le temps du son asynchrone est écoulé et coupe le buzzer."""
    global sound_active
    if sound_active and ticks_diff(ticks_ms(), sound_start) >= sound_duration:
        buzzer.duty(0)
        sound_active = False

def show(rows):
    """Envoie les 8 lignes en une seule écriture I2C (pas de scintillement)."""
    buf = bytearray(17)            # buf[0] = adresse de départ (0)
    for y in range(8):
        buf[1 + 2 * y] = rows[y]
    i2c.writeto(ADDR, buf)


def definir_map():
    # une LED secrète par ligne : position de colonne 0..7
    return [random.randrange(8) for _ in range(8)]


def set_indice(dist):
    """Plus on est proche, plus le vert est fort et le rouge faible."""
    # proche = 1 - min(dist, MAX_DIST) / MAX_DIST


def lire_direction():
    x, y = adc_x.read(), adc_y.read()
    dx = 1 if x > SEUIL_HAUT else -1 if x < SEUIL_BAS else 0
    dy = 1 if y > SEUIL_HAUT else -1 if y < SEUIL_BAS else 0
    # une seule direction à la fois : la plus forte
    if dx and dy:
        if abs(x - 2048) > abs(y - 2048):
            dy = 0
        else:
            dx = 0
    return dx, dy   # inversez les signes si les axes sont à l'envers


def effacer_ecran():
    print("\033[2J\033[H", end="")


# --- Initialisation du jeu ---
secret = definir_map()
print(secret)                        # à retirer pour jouer vraiment
trouvees = [0] * 8                   # LEDs déjà découvertes (bitmask par ligne)
index = 0                            # ligne actuellement recherchée
cursor_x, cursor_y = 0, 0

effacer_ecran()
print("=== JEU : TROUVE LA CLE ===")
print("Deplacez le joystick pour choisir une LED.")
print("Cliquez sur le bouton pour valider.")

last_btn = btn.value()
last_dir = (0, 0)
flash = False
last_flash = ticks_ms()

try:
    while index < 8:
        # Vérification et coupure automatique du son en arrière-plan
        check_sound_timeout()

        # Déplacement (un pas par poussée)
        d = lire_direction()
        if d != (0, 0) and d != last_dir:
            cursor_x = max(0, min(7, cursor_x + d[0]))
            cursor_y = max(0, min(7, cursor_y + d[1]))
        last_dir = d

        # Clignotement du curseur
        if ticks_diff(ticks_ms(), last_flash) > 200:
            flash = not flash
            last_flash = ticks_ms()
            if flash:
                # Déclenche un bip très court (50 ms) non-bloquant lors du flash
                start_tone_async(440, 50)
          
        rows = trouvees[:]
        if flash:
            rows[cursor_y] |= 1 << cursor_x
        show(rows)

        # Indice lumineux : distance à la LED recherchée (ligne `index`)
        dist = abs(cursor_x - secret[index]) + abs(cursor_y - index)
        set_indice(dist)

        # Validation
        cur_btn = btn.value()
        if last_btn != cur_btn and cur_btn == 0:
            effacer_ecran()
            if cursor_x == secret[index] and cursor_y == index:
                trouvees[index] = 1 << cursor_x
                index += 1
                print("Felicitations, vous avez trouve une partie de la cle !")
                # Bip de confirmation de réussite (bloquant, volontaire ici)
                play_tone(880, 150)
            else:
                print("Dommage, cette lumiere ne fait pas partie de la cle.")
                # Bip d'erreur (bloquant)
                play_tone(220, 300)
        last_btn = cur_btn
        sleep_ms(20) # Temps de boucle réduit pour un joystick hyper réactif

    show(trouvees)
    print("Felicitations, vous avez trouve la cle !")
    tiltValue = 1
    lastTilt = tilt.value()
    porte = "locked"
    
    while porte != "unlocked":
        tiltValue = tilt.value()
        if tiltValue == 0 and tiltValue != lastTilt:
            porte = "unlocked"
            
            play_tone(440, 500)  
            sleep_ms(100) 
        lastTilt = tiltValue
        sleep_ms(10)
        
    print("vous avez debare la porte!")

except KeyboardInterrupt:
    pass
finally:
    buzzer.duty(0) # Assure l'extinction complète du son en quittant
    show([0] * 8)
