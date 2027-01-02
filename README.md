
# 🇫🇷 Jour Férié

# 📨 Jour Férié – Intégration Home Assistant

![Logo](https://raw.githubusercontent.com/XAV59213/jourferier/main/image/logo.png)

[![HACS Default](https://img.shields.io/badge/HACS-Default-41BDF5.svg)](https://hacs.xyz) [![Release](https://img.shields.io/github/v/release/XAV59213/jourferier?label=release)](https://github.com/XAV59213/jourferier/releases/latest) [![Hassfest](https://img.shields.io/github/actions/workflow/status/XAV59213/jourferier/hassfest.yaml?branch=main&label=Hassfest&logo=github)](https://github.com/XAV59213/jourferier/actions/workflows/hassfest.yaml) [![HACS validation](https://img.shields.io/github/actions/workflow/status/XAV59213/jourferier/validate.yaml?branch=main&label=HACS%20validation&logo=github)](https://github.com/XAV59213/jourferier/actions/workflows/validate.yaml) [![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE) [![Downloads](https://img.shields.io/github/downloads/XAV59213/jourferier/total.svg?label=Downloads)](https://github.com/XAV59213/jourferier/releases) [![Version](https://img.shields.io/github/v/release/XAV59213/jourferier?label=VERSION&color=blue)](https://github.com/XAV59213/jourferier/releases/latest) [![Home Assistant](https://img.shields.io/badge/HOME%20ASSISTANT-%3E%3D2026.12.2-41BDF5.svg)](https://www.home-assistant.io) [![GitHub Stars](https://img.shields.io/github/stars/XAV59213/jourferier?style=social)](https://github.com/XAV59213/jourferier/stargazers)

[![Discuter sur Forum Domotique](docs/badges/forum-domotique-badge-40.svg)](https://forumdomotique.com/forums/topic/194-%F0%9F%87%AB%F0%9F%87%B7-int%C3%A9gration-ha-jour-f%C3%A9ri%C3%A9-capteur-de-jours-f%C3%A9ri%C3%A9s/)

[![Découvre ma vitrine](docs/badges/vitrine-badge-40.svg)](https://xav59213.github.io/)

📖 Guides, tests et toutes mes intégrations en français sur [ma vitrine](https://xav59213.github.io/mes-integrations/)

[![Buy Me A Coffee](https://img.buymeacoffee.com/button-api/?text=xav59213&emoji=&slug=xav59213&button_colour=5F7FFF&font_colour=ffffff&font_family=Cookie&outline_colour=000000&coffee_colour=FFDD00)](https://www.buymeacoffee.com/xav59213)

## Via HACS (recommandé)

[![Open your Home Assistant instance and open a repository inside the Home Assistant Community Store.](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=XAV59213&repository=jourferier&category=integration)

[![Open your Home Assistant instance and start setting up a new integration.](https://my.home-assistant.io/badges/config_flow_start.svg)](https://my.home-assistant.io/redirect/config_flow_start/?domain=jourferier)


**Une intégration Home Assistant pour suivre les jours fériés en France**  
Affichez si **aujourd’hui ou demain est un jour férié** via des capteurs et **intégrez automatiquement les jours fériés** dans votre calendrier Home Assistant.

---

## 📸 Aperçu

![Carte Lovelace Jour Férié dans Home Assistant](docs/images/apercu-carte-jour-ferie.png)

## 📦 Fonctionnalités

- 🗓️ **Capteur `sensor.jour_ferie`**
  - Nom du jour férié actuel (ou `Aucun`)
  - Prochain jour férié
  - Nombre de jours restants
  - Date du prochain pont potentiel
  - Anecdote du jour férié (attributs `anecdote` et `anecdote_en`) et du prochain jour férié (`next_holiday_anecdote` et `next_holiday_anecdote_en`)

- 🔀 **Binary sensor `binary_sensor.est_ferie`**
  - `on` = Aujourd’hui est un jour férié
  - `off` = Jour normal
  - Attributs `holiday_name`, `date` et anecdote du jour (`anecdote`, `anecdote_en`)
  - **Idéal pour bloquer réveils, alarmes, etc.**

- 🔀 **Binary sensor `binary_sensor.demain_est_ferie`**
  - `on` = Demain est un jour férié
  - `off` = Demain est un jour normal
  - Attributs `holiday_name`, `date` et anecdote du lendemain (`anecdote`, `anecdote_en`)
  - Utile pour préparer la veille (réveil, chauffage, poubelles…)

- 📅 **Calendrier `calendar.jour_ferie_calendar`**
  - Événements sur une journée complète pour chaque jour férié, avec l'anecdote dans la description

- 🌍 **Choix du pays**
  - Jours fériés d’un pays supporté par la bibliothèque Python `holidays` (la même que Home Assistant)
  - Subdivision facultative (Land, État, territoire d’outre-mer…) lorsqu’elle existe
  - Langue des noms de fêtes si la bibliothèque la propose
  - Pour la France, les libellés habituels sont conservés ; l’option **Alsace-Moselle** reste disponible

- 🧩 **Configuration simplifiée**
  - Ajout et modification via l’interface Home Assistant (UI)
  - Interface disponible en allemand, anglais, espagnol, français, italien, néerlandais et portugais

---

## 🛠️ Installation

### ✅ Prérequis

- Home Assistant ≥ `2026.12.2`
- [HACS](https://hacs.xyz/) recommandé

### 📥 Installation via HACS (recommandée)

1. Ouvrir **HACS**
2. Rechercher **Jour Férié**
3. Télécharger l'intégration
4. Redémarrer Home Assistant
5. Aller dans **Paramètres > Appareils & Services > Ajouter une intégration**
6. Sélectionner **Jour Férié**, choisir le pays (France par défaut), puis éventuellement une subdivision, une langue et l’option Alsace-Moselle (France uniquement)

### 📂 Installation manuelle

1. Télécharger la dernière version du dépôt
2. Copier le dossier `custom_components/jourferier` vers :
   ```
   /config/custom_components/
   ```
3. Redémarrer Home Assistant
4. Ajouter l’intégration via **Paramètres > Appareils & Services**

---

## 📊 Utilisation

### 🔎 Capteur : `sensor.jour_ferie`

#### 📋 Exemple carte d'entité

```yaml
type: entity
entity: sensor.jour_ferie
name: Jour Férié
icon: mdi:calendar-star
```

#### 📝 Exemple carte Markdown (template)

```yaml
type: markdown
content: |
  {% set sensor = 'sensor.jour_ferie' %}
  {% set holiday_name = state_attr(sensor, 'holiday_name') | default('Aucun') %}
  {% set today_holiday = holiday_name if holiday_name != 'Aucun' else None %}
  {% set next_holiday = state_attr(sensor, 'next_holiday') | default(None) %}
  {% set days_until = state_attr(sensor, 'days_until') | default(None) %}
  {% if today_holiday %}
  - 🎉 **Aujourd'hui, c'est {{ today_holiday }} !**
  {% else %}
  - Aujourd'hui, pas de jour férié.
  {% endif %}
  {% if next_holiday and days_until is not none and days_until | float >= 0 %}
  - Le prochain jour férié est **{{ next_holiday }}** dans **{{ days_until | int }} jour{{ 's' if days_until | int != 1 else '' }}**.
  {% else %}
  - Aucun jour férié à venir. Vérifiez la configuration du capteur {{ sensor }}.
  {% endif %}
```

---

### 🗓️ Calendrier : `calendar.jour_ferie_calendar`

#### Exemple carte calendrier :

```yaml
type: calendar
entities:
  - calendar.jour_ferie_calendar
```
### 🔀 Binary sensors

#### Aujourd'hui : `binary_sensor.est_ferie`

```yaml
# Condition pour bloquer un réveil les jours fériés
condition:
  - condition: state
    entity_id: binary_sensor.est_ferie
    state: "off"
```

#### Demain : `binary_sensor.demain_est_ferie`

```yaml
# La veille d'un jour férié
condition:
  - condition: state
    entity_id: binary_sensor.demain_est_ferie
    state: "on"
```
---

### 🎉 Carte Lovelace native : « Jours fériés »

L'intégration fournit sa propre carte (`custom:jour-ferie-card`), aucune installation séparée :
la ressource `/jourferier/jour-ferie-card.js` est servie et ajoutée automatiquement aux ressources Lovelace.

- Tableau de bord → **Modifier** → **Ajouter une carte** → **Jours fériés**
- Éditeur visuel : choix du capteur (`sensor.jour_ferie` par défaut), du titre, de la langue des anecdotes (`fr` ou `en`) et de l'affichage des anecdotes

Rendu : « Aujourd'hui, pas de jour férié. » (ou « Aujourd'hui, c'est **Noël**. ») puis
« Le prochain jour férié est **Toussaint** dans **1 jour**. »

```yaml
type: custom:jour-ferie-card
entity: sensor.jour_ferie
title: Jours fériés 🎉
show_anecdote: true
language: fr
```

Si la carte n'apparaît pas : vider le cache du navigateur, ou ajouter à la main
`/jourferier/jour-ferie-card.js` en **module JavaScript** (Paramètres → Tableaux de bord → Ressources).

---

## ✨ Anecdotes des jours fériés

L'intégration associe une courte anecdote (origine, histoire, traditions) aux jours fériés :

- les **11 jours fériés français**, ainsi que le **Vendredi Saint** et la **Saint Étienne** d'Alsace-Moselle ;
- des fériés communs à de nombreux pays : Nouvel An, Épiphanie, Jeudi saint, Vendredi saint, Samedi saint, Pâques, lundi de Pâques, 1er mai, Ascension, Pentecôte, lundi de Pentecôte, Fête-Dieu, Assomption, Toussaint, 2 novembre, 11 novembre, Immaculée Conception, 24 décembre, Noël, 26 décembre (Saint Étienne ou Boxing Day) et Saint-Sylvestre.

Chaque anecdote existe en français et en anglais. Pour la France, le jour férié est reconnu par sa date, quelle que soit la langue choisie pour les noms. Pour les autres pays, il est reconnu par son nom. Un jour férié sans anecdote laisse l'attribut vide, sans erreur.

Les faits ont été vérifiés sur [Wikipédia en français](https://fr.wikipedia.org/wiki/F%C3%AAtes_et_jours_f%C3%A9ri%C3%A9s_en_France) et [service-public.fr](https://www.service-public.fr/particuliers/vosdroits/F2405) ; les sources de chaque anecdote sont indiquées dans `custom_components/jourferier/anecdotes.py`.

Exemple, pour lire l'anecdote du prochain jour férié :

```yaml
type: markdown
content: >
  {{ state_attr('sensor.jour_ferie', 'next_holiday_anecdote') }}
```

---

## 🔍 Détails du capteur

| Attribut       | Description                                 |
|----------------|---------------------------------------------|
| `state`        | Nom du jour férié ou `Aucun`                |
| `holiday_name` | Nom du jour férié actuel                    |
| `date`         | Date du jour (format `DD:MM`)               |
| `next_holiday` | Nom du prochain jour férié                  |
| `days_until`   | Nombre de jours restants jusqu’au prochain |
| `prochain_pont_potentiel` | Date (`DD:MM`) du prochain jour ouvré entre deux jours de repos (week-end ou jour férié), ou `Aucun` |
| `anecdote` | Anecdote (origine, histoire, traditions) du jour férié, en français, ou vide si aujourd'hui n'est pas férié ou si le férié n'a pas d'anecdote |
| `anecdote_en` | Même anecdote, en anglais |
| `next_holiday_anecdote` | Anecdote du prochain jour férié, en français, ou vide |
| `next_holiday_anecdote_en` | Même anecdote, en anglais |

---

## 📅 Jours fériés inclus

| Date         | Jour férié             |
|--------------|------------------------|
| 1er janvier  | Jour de l’An           |
| Lundi de Pâques | Lundi de Pâques     |
| 1er mai      | Fête du Travail        |
| 8 mai        | Victoire 1945          |
| Ascension    | Ascension              |
| Lundi de Pentecôte | Lundi de Pentecôte |
| 14 juillet   | Fête Nationale         |
| 15 août      | Assomption             |
| 1er novembre | Toussaint              |
| 11 novembre  | Armistice 1918         |
| 25 décembre  | Noël                   |

Les dates mobiles (**Lundi de Pâques**, **Ascension**, **Lundi de Pentecôte**) sont recalculées automatiquement chaque année.

Ce tableau décrit le **calendrier national français par défaut**. Les libellés ci-dessus (par exemple « Victoire 1945 », « Fête Nationale », « Armistice 1918 ») sont conservés pour la France, y compris sur une installation existante.

---

## 🌍 Pays, subdivision et langue

À l’installation, puis via **Paramètres > Appareils & services > Jour Férié > Configurer** :

1. **Pays** — la liste est celle des pays pris en charge par la bibliothèque [`holidays`](https://github.com/vacanza/holidays) (la même que les intégrations officielles *Holiday* et *Workday*). La **France** reste la valeur par défaut.
2. **Subdivision** (facultative) — proposée uniquement si le pays en a (par exemple un Land allemand, un État américain, un territoire d’outre-mer français). Sans subdivision, seuls les jours fériés nationaux du pays sont suivis.
3. **Langue des noms de fêtes** — proposée si `holidays` la fournit pour ce pays. Par défaut, la langue de Home Assistant est utilisée lorsqu’elle est supportée, sinon la langue par défaut du pays. Pour la France, la langue par défaut reste le français afin de conserver les libellés historiques.

Les installations déjà présentes sont migrées automatiquement vers la France, sans perdre l’option Alsace-Moselle. Le nom de l’appareil et les identifiants des entités ne changent pas.

---

## ➕ Option Alsace-Moselle (France)

Lorsque le pays est la **France**, une option **Alsace-Moselle**, désactivée par défaut, ajoute les deux jours fériés observés dans le Bas-Rhin, le Haut-Rhin et la Moselle :

| Date | Jour férié |
|------|------------|
| Vendredi Saint (2 jours avant Pâques) | Vendredi Saint |
| 26 décembre | Saint Étienne |

Cette option s’appuie sur le code de subdivision officiel de la bibliothèque `holidays` (`6AE` / `57` sur les versions récentes, `GES` sur les versions livrées avec Home Assistant 2024.6). Elle n’est proposée que pour la France et s’applique lorsqu’aucune autre subdivision n’est sélectionnée. Elle peut être activée à l’installation ou plus tard dans les options ; l’entrée est rechargée automatiquement. Le Vendredi Saint est recalculé chaque année.

---

## ⚙️ Informations techniques

| Élément          | Détail                             |
|------------------|------------------------------------|
| **Domaine**       | `jourferier`                      |
| **Configuration** | Interface graphique (`config_flow`), traduite en DE, EN, ES, FR, IT, NL et PT |
| **Propriétaire**  | [@XAV59213](https://github.com/XAV59213) |
| **Code source**   | [GitHub](https://github.com/XAV59213/jourferier) |
| **Suivi bugs**    | [Issues](https://github.com/XAV59213/jourferier/issues) |
| **Version**       | `1.4.0`                            |
| **Compatibilité** | Home Assistant ≥ `2026.12.2`       |
| **Dépendances**   | `holidays>=0.111` (déjà utilisée par Home Assistant) |

---

## 🙌 Contribuer

- 🐞 **Signaler un bug** : [Créer une issue](https://github.com/XAV59213/jourferier/issues)
- 💡 **Proposer une amélioration** : Pull Request bienvenue !
- ☕ **Soutenir le projet** : [Buy Me a Coffee](https://www.buymeacoffee.com/xav59213) 

## 🌐 Plus de contenus

Guides, tests produits et actualités Home Assistant sur ma vitrine : [Forum Domotique – vitrine de XAV59213](https://xav59213.github.io/)

Fiche de l'intégration sur la vitrine : [Jour Férié – capteur de jours fériés](https://xav59213.github.io/sujets/194-integration-ha-jour-ferie-capteur-de-jours-feries/messages.html)

---

> 🇫🇷 **Un composant simple, pratique et festif pour ne jamais rater un jour férié en France !**
