[English](README.md) | [中文](使用说明_中文.md) | Français

# DesktopCountdown v2.0

Un widget de bureau Windows léger et toujours au premier plan réunissant compte à rebours / horloge en direct, liste de tâches, rappel marche & eau et 17 thèmes (dont 7 transparents).

## Démarrage rapide

- **Depuis les sources** (Python 3.10+ et Pillow) : lancez `pythonw countdown.pyw`
- **Version portable** : téléchargez l'archive depuis **Releases**, décompressez-la et double-cliquez sur `DesktopCountdown.exe` (gardez `_internal/` dans le même dossier ; les réglages sont sauvegardés dans `countdown_config.json`).

## Fonctionnalités clés

- **Compte à rebours & Horloge** : Décompte par défaut jusqu'à `23:59:59` ou jusqu'à une date cible (« Dépassé Xj » une fois échue) ; basculez vers l'horloge `HH:MM:SS` depuis la barre supérieure.
- **Liste de tâches** : Ajoutez, cochez, double-cliquez pour modifier et supprimez vos tâches avec sauvegarde automatique.
- **Rappel Marche & Eau** : Sablier en bas à droite — **rouge** = désactivé, **vert** = actif avec niveau de sable animé ; sonnerie et fenêtre pop-up au premier plan (60 min par défaut, personnalisable).
- **17 thèmes & Interface trilingue** : 7 thèmes transparents, opacité réglable (fenêtre et texte), interface Français / English / 中文.

## Raccourcis et gestes souris

| Action | Geste |
| --- | --- |
| Déplacer la fenêtre | Glisser la barre `···` en haut ou une zone vide |
| Redimensionner | Glisser l'un des 8 bords / coins |
| Mode Mini : taille / restaurer | Molette pour ajuster la police · Double-clic sur le grand texte pour restaurer |
| Ouvrir les réglages (mode normal) | Double-clic sur le grand texte ou clic sur **Paramètres** |
| Sablier de rappel | **Clic simple** : réinitialiser le cycle · **Double-clic** : activer/désactiver · **Survol** : voir le temps restant |
| Menu contextuel | Clic droit n'importe où sur la fenêtre |
