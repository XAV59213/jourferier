# Changelog

## 1.6.0 - 2027-01-02

- Anecdotes propres à plusieurs pays : Belgique, Suisse, Luxembourg, Monaco, Allemagne, Autriche, Espagne, Portugal, Italie, Pays-Bas, Irlande, États-Unis, Canada, Maroc, Tunisie, Algérie, Sénégal et Côte d'Ivoire. Chaque anecdote est reconnue par le pays et le nom anglais du férié, et sa source est indiquée.
- Traduction des anecdotes en allemand, espagnol, italien, néerlandais et portugais, en plus du français et de l'anglais. Les anecdotes propres à un pays existent aussi dans la langue de ce pays quand elle fait partie de ces langues.
- La carte Lovelace accepte `language` : `fr`, `en`, `de`, `es`, `it`, `nl`, `pt`, ou `auto` pour suivre la langue de Home Assistant. Les attributs `anecdote` et `anecdote_en` sont conservés.
- Option facultative **Pays natal** dans la configuration et les options (aucun par défaut). Le calendrier ajoute alors les fériés du pays natal, avec le drapeau et le code du pays. `sensor.jour_ferie` expose `native_country`, `next_native_holiday`, `next_native_holiday_date` et `next_native_holiday_anecdote`. Les binary sensors restent basés sur le pays de résidence.
- Migration des entrées vers la version 3 : sans pays natal, rien ne change.
- Traductions de l'option dans les 7 langues.

## 1.5.0 - 2027-01-02

- Ajout d'une **anecdote** (origine, histoire, traditions) pour les jours fériés, sur le modèle de Phase de la Lune : les 11 jours fériés français ainsi que le Vendredi Saint et la Saint Étienne d'Alsace-Moselle, puis les fériés communs à de nombreux pays (Nouvel An, Épiphanie, Vendredi saint, Pâques, lundi de Pâques, 1er mai, Ascension, Pentecôte, Assomption, Toussaint, 11 novembre, Noël, 26 décembre…).
- `sensor.jour_ferie` expose les attributs `anecdote` / `anecdote_en` (férié du jour) et `next_holiday_anecdote` / `next_holiday_anecdote_en` (prochain férié) ; `binary_sensor.est_ferie` et `binary_sensor.demain_est_ferie` exposent `anecdote` / `anecdote_en`. Un férié sans anecdote donne un attribut vide (`null`), sans erreur.
- La carte Lovelace **Jours fériés** affiche les anecdotes, avec deux options : `show_anecdote` (vrai par défaut) et `language` (`fr` par défaut, ou `en`).
- Le calendrier ajoute l'anecdote à la description de chaque événement.
- Les faits ont été vérifiés sur Wikipédia en français et service-public.fr ; les sources sont indiquées dans `custom_components/jourferier/anecdotes.py`.
- Tests ajoutés pour les anecdotes.

## 1.4.0 - 2027-01-02

- Merci à @ardillon42 pour sa contribution ([PR #15](https://github.com/XAV59213/jourferier/pull/15)).
- Correction des usages dépréciés de Home Assistant : utilisation de `_attr_native_value` et `_attr_extra_state_attributes`, de `dt_util.get_default_time_zone()`, d'un `DeviceInfo` typé et de `SelectOptionDict` ; la carte Lovelace est enregistrée avec le chemin en chaîne dans `StaticPathConfig`.
- Le jour en cours est désormais déterminé selon le fuseau horaire configuré dans Home Assistant.
- Ajout d'une suite de tests **pytest**.
- Mise à jour de la dépendance vers `holidays>=0.111`.
- **Version minimale requise : Home Assistant 2026.12.2**, qui corrige la faille de sécurité critique de la bibliothèque orjson ([mise à jour de sécurité Home Assistant 2026.12.2](https://www.home-assistant.io/blog/2026/12/11/critical-security-update-in-home-assistant-2026-12-2/)).

## 1.3.1 - 2026-11-20

- README : ajout du bouton **Discuter sur Forum Domotique** et du badge cliquable **GitHub Stars**.
- Aucun changement fonctionnel.


## 1.3.0 - 2026-11-20

- Choix du **pays** (et d'une subdivision si elle existe) via la bibliothèque Python `holidays`, déjà utilisée par Home Assistant. La France reste le défaut, avec les libellés historiques.
- Option **Alsace-Moselle** conservée pour la France ; les installations existantes sont migrées sans casse (pays absent = France, réglage Alsace-Moselle conservé).
- Sélection facultative de la langue des noms de fêtes lorsque `holidays` la propose (par défaut la langue de Home Assistant si elle est supportée ; français pour la France).
- Dépendance `holidays>=0.50` ajoutée au manifeste, compatible avec Home Assistant 2024.6 (0.50/0.51) jusqu'au pin actuel du noyau (0.107).
- Interface traduite en allemand, anglais, espagnol, français, italien, néerlandais et portugais.


## 1.2.9 - 2026-11-20

- Ajout d'une option **Alsace-Moselle** (désactivée par défaut) pour inclure le Vendredi Saint et la Saint Étienne, disponible à l'installation et modifiable ensuite dans les options de l'intégration.
- Précision dans le README : les dates de Pâques, de l'Ascension et de la Pentecôte sont recalculées chaque année.
- Correction : le capteur utilise désormais `get_device_info()` (version et lien du dépôt à jour), au lieu d'informations d'appareil obsolètes.


## 1.2.8 - 2026-11-07

- Nettoyage suite à la revue de Frenck : suppression de la déclaration et de la documentation du service obsolète `jourferier.create_card`, déjà retiré du code.
- README : alignement de la version affichée sur la release actuelle 1.2.7.

## 1.2.6

- fix(i18n): état sensor `aucun` en minuscules (hassfest)
- i18n: compléter en.json et strings.json

## 1.2.5 - 2026-10-31

### Ajouté
- Carte Lovelace native **Jours fériés** (`custom:jour-ferie-card`) livrée avec l'intégration :
  - ressource JS servie sur `/jourferier/jour-ferie-card.js` et enregistrée automatiquement dans Lovelace ;
  - éditeur visuel (`getConfigForm`) : sélecteur de capteur et titre, libellés en français ;
  - affiche le jour férié du jour (ou « Aujourd'hui, pas de jour férié. ») et le prochain jour férié avec le nombre de jours.
- Rectificatif : le service `jourferier.create_card` avait déjà été retiré du code ; utiliser les exemples de cartes ou la carte Lovelace native.

## 1.2.4
- Docs : badge téléchargements cumulés.
