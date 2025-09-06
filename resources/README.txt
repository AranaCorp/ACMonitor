Examples for Users
=======================

www.aranacorp.com

What Is This?
-------------

This software is meant to control Lowcomoco Modules


How To Use The Software
-----------------------
1. Install ESP32 board in Arduino IDE

2. Modify Wire.h and twi.h I2C buffer to 128
C:\Users\ADMIN\AppData\Local\Arduino15\packages\arduino\hardware\arduino\hardware\avr\1.8.2\libraries\Wire\src
C:\Users\ADMIN\AppData\Local\Arduino15\packages\arduino\hardware\arduino\hardware\avr\1.8.2\libraries\Wire\src\utility

3. load ino file 

1. Connect LC modules.

2. Setup I2C adresses.

3. Open LCUI

4. Select and connect to Serial Port

5. Scan for motors

6. Play with controller


How To Run The Modules
--------------------------

1. Download the script.
2. Copy it wherever you want and run the exe file.

To compile the exe file run install_app_v1.bat from the root folder


========================================================================

V 0.8.0 Modif
--------------------------
- créer/charger un fichier de sauvegarde de config
- bouton apply all


V 0.6.3 Modif
--------------------------
- modification arduino Wire.h BUFFER I2C TWI_BUFFER_LENGTH 128 et BUFFER_LENGTH 128
- rajout les paramètres des modes stealthchop et spreadcycle
- rajout les paramètres de courant IRUN, IHOLD, IHOLDDELAY, TPOWERDOWN
- rajout d'un texte affichant la description du paramètre
- fenetre de paramètre se met à jour lorsqu'on modifie le parametre sur la fenetre principale
- activer desactiver moteur avec enable (a coder et tester sur arduino)
- allumer eteindre led (a coder et tester sur arduino)
- modifier aspect des parametres (liste deroulante, checkbox pour chaque paramètres)
- Ajout bouton Go All/Home all
- Ping-Pong controller
- créer/charger une sauvegarde des paramètres



TODO
--------------------------
Nettoyer le code
(Retour de chaque nano finished pour synchronisation)
(Fonctionnalité pour contrôle d'un Nano seul)
cohérence couleur Neopix/interface


