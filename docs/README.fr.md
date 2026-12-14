<p align="center"><img src="../estante_x/web/icono.svg" width="110" alt="Logo d'Estante X"></p>

<h1 align="center">Estante X</h1>

<p align="center"><a href="../README.md">Español</a> · <a href="README.en.md">English</a> · <a href="README.zh.md">中文</a> · <a href="README.hi.md">हिन्दी</a> · <a href="README.ar.md">العربية</a> · <b>Français</b> · <a href="README.pt.md">Português (Brasil)</a> · <a href="README.ja.md">日本語</a> · <a href="README.ru.md">Русский</a></p>

> Cette traduction a été faite automatiquement à partir du manuel espagnol et peut contenir des erreurs. Si le français est votre langue maternelle, vos corrections sont les bienvenues : ouvrez une issue ou une pull request sur GitHub. Le code source et les noms de fichiers et de dossiers sont en espagnol.

Un lanceur de jeux pour Linux et Windows qui présente votre bibliothèque sur une étagère en 3D. Il réunit les jeux de Steam, Lutris, Heroic (Epic, GOG, Amazon), des émulateurs et vos propres exécutables ; il suit vos parties, vous récompense par des succès et des défis hebdomadaires, enregistre captures et clips à la manette, se pilote depuis le téléphone et vous permet de jouer depuis un autre ordinateur avec Moonlight. Chaque personne de la maison a son profil, avec sa progression, ses notes et sa langue : l'interface existe en espagnol, anglais, chinois mandarin, hindi, arabe, français, portugais du Brésil, japonais et russe.

Il est conçu pour Arch Linux avec KDE Plasma et fonctionne sur toute distribution disposant de Python 3.10 ou plus récent et de Qt 6 ; un paquet `.deb` existe pour Debian et Ubuntu. La version Windows est prête, mais n'a pas encore été testée sur un vrai ordinateur. La télécommande dispose d'une application pour Android, Linux et Windows.

> **Version 1.0 :** la télécommande, le streaming avec Sunshine et Moonlight et la synchronisation entre ordinateurs sont masqués dans cette version et reviendront dans une mise à jour future. En échange, tout se contrôle à la manette : les paramètres, l'éditeur de jeux et un pointeur pour le navigateur.

![Étagère](capturas/estanteria.jpg)

> Les captures utilisent des jeux fictifs avec des jaquettes générées pour la démonstration. La plupart montrent l'interface en espagnol.

## Sommaire

1. [Captures](#captures)
2. [Installation](#installation)
3. [Premiers pas](#premiers-pas)
4. [Manuel d'utilisation](#manuel-dutilisation)
5. [Commandes](#commandes)
6. [Où sont stockées vos données](#où-sont-stockées-vos-données)
7. [Modifier Estante X](#modifier-estante-x)
8. [Dépannage](#dépannage)
9. [Licence](#licence)

## Captures

| | |
|---|---|
| ![Interface en anglais](capturas/idioma-en.jpg) Interface en anglais | ![Interface en arabe](capturas/idioma-ar.jpg) Arabe, de droite à gauche |
| ![Interface en japonais](capturas/idioma-ja.jpg) Japonais | ![Clavier cyrillique](capturas/idioma-ru.jpg) Russe, avec le clavier à l'écran cyrillique |
| ![Thème néon](capturas/tema-neon.jpg) Thème néon | ![Thème minimaliste de jour](capturas/tema-minimalista.jpg) Thème minimaliste, ambiance de jour |
| ![Bois au coucher du soleil](capturas/tema-madera-atardecer.jpg) Bois au coucher du soleil | ![Menu du jeu](capturas/menu-juego.jpg) Menu du jeu, utilisable à la manette |
| ![Succès](capturas/logros.jpg) Succès et niveaux | ![Statistiques](capturas/estadisticas.jpg) Statistiques |
| ![Galerie](capturas/galeria.jpg) Galerie de captures encadrées | ![Capture encadrée](capturas/captura-enmarcada.jpg) Visionneuse de capture |
| ![Écran de chargement](capturas/pantalla-de-carga.jpg) Écran de chargement | ![Notification de succès](capturas/aviso-logro.jpg) Notification de succès débloqué |
| ![Clavier à l'écran](capturas/teclado.jpg) Clavier à l'écran | ![Menu rapide](capturas/menu-rapido.jpg) Menu rapide de la manette |
| ![Navigateur intégré](capturas/navegador.jpg) Navigateur intégré avec onglets | ![Paramètres](capturas/ajustes.png) Paramètres |
| ![Défis de la semaine](capturas/retos.jpg) Défis de la semaine | ![Roulette](capturas/ruleta.jpg) Roulette : à quoi jouer ? |
| ![Clips dans la galerie](capturas/galeria-clips.jpg) Clips et captures dans la galerie | ![QR code de la télécommande](capturas/codigo-qr.jpg) QR code de la télécommande |
| ![Choisir un profil](capturas/perfiles.jpg) Choix du profil au démarrage | ![PIN du profil](capturas/pin.jpg) PIN facultatif par profil |
| ![Vitrine](capturas/vitrina.jpg) Vue vitrine : le boîtier ouvert avec le disque | ![Note et durée](capturas/nota-y-duracion.jpg) Note du jeu et durée pour le terminer |
| ![Nouveaux jeux](capturas/nuevos.jpg) Nouveaux jeux trouvés, ajoutés à votre choix | ![Décorations de saison](capturas/temporada.jpg) Décorations de saison (Halloween) |
| ![Animation de démarrage](capturas/arranque.jpg) Animation de démarrage | <img src="capturas/remoto-escritorio.png" width="260" alt="Estante X Télécommande"> Estante X Télécommande : choisir le PC depuis un autre ordinateur |
| ![Bilan de l'année](capturas/resumen-del-anio.jpg) Bilan de l'année | ![Liste de souhaits](capturas/lista-de-deseos.jpg) Liste de souhaits avec les prix |
| ![Sauvegardes](capturas/partidas-guardadas.jpg) Copies des sauvegardes | ![Diagnostic de performances](capturas/diagnostico.jpg) Diagnostic de performances (F3) |
| ![Performances par jeu](capturas/rendimiento.png) Performances par jeu | <img src="capturas/control-remoto.png" width="260" alt="Télécommande depuis le téléphone"> Télécommande depuis le téléphone |

## Installation

### Prérequis

| Nécessaire | Pour quoi |
|---|---|
| Python 3.10 ou plus récent | Exécuter Estante X |
| PyQt6 et PyQt6-WebEngine | Fenêtre, étagère et navigateur |
| psutil et Pillow (Windows uniquement, inclus dans l'installateur) | Suivre les jeux ouverts et prendre des captures |

| Facultatif | Pour quoi |
|---|---|
| python-evdev | Utiliser la manette jeu ouvert (captures) et dans le navigateur |
| spectacle | Faire des captures sous KDE Plasma (grim, gnome-screenshot ou ImageMagick conviennent aussi) |
| gpu-screen-recorder et ffmpeg | Clips des dernières secondes et leurs miniatures ; ffmpeg enregistre aussi les bandes-annonces Steam |
| yt-dlp | Vidéos d'arrière-plan depuis YouTube et d'autres sites |
| python-yaml (PyYAML) | Copies des sauvegardes (lit la liste de jeux de Ludusavi) |
| noto-fonts et noto-fonts-cjk | Afficher l'interface en chinois, japonais, hindi et arabe |
| Sunshine | Jouer depuis un autre ordinateur avec Moonlight |
| gamemode, mangohud, gamescope | Options de performances par jeu |
| retroarch et ses cœurs | Jeux d'émulateurs |
| Steam, Lutris, Heroic | Importer leurs bibliothèques |

### Avec l'installateur (recommandé)

```bash
git clone https://github.com/ArukouFX/estante-x.git
cd estante-x
./instalar.sh                  # démarre automatiquement à l'ouverture de session
./instalar.sh --sin-autoinicio # sans démarrage automatique
```

L'installateur détecte votre système :

- **Arch et dérivées** (pacman) : installe `python-pyqt6` et `python-pyqt6-webengine`, et propose les paquets facultatifs.
- **Debian, Ubuntu et dérivées** (apt) : installe `python3-pyqt6` et `python3-pyqt6.qtwebengine`, et propose `python3-evdev`, `gamemode` et `mangohud`.
- **Autres distributions** : crée un environnement virtuel `.venv` dans le dépôt et installe les dépendances avec pip.

Il crée ensuite la commande `estante-x` dans `~/.local/bin`, l'entrée du menu des applications et, sauf si vous utilisez `--sin-autoinicio`, le démarrage automatique.

Estante X s'exécute depuis le dossier du dépôt : ne déplacez ni ne supprimez ce dossier après l'installation. Pour mettre à jour, il suffit de `git pull`, ou du bouton **+ > Rechercher des mises à jour**.

### En paquet Arch

Le dépôt inclut un `PKGBUILD` (`estante-x-git`) qui installe Estante X dans `/usr/share/estante-x` :

```bash
git clone https://github.com/ArukouFX/estante-x.git
cd estante-x
makepkg -si
```

Dans ce cas, la mise à jour se fait en relançant `makepkg -si` ou avec votre assistant AUR.

### Paquet .deb (Debian, Ubuntu, KDE neon)

Téléchargez `estante-x_<version>_all.deb` depuis la [page des versions](https://github.com/ArukouFX/estante-x/releases) et installez-le :

```bash
sudo apt install ./estante-x_0.8.0_all.deb
```

Il installe les dépendances Qt du système et ajoute **Estante X** et **Estante X Télécommande** au menu. Pour mettre à jour, installez le `.deb` de la nouvelle version. Pour le construire vous-même : `./herramientas/construir-deb.sh` (le résultat va dans `dist/`).

### Flatpak

```bash
flatpak install flathub org.kde.Sdk//6.9 com.riverbankcomputing.PyQt.BaseApp//6.9
flatpak-builder --user --install --force-clean compilado flatpak/io.github.ArukouFX.EstanteX.yml
flatpak run io.github.ArukouFX.EstanteX
```

Chaque version publiée sur GitHub inclut aussi le fichier `EstanteX-<version>.flatpak`, qui s'installe avec `flatpak install --user EstanteX-<version>.flatpak`. Dans Flatpak, les jeux, Steam, Lutris, Heroic, ffmpeg et les outils de capture s'exécutent sur le système via `flatpak-spawn --host` : ils doivent donc être installés sur l'ordinateur. Le temps de jeu des titres qui se détachent de leur lanceur (certains jeux Wine) peut être moins précis qu'avec le paquet habituel.

### Windows (non testé)

> La version Windows est prête, mais n'a pas encore été testée sur un vrai ordinateur. Si vous l'essayez, indiquez dans une issue ce qui fonctionne et ce qui ne fonctionne pas.

Téléchargez `EstanteX-<version>-Windows.exe` depuis la [page des versions](https://github.com/ArukouFX/estante-x/releases) et exécutez-le. L'installateur ajoute **Estante X** et **Estante X Télécommande** au menu Démarrer et, si vous cochez l'option, ouvre Estante X à l'ouverture de session.

Différences avec Linux :

- La manette est lue via XInput (manettes Xbox et compatibles) ; les combinaisons avec le bouton central fonctionnent de la même manière.
- Estante X prend lui-même les captures. Les clips nécessitent ffmpeg (`winget install ffmpeg`), qui enregistre l'écran par segments de 5 secondes.
- Steam, Heroic et RetroArch sont recherchés dans leurs dossiers Windows. Lutris, GameMode, MangoHud et gamescope n'existent pas sous Windows.
- Depuis le code : installez Python 3.12, exécutez `pip install PyQt6 PyQt6-WebEngine psutil Pillow`, puis `python -m estante_x --ventana`. L'installateur se construit avec `pyinstaller herramientas/windows/estante-x.spec`, puis Inno Setup avec `herramientas/windows/estante-x.iss`.

### Sans installer

```bash
git clone https://github.com/ArukouFX/estante-x.git
cd estante-x
./estante-x --ventana
```

### Désinstaller

```bash
rm -f ~/.local/bin/estante-x ~/.local/share/applications/estante-x.desktop ~/.local/share/applications/estante-x-remoto.desktop ~/.config/autostart/estante-x.desktop
rm -rf ~/.config/estante-x ~/.local/share/estante-x   # cela supprime aussi votre catalogue, votre progression et vos captures
```

Avec le paquet `.deb` : `sudo apt remove estante-x`. Sous Windows : **Paramètres > Applications > Estante X > Désinstaller**.

## Premiers pas

La première fois, l'**assistant de bienvenue** s'ouvre : langue, thème, taille du texte, utilisation de la manette et import des jeux. Il peut être relancé depuis **Paramètres > Système**.

1. Ouvrez Estante X. La première fois apparaît **Qui joue ?** : choisissez le profil créé avec votre nom d'utilisateur ou créez-en d'autres. Ensuite, il démarre avec le dernier profil utilisé.
2. Si l'étagère est vide, appuyez sur **+** dans la barre du haut.
3. Choisissez **Importer > Depuis Steam**, **Depuis Lutris** ou **Depuis Heroic**. Les jaquettes, descriptions et genres se téléchargent en arrière-plan.
4. Pour un jeu absent de toute boutique, utilisez **Ajouter un jeu…** : choisissez l'exécutable (s'il s'agit d'un `.exe`, la commande est complétée avec `wine`), une jaquette verticale et, si vous le souhaitez, un arrière-plan horizontal.
5. Pour les émulateurs, utilisez **Importer > Dossier de ROM…**, puis choisissez le système et le dossier. Chaque système a sa propre étagère.
6. Choisissez un jeu avec les flèches ou la manette et appuyez sur **Entrée** ou **A** pour jouer.

## Manuel d'utilisation

### L'étagère

Les jeux sont rangés sur la tranche, comme des livres. Le jeu choisi sort de l'étagère, pivote pour montrer sa jaquette et l'arrière-plan de l'écran prend son illustration. Les étagères apparaissent dans cet ordre, et un jeu peut figurer sur plusieurs :

1. **Favoris**
2. **Joués récemment**
3. **En cours**
4. **En attente**
5. Vos **catégories** (dont une étagère par système d'émulateur)
6. **Tous**

En dessous s'affiche la fiche du jeu : statut, origine, genres, succès obtenus, description, votre note, temps de jeu, dernière ouverture et, si vous l'avez indiquée, la durée pour le terminer et le pourcentage accompli.

### Vues : étagère, grille et liste

La bibliothèque s'affiche de trois façons, depuis **Paramètres > Apparence > Vue de la bibliothèque** ou **Menu rapide > Vue** :

- **Étagère 3D** : la vue habituelle, avec les jeux posés sur la tranche.
- **Grille** : une rangée de jaquettes par étagère, comme sur les consoles. Haut et bas changent d'étagère.
- **Liste** : les étagères en onglets et chaque jeu sur une ligne avec son origine, son temps de jeu, sa dernière partie et son état. Haut et bas parcourent les jeux ; gauche et droite changent d'étagère.

La vue est propre à chaque profil.

### Fiche du jeu

Appuyez sur **Y** sur un jeu (ou **Options > Fiche du jeu**) pour tout voir ensemble : jaquette, état, genres et catégories, description, votre note, temps total et des 30 derniers jours, nombre de sessions, session la plus longue, première et dernière partie, succès du jeu, captures et sauvegardes de parties. Depuis la fiche, on joue (**A**), on marque en favori (**X**), on ouvre les options (**Y**), l'éditeur, les captures et les succès.

### Recherche et filtres

La recherche ignore les majuscules et les accents, accepte les mots dans n'importe quel ordre et reconnaît les initiales : `gtav` trouve *Grand Theft Auto V*. Le bouton de filtres de la barre (ou **Menu rapide > Filtres**) limite la bibliothèque par plateforme, état, catégorie, favoris ou jeux qui fonctionnent bien sous Linux. Les filtres actifs s'affichent en haut à gauche, avec un bouton pour les retirer.

### Paramètres et éditeur de jeux

**Paramètres** s'ouvre dans Estante X et se contrôle à la manette : haut et bas parcourent les options, gauche et droite changent la valeur, **A** active ou ouvre le clavier à l'écran, **X** choisit un fichier ou un dossier, **LB/RB** changent de section et **B** revient. Les changements s'appliquent aussitôt. Les sections sont Apparence, Accessibilité, Son, Manette, Clips, Sauvegardes, Comptes et Système.

**Ajouter un jeu…** et **Modifier…** utilisent le même écran, avec les sections Général, Images et vidéo, Performances, Sauvegardes et Retirer.

### Thèmes

Six thèmes sont inclus : **Bibliothèque en bois**, **Néon**, **Minimaliste**, **Console moderne**, **Arcade rétro** (avec lignes de téléviseur et sons 8 bits) et **Clair**. Dans **Paramètres > Apparence > Créer ou modifier des thèmes…**, on crée un thème à partir de celui qui est utilisé : étagère, couleur d'accent, deuxième couleur, couleur de fond et police. L'éditeur s'ouvre sur le côté pour voir les changements sur l'étagère aussitôt. Vos thèmes sont enregistrés en fichiers `.json` dans `~/.config/estante-x/temas/` et peuvent être copiés sur un autre ordinateur.

Avec **Couleur d'accent tirée de la jaquette du jeu choisi**, l'accent suit la jaquette de chaque jeu.

### Accessibilité

Dans **Paramètres > Accessibilité** : taille du texte (petit, normal, grand ou très grand), contraste élevé et réduction des animations (sans rotation des boîtiers, poussière ni longues transitions).

### Pointeur de la manette

Dans le navigateur et les fenêtres d'Estante X, la manette dirige un pointeur :

| Manette | Action |
|---|---|
| Stick gauche | Déplacer le pointeur |
| A | Clic (maintenu, fait glisser) |
| Stick droit | Faire défiler la page |
| LT maintenu | Pointeur lent, pour viser avec précision |
| B | Retour ou fermer la fenêtre |

Le pointeur se rapproche seul des liens et boutons proches. La vitesse, la zone morte des sticks, le sens du défilement, l'attraction et la vibration se règlent dans **Paramètres > Manette**. La croix directionnelle parcourt toujours les liens comme avant.

### Notifications

Les avis et les succès restent dans **Menu rapide > Notifications**, au cas où vous les auriez manqués.

### Profils

Chaque profil a ses favoris, statuts, temps de jeu, succès, niveaux, défis, notes, apparence (thème, ambiance, son, échelle) et langue. Le catalogue de jeux et les captures sont partagés.

- **La première fois** que vous ouvrez cette version, **Qui joue ?** apparaît avec de grands avatars. Vos données précédentes passent au premier profil, à votre nom d'utilisateur.
- **Ensuite**, il démarre directement avec le dernier profil utilisé. Si ce profil a un PIN, il est demandé au démarrage.
- **Changer de profil** : l'avatar de la barre du haut ou **Menu rapide > Changer de profil**.
- **Créer, modifier ou supprimer** : dans **Qui joue ?**, la carte **Nouveau profil** ; avec **Y** (ou clic droit) sur un profil, on modifie son nom, sa couleur et son PIN, ou on le supprime.
- **PIN** : facultatif, de 4 à 6 chiffres, saisi à la manette sur le pavé numérique ou au clavier physique. Il est stocké haché (PBKDF2), jamais en clair.

### Vitrine

Appuyez sur **V**, **R3** ou **Options > Voir en vitrine**. Le jeu sort de l'étagère en grand, le boîtier s'ouvre et le disque, avec la jaquette imprimée, tourne à côté du livret qui affiche votre temps, vos succès, la durée estimée et votre note. **←/→** change de jeu sans sortir, **X** ouvre ou ferme le boîtier, **A** lance le jeu et **B** revient.

### Notes, durée et vidéos d'arrière-plan

Dans les **Options** du jeu :

- **Ajouter une note** : un court rappel, par exemple l'endroit où vous vous êtes arrêté. Elle se saisit au clavier à l'écran ou physique. Elle est propre à chaque profil.
- **Durée pour le terminer** : saisissez les heures (par exemple `25` ou `25-60`), consultez-les sur **IGDB** si vous avez renseigné des identifiants dans Paramètres > Comptes, ou ouvrez la recherche **HowLongToBeat** dans le navigateur intégré.
- **Vidéo d'arrière-plan** : après quelques secondes sur un jeu, sa vidéo se lit sans son derrière l'étagère. Ce peut être la **bande-annonce Steam** (une copie locale de 90 secondes est enregistrée avec ffmpeg), un **lien** (fichier direct, ou YouTube et d'autres sites avec yt-dlp) ou un **fichier** de votre ordinateur. Elle se désactive dans Paramètres > Apparence. Les vidéos téléchargées vont dans `~/.local/share/estante-x/videos/`.

### Nouveaux jeux

Au démarrage et toutes les demi-heures, Estante X vérifie Steam, Lutris, Heroic et les dossiers de ROM importés auparavant. S'il trouve des jeux installés absents de l'étagère, le bouton **+** en indique le nombre et **Nouveaux jeux trouvés** apparaît : chacun peut être **ajouté** ou **ignoré** (il ne réapparaîtra pas), ou vous pouvez tous les ajouter. Rien n'est ajouté sans votre confirmation. La fonction se désactive dans Paramètres > Système.

### La barre du haut

Elle flotte au-dessus de l'étagère et se masque seule après quelques secondes. Elle réapparaît quand on approche la souris du bord supérieur ou qu'on utilise la manette. De gauche à droite :

- **Bibliothèque / Navigateur** : bascule entre l'étagère et le navigateur intégré.
- **Rechercher un jeu** : filtre l'étagère pendant la saisie.
- **+** : ajouter un jeu, importer, sauvegarde et recherche de mises à jour.
- **Niveau** : votre niveau et l'expérience vers le suivant. Ouvre les succès.
- **Statistiques**, **clavier à l'écran**, état de la **manette**, **télécommande** (si active) et **réseau**.
- **Horloge**, **profil**, **Paramètres** et **Alimentation** (veille, redémarrer, éteindre, quitter vers le bureau). Redémarrer et éteindre demandent un second appui pour confirmer.

En mode navigateur, la même barre affiche précédent, suivant, actualiser, l'adresse et les onglets.

### Pendant le jeu

1. Le boîtier s'envole vers l'écran et un écran de chargement avec l'illustration du jeu apparaît.
2. Estante X suit le processus du jeu :
   - Steam : par son numéro de jeu.
   - Lutris : par `lutris-wrapper`.
   - Heroic : par le dossier d'installation.
   - Les autres : par le groupe de processus qu'ils créent, Wine compris.
3. Quand la fenêtre du jeu prend le focus, Estante X se masque. Si rien ne prend le focus, il se masque quand même au bout de 45 secondes.
4. À la fermeture du jeu, Estante X revient tout seul, enregistre la session, ajoute le temps et vérifie les succès.

Si le jeu n'apparaît pas en 3 minutes, le chargement est annulé et Estante X reste visible. Vous pouvez annuler l'attente avec **Échap** ou **B**. Pendant qu'il est masqué, l'icône de la zone de notification permet de le réafficher.

### Statuts, succès et niveaux

Chaque jeu peut être **en attente**, **en cours**, **terminé** ou **abandonné** (menu du jeu > Statut). Un jeu sans statut ou en attente passe tout seul « en cours » la première fois que vous y jouez.

**Succès par jeu (9 chacun)**

| Succès | Comment l'obtenir | XP |
|---|---|---|
| Premier pas | Y jouer pour la première fois depuis Estante X | 10 |
| Échauffement | 1 heure de jeu | 15 |
| Dévouement | 10 heures | 40 |
| Vétéran | 50 heures | 100 |
| Le retour | Y revenir après 14 jours ou plus sans y jouer | 25 |
| Régularité | Y jouer 3 jours de suite | 30 |
| Mission accomplie | Le marquer comme terminé | 100 |
| Sauvé de l'oubli | Terminer un jeu en attente ou abandonné | 50 |
| Photographe | 5 captures du jeu | 15 |

**Succès généraux (14)**

| Succès | Comment l'obtenir | XP |
|---|---|---|
| Collectionneur, Belle collection, Bibliothèque vivante | 10, 25 et 50 jeux sur l'étagère | 20, 40, 80 |
| Explorateur, Globe-trotteur | Jouer à 5 et 15 jeux différents | 30, 80 |
| Semaine parfaite, Inarrêtable | Jouer 7 et 30 jours de suite | 70, 250 |
| Chasseur de fins, Complétionniste | Terminer 3 et 10 jeux | 80, 200 |
| Marathon | Une session de 3 heures d'affilée | 40 |
| Oiseau de nuit | Terminer une session entre 2 h et 5 h | 15 |
| Lève-tôt | Commencer à jouer entre 6 h et 8 h | 15 |
| Musée personnel | 25 captures au total | 40 |
| Cent heures | 100 heures sur tous les jeux | 120 |

L'expérience fait monter votre niveau : le niveau 2 demande 100 XP, le 3 en demande 250 et chaque niveau suivant un peu plus.

### Succès Steam et RetroAchievements

Dans **Paramètres > Comptes** :

- **Steam** : votre clé de l'API Web (créée sur steamcommunity.com/dev/apikey) et votre SteamID ; si vous le laissez vide, il est pris du dernier utilisateur connecté à Steam sur le PC. Votre profil Steam doit afficher les détails de jeu en public.
- **RetroAchievements** : votre nom d'utilisateur et votre clé de l'API Web (sur retroachievements.org, dans les paramètres de votre compte). Les jeux sont retrouvés d'après le nom des ROM importées.

Ainsi, **Succès du jeu** affiche aussi les vrais succès de la boutique, avec icône et date. Les réponses sont gardées six heures pour ne pas interroger les API à chaque visite.

### Défis de la semaine

Chaque lundi apparaissent trois nouveaux défis avec de l'expérience en plus, choisis selon votre bibliothèque : jouer à vos jeux en attente, revenir à un jeu oublié, une longue session dans un jeu en cours, terminer un jeu, jouer à plusieurs jeux ou plusieurs jours, ou enregistrer captures et clips. Le bouton au drapeau de la barre indique combien vous en avez réussi.

### Roulette

Vous ne savez pas à quoi jouer ? Le bouton du dé (ou la touche **R**) fait tourner l'étagère des jeux en attente, ou celle de tous les jeux si vous n'en avez pas, et s'arrête sur un jeu au hasard. Vous pouvez y jouer ou relancer.

### Statistiques

Temps total, 7 derniers jours, série actuelle et record, jeux terminés, graphique des 14 derniers jours, les cinq jeux les plus joués et la répartition par statut. Seules les sessions lancées depuis Estante X comptent.

### Captures

Avec `python-evdev` installé, Estante X lit la manette même jeu ouvert. Choisissez la combinaison dans **Paramètres > Manette** :

- Bouton Partager (manettes Xbox Series)
- Affichage + RB
- Affichage + LB
- Guide + A

La capture est prise avec Spectacle (ou l'outil disponible), un bruit d'obturateur retentit et elle est enregistrée dans la galerie du jeu ouvert. La galerie (bouton **Captures** de la fiche ou touche **C**) montre vos captures et celles de Steam, encadrées selon le thème. Depuis la visionneuse, vous pouvez :

- **Utiliser comme arrière-plan** (X) : cette capture devient l'arrière-plan du jeu.
- **Ouvrir le dossier** : ouvre le dossier des captures.
- **Supprimer** (Y) : demande un second appui pour confirmer.

### Clips

Avec `gpu-screen-recorder` installé, les 30 dernières secondes sont gardées en mémoire pendant le jeu (la durée se change dans Paramètres > Clips). En appuyant sur la combinaison de clip (Affichage + LB par défaut), ce passage est enregistré en vidéo dans la galerie du jeu. L'enregistrement utilise la carte graphique et n'affecte presque pas les performances.

Pour ne pas remplir le disque :

- Les clips sont supprimés automatiquement au bout de 30 jours.
- Si les clips dépassent 10 Go au total, les plus anciens sont supprimés d'abord.
- Les deux valeurs se changent dans Paramètres > Clips. Les clips marqués **Toujours conserver** ne sont jamais supprimés.
- **Envoyer sur YouTube** ouvre la page d'envoi de YouTube dans le navigateur intégré avec votre compte ; en appuyant sur « Sélectionner des fichiers », le clip est joint automatiquement. Ensuite, **Déjà envoyé : supprimer la copie** libère l'espace.

L'envoi passe par le navigateur et non par l'API YouTube, car Google verrouille en privé, sans possibilité d'appel, les vidéos envoyées avec des projets d'API non audités.

### Jouer depuis un autre ordinateur (streaming)

> Non disponible dans la version 1.0 : revient dans une mise à jour future.

Estante X s'intègre à **Sunshine**, qui diffuse le PC, et à **Moonlight**, qui le reçoit sur un portable, un téléphone ou une télévision :

1. Sur le PC : `./herramientas/instalar-streaming.sh`. Il installe Sunshine depuis l'AUR, lui accorde l'autorisation de capture, en fait un service, active la découverte sur le réseau et l'allumage à distance (Wake-on-LAN), et propose gpu-screen-recorder pour les clips.
2. Ouvrez `https://localhost:47990` et créez l'utilisateur Sunshine. Le script ouvre aussi les ports du pare-feu (ufw ou firewalld) et affiche l'adresse IP du PC.
3. Dans Estante X : Paramètres > Streaming > **Envoyer la bibliothèque à Sunshine maintenant**. Si vous laissez l'option automatique activée, la liste se met à jour toute seule quand votre catalogue change.
4. Sur le portable sous Debian, Ubuntu ou KDE neon : `./herramientas/instalar-moonlight-debian.sh AA:BB:CC:DD:EE:FF`, avec l'adresse MAC affichée dans Paramètres > Streaming. Il installe Moonlight et un raccourci pour allumer le PC.
5. Ouvrez Moonlight, choisissez le PC et saisissez dans Sunshine le PIN qu'il affiche.

Moonlight affiche **Estante X** et chaque jeu avec sa jaquette. Quand vous choisissez un jeu, Estante X l'ouvre sur le PC (avec suivi du temps, succès et clips) et Sunshine le diffuse. Sans écran branché, la capture a besoin d'une sortie vidéo active : utilisez un adaptateur HDMI « dummy » ou un écran virtuel.

### Performances par jeu

Menu du jeu > **Performances…** :

- GameMode
- MangoHud
- Gamescope, avec ses options (par exemple `-W 2560 -H 1440 -r 144`)
- Variables d'environnement, une par ligne
- Arguments supplémentaires

Leur application dépend de l'origine du jeu :

- **Vos propres jeux et émulateurs** : appliqués au lancement.
- **Steam** : les arguments sont envoyés depuis Estante X, mais le reste est appliqué par Steam. La boîte de dialogue génère la ligne à coller dans Propriétés > Options de lancement.
- **Lutris et Heroic** : ils ont leurs propres réglages ; activez-les là-bas.

### Navigateur intégré

Onglets, historique et sessions enregistrées (vous restez connecté à vos sites). Les téléchargements vont dans `~/Téléchargements`. À la manette :

- Haut et bas font défiler la page.
- Gauche et droite parcourent les liens.
- A ouvre le lien choisi et B revient en arrière.
- LB et RB changent d'onglet.
- Y ouvre le clavier à l'écran.

### Clavier à l'écran

Il sert à rechercher des jeux, saisir des adresses et remplir les champs des pages web. Il s'ouvre :

- Avec le bouton clavier de la barre ou avec **L3**.
- Tout seul, quand vous entrez à la manette dans un champ de texte d'une page.

Commandes :

- A écrit la touche choisie, B efface, X ajoute une espace et Y active les majuscules.
- La touche ´ accentue la voyelle suivante.
- Menu valide et Affichage ferme.
- En russe et en arabe, une touche bascule entre cet alphabet et l'alphabet latin.

Vous pouvez aussi écrire au clavier physique.

### Télécommande

> Non disponible dans la version 1.0 : revient dans une mise à jour future.

1. Activez-la dans **Paramètres > Télécommande**. Un PIN à 6 chiffres est généré.
2. Sur le téléphone ou le portable, connecté au même réseau, ouvrez l'adresse affichée (par exemple `http://<IP de votre PC>:8765`).
3. Saisissez le PIN.

Vous pouvez aussi scanner le **QR code** affiché dans Menu rapide > Télécommande.

De là, vous pouvez :

- Rechercher et filtrer votre bibliothèque et lancer des jeux.
- Prendre captures et clips du jeu en cours, ou le fermer.
- Afficher Estante X, et mettre le PC en veille ou l'éteindre.

Les actions sensibles demandent un second appui. Avec « Ajouter à l'écran d'accueil » dans le navigateur du téléphone, elle s'installe comme une application. Après 5 tentatives échouées, le PIN est bloqué une minute. **Changer le PIN** déconnecte les appareils déjà connectés. Prévu uniquement pour le réseau domestique : ne l'exposez pas à internet.

#### Applications de télécommande

En plus du navigateur, des applications trouvent seules les PC de la maison dont la télécommande est activée :

- **Android** : installez `EstanteX-Remoto.apk` depuis la [page des versions](https://github.com/ArukouFX/estante-x/releases) (Android 7 ou plus récent ; il faut autoriser l'installation d'applications de sources inconnues).
- **Linux et Windows** : **Estante X Télécommande** est fournie avec Estante X, dans le menu des applications ou avec `estante-x --remoto`. Elle sert par exemple à piloter le PC du salon depuis l'ordinateur portable.

Si elle trouve un seul PC, elle s'y connecte directement ; s'il y en a plusieurs, choisissez dans la liste ou saisissez l'adresse. La fois suivante, elle revient au dernier utilisé. Le PIN n'est demandé qu'une fois par appareil. **Échap** (ou Retour sous Android) revient à la liste. La recherche utilise le port **8764/UDP** : si le PC n'apparaît pas, autorisez-le dans son pare-feu.

#### Galerie et notifications sur le téléphone

La page de la télécommande et ses applications ont un onglet **Galerie** avec les dernières captures et les derniers clips de tous les jeux : on peut les voir sur le téléphone et les télécharger. Le téléphone reçoit aussi les notifications du PC (succès, baisses de prix, temps de jeu, téléchargements terminés). Les applications Android et de bureau les affichent comme notifications du système tant qu'elles sont ouvertes.

### Étagères automatiques

En plus des Favoris, En cours, En attente et de vos catégories, Estante X crée des étagères qui se remplissent seules :

- **Presque terminés** : vous avez joué au moins 70 % du temps estimé pour les terminer.
- **Pour un après-midi** : ils se terminent en moins de 5 heures.
- **Jamais lancés** : vous ne les avez jamais ouverts depuis Estante X.
- **Pas joués depuis longtemps** : en cours, mais sans partie depuis plus de 60 jours.
- **Fonctionnent bien sous Linux** : natifs ou notés Or ou Platine sur ProtonDB.

Une étagère apparaît dès qu'elle contient au moins deux jeux. Choisissez-les dans **Paramètres > Apparence > Étagères automatiques**.

### Compatibilité Linux (ProtonDB)

Sous Linux, la fiche de chaque jeu Steam indique s'il existe une version native ou sa note ProtonDB (Platine, Or, Argent, Bronze ou Ne fonctionne pas), d'après les rapports de la communauté. La vérification a lieu une fois par jour et vous êtes prévenu si la note change. Se désactive dans **Paramètres > Système**.

### Bilan de l'année

**Menu rapide > Bilan de l'année** affiche vos heures, jours joués, jeux différents et nouveaux, les plus joués, le temps par mois et par jour de la semaine, votre créneau préféré, la plus longue session, la meilleure série, les succès, les jeux terminés et les captures, avec la comparaison par rapport à l'année précédente. Les flèches ou les boutons du haut changent d'année. À partir de la mi-décembre, une notification indique que le bilan est prêt.

### Sauvegardes

Avant et après chaque partie, Estante X copie les sauvegardes du jeu dans un fichier `.zip`, seulement si quelque chose a changé, et garde les 10 dernières copies (modifiable dans **Paramètres > Sauvegardes**). Dans le menu du jeu, **Sauvegardes** affiche les copies, permet d'en faire une tout de suite et d'en restaurer n'importe laquelle ; avant de restaurer, l'état actuel est copié.

L'emplacement des sauvegardes de chaque jeu provient de la liste publique de [Ludusavi](https://github.com/mtkennerly/ludusavi-manifest), téléchargée une fois par semaine ; PyYAML (`python-yaml`) est nécessaire. Cela fonctionne avec les jeux natifs et avec les jeux Windows sous Proton, Wine ou Heroic. Si un jeu n'y figure pas, indiquez son dossier dans **Modifier > Sauvegardes**.

### Limites de temps

Chaque profil peut avoir une limite quotidienne en minutes (différente en semaine et le week-end) et une plage horaire autorisée. Cela se règle en modifiant le profil, dans **Limites de temps…**, et demande un **PIN de contrôle**, créé la première fois et distinct des PIN des profils.

Estante X prévient 10 minutes et 1 minute avant. À la fin du temps, selon le choix, il se contente de prévenir ou ferme le jeu une minute plus tard. Une fois le temps écoulé, les jeux ne s'ouvrent plus depuis Estante X, sauf si quelqu'un saisit le PIN de contrôle pour accorder 30 minutes de plus. C'est une limite pour la maison, pas un verrou de sécurité : elle compte les jeux ouverts depuis Estante X (et depuis les ordinateurs synchronisés).

### Liste de souhaits

**Menu rapide > Liste de souhaits** garde les jeux que vous voulez acheter. **Ajouter un jeu…** cherche par nom sur Steam (et sur CheapShark si le jeu n'est pas sur Steam). Estante X vérifie les prix toutes les 6 heures et prévient quand l'un d'eux baisse, aussi sur le téléphone. Les prix Steam sont dans la monnaie de votre région ; ceux de CheapShark, en dollars. **Voir dans la boutique** ouvre la page dans le navigateur intégré.

### Statut Discord

Avec Discord ouvert sur le PC, votre statut peut afficher le jeu ouvert depuis Estante X et depuis combien de temps vous jouez. Créez une fois une application sur [discord.com/developers/applications](https://discord.com/developers/applications) (son nom est celui qui apparaît dans « Joue à… », par exemple Estante X) et collez son « Application ID » dans **Paramètres > Comptes**.

### Synchronisation entre ordinateurs

> Non disponible dans la version 1.0 : revient dans une mise à jour future.

Par exemple avec le PC et l'ordinateur portable : activez-la dans **Paramètres > Synchronisation** sur chaque ordinateur avec le même code (le bouton **Générer** en crée un). Sont partagés les profils (avec leur PIN), leurs réglages d'apparence, favoris, statuts, notes, temps de jeu, succès et niveau ; chaque ordinateur garde son propre catalogue et les jeux sont reconnus par leur ID Steam ou leur nom. La synchronisation a lieu au démarrage, à la fermeture d'un jeu et toutes les 5 minutes, ou avec **+ > Synchroniser maintenant**.

Si les deux ordinateurs ont un profil du même nom, ils sont fusionnés. Pour les favoris, statuts, notes et réglages, la modification la plus récente l'emporte ; les sessions et les succès s'additionnent sans doublons. Elle utilise le port de la télécommande (8765/TCP par défaut) et 8764/UDP ; chaque échange est signé avec le code.

### Mode console

Pour démarrer l'ordinateur directement dans Estante X, sans bureau :

```bash
./herramientas/sesion-consola.sh            # ajoute la session « Estante X (modo consola) »
./herramientas/sesion-consola.sh --quitar   # la retire
```

Sur l'écran de connexion, choisissez **Estante X (modo consola)**. Gamescope est utilisé s'il est installé, sinon KWin. Estante X occupe tout l'écran, et Steam et les jeux s'ouvrent dans la même session. **Énergie > Se déconnecter** ramène à l'écran de connexion. Pour un démarrage automatique, activez la connexion automatique avec cette session dans les réglages de l'écran de connexion (SDDM sous KDE).

### Performances et mode léger

Si l'étagère ne défile pas de façon fluide :

1. Appuyez sur **F3** (ou **+ > Mesurer les performances**) : s'affichent les images par seconde, la pire image, le nombre de boîtes dessinées et si Chromium utilise la carte graphique. Déplacez-vous un moment dans l'étagère puis appuyez de nouveau sur F3 : un rapport est enregistré dans `~/.local/share/estante-x/diagnostico.txt`.
2. Si la ligne indique « Carte graphique : non », Chromium dessine avec le processeur. Estante X active alors le **mode léger** (sans flous, lueurs, ombres ni vidéos d'arrière-plan). Vérifiez aussi que **Paramètres > Système > Utiliser la carte graphique même si Chromium la bloque** est cochée.
3. Le mode léger peut aussi être forcé dans **Paramètres > Système > Mode léger > Toujours**.

Estante X ne dessine que les boîtes proches de la caméra : la taille de la bibliothèque n'a presque pas d'effet.

### Langues

Estante X utilise la langue du système si elle fait partie des langues disponibles : Español, English, 中文（普通话）, हिन्दी, العربية, Français, Português (Brasil), 日本語 et Русский. Elle se change dans **Paramètres > Apparence > Langue** et appartient à chaque profil, de sorte que chacun à la maison peut avoir la sienne. Au changement, l'interface se recharge instantanément.

- En arabe, l'interface se lit de droite à gauche.
- Le clavier à l'écran propose l'alphabet cyrillique en russe et l'alphabet arabe en arabe, en plus du latin. Pour le chinois, le japonais et le hindi, utilisez le clavier physique avec votre méthode de saisie.
- Les dates, heures et nombres suivent les conventions de chaque langue, et les descriptions Steam se téléchargent dans cette langue quand Steam la propose.
- La télécommande du téléphone utilise la langue du profil actif.
- Le chinois, le japonais, le hindi et l'arabe ont besoin de leurs polices pour bien s'afficher ; l'installateur propose `noto-fonts` et `noto-fonts-cjk`.

> Les traductions sont automatiques et peuvent contenir des erreurs. Si vous parlez l'une de ces langues, vos corrections sont bienvenues : [comment traduire](#comment-traduire).

### Apparence et son

- **Thèmes** : bibliothèque en bois, néon et minimaliste.
- **Ambiance** : selon l'heure (jour de 7 h à 17 h, coucher de soleil de 17 h à 20 h et nuit le reste du temps) ou fixe.
- **Échelle de l'interface** : de 70 % à 160 %, utile sur une télévision.
- **Animation de démarrage** : le logo apparaît entre deux faisceaux de lumière aux couleurs du thème ; n'importe quel bouton la passe.
- **Décorations de saison** : Noël (guirlandes sur les étagères et neige), Nouvel An (feux d'artifice), Carnaval (confettis et fanions), Halloween (feuilles mortes et toiles d'araignée) et printemps de l'hémisphère sud (pétales). Elles s'activent seules selon la date.
- **Son** : effets lors des déplacements et du lancement. La musique d'ambiance est générée automatiquement ou lit un dossier à vous (mp3, ogg, opus, flac, wav, m4a) ; la touche **M** l'active ou la coupe.

### Sauvegardes

**+ > Sauvegarde > Créer une sauvegarde** enregistre un `.zip` dans votre dossier personnel avec le catalogue, les profils, les paramètres, la progression et les captures. Les sauvegardes antérieures aux profils sont converties à la restauration. **Restaurer une sauvegarde…** la récupère ; elle enregistre d'abord l'état actuel dans `~/.config/estante-x/antes-de-restaurar`.

### Si vous veniez de mi-launcher

Le premier démarrage copie le catalogue, les paramètres, les illustrations téléchargées et la session du navigateur depuis `~/.config/mi-launcher` et `~/.local/share/mi-launcher`. Les anciens dossiers restent intacts ; supprimez-les une fois que vous avez vérifié que tout va bien.

## Commandes

| Clavier | Manette (Xbox) | Action |
|---|---|---|
| ← → | Croix directionnelle ou stick | Parcourir l'étagère |
| ↑ ↓, Page préc. / Page suiv. | LB / RB | Changer d'étagère |
| Entrée | A | Jouer |
| Échap | B | Retour, annuler le chargement |
| F | X | Favori |
| Menu, O, clic droit | | Options du jeu |
| | Y | Fiche du jeu |
| C | | Captures et clips du jeu |
| V | R3 | Vitrine |
| R | | Roulette |
| Tab | Affichage | Bibliothèque ou navigateur |
| | Menu ou Guide | Menu rapide |
| | L3 | Clavier à l'écran |
| M | | Musique oui/non |
| F1 / F2 | | Bibliothèque / navigateur |
| Ctrl F / Ctrl L | | Rechercher un jeu / barre d'adresse |
| Ctrl T / Ctrl W / F5 | | Nouvel onglet / fermer l'onglet / actualiser |
| F11 / Ctrl Q | | Plein écran / quitter |

## Où sont stockées vos données

| Quoi | Où |
|---|---|
| Catalogue partagé | `~/.config/estante-x/juegos.json` |
| Paramètres généraux | `~/.config/estante-x/config.json` |
| Liste des profils | `~/.config/estante-x/perfiles.json` |
| Vos thèmes | `~/.config/estante-x/temas/` |
| Données de chaque profil (favoris, temps, notes, sessions, succès, apparence, langue) | `~/.config/estante-x/perfiles/<id>/` |
| Vidéos d'arrière-plan | `~/.local/share/estante-x/videos/` |
| Traductions de l'interface | `estante_x/idiomas/textos.tsv` (dans le code) |
| Réponses mises en cache de Steam, RetroAchievements et IGDB | `~/.local/share/estante-x/cache/` |
| Captures | `~/.local/share/estante-x/capturas/<id du jeu>/` |
| Illustrations téléchargées | `~/.local/share/estante-x/arte/` |
| Session du navigateur | `~/.local/share/estante-x/web/` |
| Copies des sauvegardes | `~/.local/share/estante-x/guardados/<id du jeu>/` |
| Liste de souhaits de chaque profil | `~/.config/estante-x/perfiles/<id>/deseos.json` |
| Rapport de performances (F3) | `~/.local/share/estante-x/diagnostico.txt` |

Ce sont tous des fichiers JSON lisibles ; vous pouvez les modifier quand Estante X est fermé.

Sous Windows, `~/.config/estante-x` correspond à `%APPDATA%\estante-x` et `~/.local/share/estante-x` à `%LOCALAPPDATA%\estante-x`.

## Modifier Estante X

### Comment il est construit

Estante X est une **application Python avec PyQt6**. L'interface (étagère, barre, menus, vues et clavier) est une page web locale affichée par Qt WebEngine. Python s'occupe du système : lancer les jeux, suivre les processus, lire la manette, faire les captures, télécharger les illustrations et enregistrer les données. Les deux parties communiquent par **QWebChannel**.

```
estante_x/
  app.py            point d'entrée (python -m estante_x)
  ventana.py        fenêtre principale ; classe Puente avec tout ce que la page peut demander à Python
  rutas.py          chemins, version, paramètres par défaut et migration depuis mi-launcher
  perfiles.py       profils, PIN et données personnelles de chacun
  idiomas.py        langue choisie, tr() et catalogue pour l'interface web
  idiomas/textos.tsv  table des traductions
  externos.py       succès Steam et RetroAchievements, IGDB et vidéos d'arrière-plan
  nuevos.py         détection des nouveaux jeux
  importadores.py   Steam, Lutris, Heroic et dossiers de ROM (table SISTEMAS)
  arte.py           file de téléchargement : données Steam, jaquettes Heroic et libretro
  partidas.py       commande finale avec les performances, et classe Partida qui suit le processus
  progreso.py       sessions, succès (LOGROS_JUEGO et LOGROS_GENERALES), niveaux et statistiques
  mando.py          lecture de la manette via evdev (Linux) ou XInput (Windows) et captures d'écran
  clips.py          clips avec gpu-screen-recorder (Linux) ou ffmpeg par segments (Windows), nettoyage et limite d'espace
  streaming.py      intégration de Sunshine et données Wake-on-LAN
  qr.py             générateur de QR codes maison
  remoto.py         serveur HTTP de la télécommande
  cliente.py        application Estante X Télécommande (estante-x --remoto)
  plataforma.py     différences entre systèmes : dossiers, processus, ouverture de fichiers et commandes d'installation
  complementos.py   fonctions de la 0.9 reliées à la fenêtre (notifications, limites, souhaits, synchronisation...)
  guardados.py      copies des sauvegardes avec la liste de Ludusavi
  sincro.py         synchronisation entre ordinateurs (exporter, fusionner et signer)
  limites.py        limites de temps par profil et PIN de contrôle
  resumen.py        bilan de l'année
  deseos.py         liste de souhaits : recherche et prix (Steam et CheapShark)
  compat.py         compatibilité Linux (Steam et ProtonDB)
  discord.py        statut Discord par son canal local
  navegador.py      navigateur intégré sans barre propre
  dialogos.py       boîtes de dialogue Qt : jeu, paramètres et ROM
  web/
    estanteria.html structure de la page
    estanteria.css  styles, thèmes et ambiance
    estanteria.js   scène 3D, fiche, son et musique
    interfaz.js     barre, menus, vues, clavier, notifications et entrée unifiée
    extras.js       profils, vitrine, vidéos d'arrière-plan, nouveaux jeux, démarrage et saisons
    idioma.js       T(), formats de date et de nombre, et traduction des textes fixes
    iconos.js       icônes SVG
    complementos.js vues du bilan, des sauvegardes et de la liste de souhaits
    diagnostico.js  mesure des performances (F3) et mode léger
    remoto.html     page du téléphone
herramientas/       streaming, paquet .deb, APK, installateur Windows (windows/) et textos.py pour les traductions
android/            application de télécommande pour Android (Java, sans dépendances)
tests/              tests automatiques
.github/workflows/  tests à chaque modification et publication des versions
```

### Lancer en mode développement

```bash
ESTANTEX_DEBUG=1 ./estante-x --ventana
```

- `--ventana` ouvre dans une fenêtre au lieu du plein écran.
- `ESTANTEX_DEBUG=1` affiche dans le terminal tous les messages de la console de l'interface (les erreurs sont toujours affichées).
- Pour ne pas toucher à votre vraie bibliothèque, utilisez un dossier personnel de test : `HOME=/tmp/prueba ./estante-x --ventana`.
- Les modifications dans `web/` sont visibles après avoir redémarré Estante X.
- Tests : `QT_QPA_PLATFORM=offscreen python -m unittest discover -s tests -v`. GitHub les exécute à chaque modification.
- Versions : en poussant une étiquette (`git tag v0.8.0 && git push --tags`), GitHub construit les paquets Arch et Debian, l'installateur Windows et l'APK Android, puis publie la version avec ses notes du CHANGELOG.
- APK Android sans GitHub : `./herramientas/construir-apk.sh` (nécessite Java 17 et le SDK Android dans `ANDROID_HOME` ; le script vous demande d'accepter les licences du SDK).

### Communication entre Python et l'interface

- **De la page vers Python** : `py("nom", args...)` appelle la méthode du même nom de la classe `Puente` dans `ventana.py`. Par exemple, `py("jugar", id)` appelle `Puente.jugar`.
- **De Python vers la page** : `self.shelf.js("EX.funcion(...)")` appelle les fonctions de l'objet `EX` défini à la fin de `interfaz.js` (`EX.juegos`, `EX.ajustes`, `EX.vista`, `EX.aviso`, `EX.logros`, etc.).
- **Entrée** : clavier, souris et manette aboutissent tous à `entrada(boton)` dans `interfaz.js`. Les menus et vues ouverts sont des « calques » et reçoivent les boutons avant l'étagère.

### Recettes

**Ajouter un succès.** Dans `progreso.py`, ajoutez une entrée à `LOGROS_GENERALES` avec `(titre, description, xp, icône, (métrique, objectif))`, en marquant les textes avec `N_("...")`. Si la métrique est nouvelle, calculez-la dans `Progreso.metricas`. Pour un succès par jeu, ajoutez-le à `LOGROS_JUEGO` et sa condition dans `Progreso.evaluar`. Les icônes disponibles sont dans `ICONOS_LOGRO` de `interfaz.js`. Exécutez ensuite `python herramientas/textos.py` et traduisez les nouveaux textes.

**Ajouter un thème.**
1. Dans `estanteria.css`, copiez les règles de `body[data-tema="minimal"]`, changez le nom et ajustez les couleurs (`--acento`, `--acento2`, fond, étagères, plaques et cadres de la galerie).
2. Ajoutez-le à `SettingsDialog.TEMAS` dans `dialogos.py`.
3. Pour une musique propre au thème, ajustez `musica.generar()` dans `estanteria.js`.

**Ajouter un système d'émulateur.** Ajoutez une entrée à `SISTEMAS` dans `importadores.py` : extensions, cœurs RetroArch par ordre de préférence, commande d'un émulateur autonome (avec `{rom}`) et nom du système dans le dépôt de miniatures de libretro.

**Ajouter un importateur.**
1. Écrivez dans `importadores.py` une fonction qui renvoie une liste de dictionnaires avec au moins `nombre`, `comando` et `origen`. Ajoutez éventuellement `portada`, `fondo`, `portada_url`, `fondo_url` et `seguir` (dossier qui identifie le processus du jeu).
2. Enregistrez-la dans `Ventana.do_import` (`ventana.py`) et dans `menuImportar()` de `interfaz.js`.
3. Si le jeu s'ouvre via un autre lanceur, ajoutez son cas dans `tipo_juego` et `Partida.vivo` (`partidas.py`) pour qu'Estante X sache quand il se termine.

**Ajouter une action au menu du jeu.** Ajoutez un élément `{ t, i, accion }` dans `UI.menuJuego` (`interfaz.js`), avec son texte dans `T("...")`. S'il faut Python, créez une méthode avec `@pyqtSlot` dans `Puente`.

### Comment traduire

Tous les textes sont dans une seule table, `estante_x/idiomas/textos.tsv` : une ligne par texte, la première colonne en espagnol et une colonne par langue. Elle se modifie avec n'importe quel tableur (séparateur tabulation) ou un éditeur de texte.

1. Corrigez ou complétez la colonne de votre langue. Respectez les parties entre accolades, comme `{nombre}` ou `{n}` : elles sont remplacées par des données.
2. Si vous modifiez des textes dans le code, exécutez `python herramientas/textos.py` : il ajoute les nouveaux textes à la table et retire ceux qui ne servent plus.
3. Lancez les tests : ils vérifient qu'aucune traduction ne manque et que les accolades correspondent.

Dans le code, les textes sont marqués avec `tr("...")` en Python et `T("...")` dans l'interface web ; les textes fixes du HTML portent l'attribut `data-t`. Pour ajouter une langue, ajoutez-la à `CODIGOS`, `NOMBRES` et `LOCALES` dans `estante_x/idiomas.py` et ajoutez sa colonne à la table.

### Style et contributions

- Code et commentaires en espagnol neutre ; les textes de l'interface passent par la table des traductions.
- Python avec des noms descriptifs et sans nouvelle dépendance obligatoire ; si quelque chose est facultatif, il doit échouer avec un message clair (comme `python-evdev`).
- Avant de proposer des modifications, exécutez `python -m pyflakes estante_x tests` et les tests, et essayez avec `--ventana`.
- Les modifications se proposent par pull request en expliquant ce qui change et pourquoi, avec une capture si cela touche l'interface.

## Feuille de route

- Corriger l'image noire lors du streaming avec Sunshine et Moonlight.
- Tester et peaufiner la version Windows sur de vrais ordinateurs.

## Dépannage

| Problème | Que faire |
|---|---|
| Il ne démarre pas et mentionne `QtWebEngineWidgets` | Installez PyQt6-WebEngine (`python-pyqt6-webengine` sous Arch, `python3-pyqt6.qtwebengine` sous Debian). |
| La combinaison de capture ne fait rien | Installez `python-evdev`. Vérifiez que votre utilisateur peut lire `/dev/input/event*` : les manettes sont généralement autorisées pour la session active. |
| « Impossible de prendre la capture » | Installez `spectacle` (KDE) ou `grim` (wlroots). |
| Estante X ne revient pas seul à la fermeture d'un jeu | Cela arrive quand il ne reconnaît pas le processus du jeu. Rouvrez-le depuis la zone de notification et ouvrez une issue en indiquant l'origine du jeu. |
| Un jeu Steam n'applique pas GameMode ou MangoHud | Copiez la ligne générée par la boîte Performances dans les options de lancement de Steam. |
| Moonlight ne trouve pas le PC | Utilisez l'adresse IP réelle du PC (`ip -4 addr`) avec le bouton + de Moonlight et vérifiez que le pare-feu autorise les ports de Sunshine (`instalar-streaming.sh` les ouvre). |
| Moonlight affiche une image noire | Le PC a besoin d'une sortie vidéo active : branchez un écran, un adaptateur HDMI « dummy » ou un écran virtuel. Vérifiez aussi l'autorisation de capture (`instalar-streaming.sh` l'accorde). |
| Un clip ne se lit pas dans la galerie | Utilisez « Voir dans le lecteur ». Certaines versions de Qt WebEngine n'incluent pas le codec H.264. |
| La combinaison de clip ne fait rien | Les clips ne sont enregistrés qu'avec un jeu lancé depuis Estante X et gpu-screen-recorder installé. |
| La télécommande ne s'ouvre pas sur le téléphone | Vérifiez que les deux appareils sont sur le même réseau et que le pare-feu autorise le port choisi. |
| J'ai oublié le PIN d'un profil | Estante X fermé, videz `"pin"` et `"sal"` de ce profil dans `~/.config/estante-x/perfiles.json`. |
| Les succès Steam n'apparaissent pas | Vérifiez la clé et que votre profil Steam affiche les détails de jeu en public. |
| La vidéo d'arrière-plan ne s'affiche pas | Utilisez des fichiers WebM (VP9 ou AV1) ; certaines versions de Qt WebEngine n'incluent pas H.264. La bande-annonce Steam est enregistrée en AV1. |
| Le chinois, le japonais, le hindi ou l'arabe s'affichent en carrés | Installez `noto-fonts` et `noto-fonts-cjk` (`fonts-noto-core` et `fonts-noto-cjk` sous Debian). |
| L'application de télécommande ne trouve pas le PC | Vérifiez que la télécommande est activée et autorisez dans le pare-feu du PC le port 8764/UDP et celui de la télécommande (8765/TCP par défaut). Vous pouvez aussi saisir l'adresse. |
| Windows indique que l'installateur n'est pas fiable | L'installateur n'est pas signé. Cliquez sur **Informations complémentaires > Exécuter quand même**. |
| Les clips ne s'enregistrent pas sous Windows | Installez ffmpeg (`winget install ffmpeg`) et redémarrez Estante X. |
| L'étagère ne défile pas de façon fluide | Appuyez sur F3 pour voir si la carte graphique est utilisée et suivez les étapes de « Performances et mode léger ». |
| Les sauvegardes d'un jeu ne sont pas copiées | Installez PyYAML (`python-yaml`) et, si le jeu n'est pas dans la liste de Ludusavi, indiquez son dossier dans Modifier > Sauvegardes. |
| La synchronisation ne trouve pas l'autre ordinateur | Utilisez le même code sur les deux et autorisez dans le pare-feu le port de la télécommande (8765/TCP) et 8764/UDP. |
| Discord n'affiche pas le jeu | Discord doit être ouvert sur le même PC (la version Flatpak fonctionne aussi) et l'ID d'application doit être correct. |
| L'interface est trop petite ou trop grande | Changez l'échelle dans Paramètres > Apparence. |

## Licence

Estante X est distribué sous [licence MIT](../LICENSE). Vous pouvez l'utiliser, le modifier et le redistribuer librement, en conservant l'avis de copyright.

Le dessin de manette du logo provient de [SVG Repo](https://www.svgrepo.com/) (« game controller gaming »).
