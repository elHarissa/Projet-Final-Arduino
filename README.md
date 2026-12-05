Donc ton but est d'ouvrir le coffre fort, a l'aide de l'écran du coffre tu pourras déceler la clé qui protège le coffre. Utilise le joystick pour t'orienter sur l'écran afin de trouver toute les parties de la clé pour passer a la prochaine étape.

Une fois la clé trouvé, il est temp d'ouvrir le coffre, tourne la molette jusqu'a temp que tu entend un bruit et répète tant que le coffre n'est pas ouvert.

liste des composants:
-matrice i2c
-digital tilt sensor (composant digital)
-joystick (composant)
-passive buzzer
-arduino nano ESP-32
-bread board


répartition des tâches:
Laurent:

-création du README

-code les fonction basique

-création du coffre
Arris:

-conception du circuit

-code les fonction et finis le projet

diagram: 
![diagram](image.png)



Attribution des broches:
i2c = scl:A5 sda:a4

joystick = x:A6 y:A7 btn:D2

passive buzzer = Pin 8

tilt sensor = D6
