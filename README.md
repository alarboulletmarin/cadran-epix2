# Cadran

Cadran pour Garmin epix (Gen 2), 416 x 416 AMOLED. Analogique : aiguilles, date, météo, course du soleil (point rouge du lever au coucher, blanc la nuit), pas, distance du jour (marche et course), fréquence cardiaque, étages, batterie (rouge sous 20 %).

## Installer les outils (une fois)

Java est requis. Le gestionnaire vient de <https://github.com/lindell/connect-iq-sdk-manager-cli> ; la connexion demande un compte Garmin.

```bash
curl -s https://raw.githubusercontent.com/lindell/connect-iq-sdk-manager-cli/master/install.sh | sh
connect-iq-sdk-manager agreement view
connect-iq-sdk-manager agreement accept
connect-iq-sdk-manager login
connect-iq-sdk-manager sdk set ^8
connect-iq-sdk-manager device download --manifest=manifest.xml --include-fonts
```

## Compiler et installer

```bash
make build      # crée bin/cadran.prg (et une clé développeur si besoin)
make sim        # ouvre le simulateur
make run        # lance le cadran dedans
```

Brancher la montre en USB, copier `bin/cadran.prg` dans `GARMIN/Apps`, débrancher, puis choisir « Cadran » dans les cadrans. Sous WSL2, faire la copie depuis l'Explorateur Windows.

Pour l'epix Pro 47 mm : `make build DEVICE=epix2pro47mm`.

## Bon à savoir

- La météo vient du téléphone via Garmin Connect. Au-delà de 3 h sans mise à jour, le cadran affiche « -- » sans icône.
- L'autorisation de position ne sert qu'au calcul du lever et du coucher du soleil. Sans elle : 7 h 30 et 18 h 30.
- En veille : aiguilles en contour et douze repères, une ligne de pixels sur deux, alternée chaque minute pour protéger l'AMOLED.

## Modifier

- `source/CadranView.mc` : mise en page. `source/Sky.mc` : météo et soleil. `source/Stats.mc` : mesures.
- `tools/gen_assets.py` : cadran, icônes, polices. `tools/preview.py` : aperçu et contrôle de la veille (`make assets`).

Police : Jost, licence OFL (`fonts-src/OFL.txt`).
