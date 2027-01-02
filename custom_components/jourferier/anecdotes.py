"""Anecdotes (origine, histoire, traditions) des jours fériés.

Chaque anecdote existe en français (``fr``) et en anglais (``en``), comme les
anecdotes de l'intégration Phase de la Lune. Les faits ont été vérifiés sur
Wikipédia en français et service-public.fr ; les sources sont indiquées dans le
champ ``sources`` de chaque entrée (documentation, non exposé aux capteurs).

Correspondance entre un jour férié et son anecdote :

- pour la France (toutes langues et subdivisions), le férié est reconnu par sa
  date, ce qui fonctionne quelle que soit la langue des noms renvoyée par
  ``holidays`` (fr, en_US, th, uk) ;
- pour les autres pays, le nom anglais du férié (``holidays`` en ``en_US``) est
  comparé à une liste de noms exacts ; à défaut, le nom affiché est comparé à
  une liste d'alias (fr, en, de, es, it, nl, pt).

Un férié non reconnu n'a pas d'anecdote : les attributs valent alors ``None``.
"""
from __future__ import annotations

import logging
import re
import unicodedata
from datetime import date, timedelta
from functools import lru_cache
from typing import Any

from .anecdotes_countries import COUNTRY_ANECDOTES
from .anecdotes_i18n import EXISTING_TRANSLATIONS

_LOGGER = logging.getLogger(__name__)

# Langues de l'interface prises en charge pour les anecdotes.
ANECDOTE_LANGUAGES = ("fr", "en", "de", "es", "it", "nl", "pt")

# Langue du pays, si elle fait partie des 7 langues de l'interface.
COUNTRY_LANGUAGES: dict[str, str] = {
    "FR": "fr", "MC": "fr", "LU": "fr",
    "MA": "fr", "TN": "fr", "DZ": "fr", "SN": "fr", "CI": "fr",
    "BE": "nl", "NL": "nl",
    "DE": "de", "AT": "de", "CH": "de",
    "ES": "es", "IT": "it", "PT": "pt",
    "GB": "en", "IE": "en", "US": "en", "CA": "en",
}

ANECDOTES: dict[str, dict[str, Any]] = {
    "new_year": {
        "fr": (
            "Le 1er janvier ouvre l’année du calendrier grégorien. Les Romains "
            "dédiaient ce jour à Janus, dieu des portes et des commencements, qui a "
            "donné son nom au mois de janvier. En France, l’année commence le "
            "1er janvier depuis l’édit de Roussillon de Charles IX, en 1564, et ce "
            "jour est férié depuis 1810."
        ),
        "en": (
            "1 January opens the year in the Gregorian calendar. The Romans "
            "dedicated this day to Janus, the god of doors and beginnings, who gave "
            "his name to the month of January. In France, the year has begun on "
            "1 January since the Edict of Roussillon issued by Charles IX in 1564, "
            "and the day has been a public holiday since 1810."
        ),
        "sources": [
            "https://fr.wikipedia.org/wiki/Jour_de_l%27an",
            "https://fr.wikipedia.org/wiki/F%C3%AAtes_et_jours_f%C3%A9ri%C3%A9s_en_France",
        ],
    },
    "epiphany": {
        "fr": (
            "Le 6 janvier, l’Épiphanie célèbre dans la tradition catholique la "
            "visite des Rois mages à l’enfant Jésus, venus lui offrir l’or, l’encens "
            "et la myrrhe. En France, en Belgique et en Suisse, on partage depuis le "
            "Moyen Âge une galette des rois contenant une fève : celui qui la trouve "
            "devient le roi ou la reine."
        ),
        "en": (
            "On 6 January, Epiphany celebrates in the Catholic tradition the visit "
            "of the Magi to the infant Jesus, bringing him gold, frankincense and "
            "myrrh. In France, Belgium and Switzerland, a king cake containing a "
            "bean has been shared since the Middle Ages: whoever finds it becomes "
            "king or queen for the day."
        ),
        "sources": ["https://fr.wikipedia.org/wiki/%C3%89piphanie"],
    },
    "good_friday": {
        "fr": (
            "Le Vendredi saint, le vendredi qui précède le dimanche de Pâques, "
            "commémore la crucifixion et la mort de Jésus-Christ. C’est un jour de "
            "recueillement pour les chrétiens, férié dans de nombreux pays. En "
            "Alsace-Moselle, le droit local en fait un jour férié supplémentaire, dans les "
            "communes qui ont un temple protestant ou une église mixte."
        ),
        "en": (
            "Good Friday, the Friday before Easter Sunday, commemorates the "
            "crucifixion and death of Jesus Christ. It is a day of reflection for "
            "Christians and a public holiday in many countries. In Alsace-Moselle, "
            "local law makes it an additional public holiday in communes that have a "
            "Protestant church or a shared church."
        ),
        "sources": [
            "https://fr.wikipedia.org/wiki/Vendredi_saint",
            "https://fr.wikipedia.org/wiki/F%C3%AAtes_et_jours_f%C3%A9ri%C3%A9s_en_France",
            "https://www.service-public.fr/particuliers/vosdroits/F2405",
        ],
    },
    "holy_saturday": {
        "fr": (
            "Le Samedi saint, veille du dimanche de Pâques, fait partie du Triduum "
            "pascal. Dans le rite romain, c’est un jour de silence et d’attente : "
            "aucune messe n’y est célébrée, et la célébration de la Résurrection "
            "commence le soir avec la vigile pascale."
        ),
        "en": (
            "Holy Saturday, the day before Easter Sunday, is part of the Easter "
            "Triduum. In the Roman rite it is a day of silence and waiting: no Mass "
            "is celebrated, and the celebration of the Resurrection begins in the "
            "evening with the Easter Vigil."
        ),
        "sources": ["https://fr.wikipedia.org/wiki/Samedi_saint"],
    },
    "easter": {
        "fr": (
            "Pâques, la fête la plus importante du christianisme, commémore la "
            "résurrection de Jésus. Elle est attestée depuis le IIe siècle et "
            "plonge ses racines dans la Pâque juive. Sa date est mobile : le concile "
            "de Nicée l’a fixée au premier dimanche après la première pleine lune "
            "qui suit le 21 mars."
        ),
        "en": (
            "Easter, the most important festival of Christianity, commemorates the "
            "resurrection of Jesus. It is attested from the 2nd century and has its "
            "roots in the Jewish Passover. Its date is movable: the Council of "
            "Nicaea set it on the first Sunday after the first full moon following "
            "21 March."
        ),
        "sources": ["https://fr.wikipedia.org/wiki/P%C3%A2ques"],
    },
    "easter_monday": {
        "fr": (
            "Le lendemain du dimanche de Pâques, le lundi de Pâques est le deuxième "
            "jour de l’octave de Pâques, la semaine qui suit la Résurrection. En "
            "France, il est férié depuis une loi du 8 mars 1886 ; la fête religieuse "
            "a lieu le dimanche."
        ),
        "en": (
            "The day after Easter Sunday, Easter Monday is the second day of the "
            "Easter octave, the week following the Resurrection. In France it has "
            "been a public holiday since a law of 8 March 1886; the religious feast "
            "itself takes place on the Sunday."
        ),
        "sources": [
            "https://fr.wikipedia.org/wiki/Lundi_de_P%C3%A2ques",
            "https://fr.wikipedia.org/wiki/F%C3%AAtes_et_jours_f%C3%A9ri%C3%A9s_en_France",
        ],
    },
    "maundy_thursday": {
        "fr": (
            "Le Jeudi saint, le jeudi qui précède Pâques, commémore pour les "
            "chrétiens l’institution de l’eucharistie par Jésus lors de la Cène, son "
            "dernier repas avec ses disciples avant son arrestation."
        ),
        "en": (
            "Maundy Thursday, the Thursday before Easter, commemorates for "
            "Christians the institution of the Eucharist by Jesus at the Last "
            "Supper, his last meal with his disciples before his arrest."
        ),
        "sources": ["https://fr.wikipedia.org/wiki/Jeudi_saint"],
    },
    "labour_day": {
        "fr": (
            "Le 1er mai célèbre les conquêtes sociales des travailleurs et trouve "
            "son origine dans les combats pour la journée de huit heures. Le "
            "20 juillet 1889, la IIe Internationale décide d’en faire chaque année "
            "une journée de manifestation. En France, on offre ce jour-là du muguet, "
            "porte-bonheur."
        ),
        "en": (
            "1 May celebrates the social gains of workers and has its origins in "
            "the struggle for the eight-hour day. On 20 July 1889, the Second "
            "International decided to make it a yearly day of demonstrations. In "
            "France, lily of the valley is traditionally given on this day as a "
            "good-luck charm."
        ),
        "sources": [
            "https://fr.wikipedia.org/wiki/F%C3%AAte_du_Travail",
            "https://fr.wikipedia.org/wiki/Muguet_de_mai",
        ],
    },
    "victory_1945": {
        "fr": (
            "Le 8 mai commémore la capitulation sans condition de l’Allemagne nazie, "
            "qui met fin à la Seconde Guerre mondiale en Europe. Déclaré férié en "
            "France en 1953, ce jour perd son caractère férié en 1959 ; il est "
            "rétabli comme jour férié commémoratif en 1981, sous la présidence de "
            "François Mitterrand."
        ),
        "en": (
            "8 May commemorates the unconditional surrender of Nazi Germany, which "
            "ended the Second World War in Europe. Made a public holiday in France "
            "in 1953, the day lost that status in 1959; it was restored as a "
            "commemorative public holiday in 1981, under President François "
            "Mitterrand."
        ),
        "sources": [
            "https://fr.wikipedia.org/wiki/F%C3%AAtes_et_jours_f%C3%A9ri%C3%A9s_en_France",
        ],
    },
    "ascension": {
        "fr": (
            "Célébrée le quarantième jour à partir de Pâques, donc un jeudi, "
            "l’Ascension marque la dernière rencontre de Jésus avec ses disciples "
            "après sa Résurrection et son élévation au ciel. En France, elle fait "
            "partie des fêtes rendues fériées en 1802, à la suite du Concordat."
        ),
        "en": (
            "Celebrated on the fortieth day from Easter, a Thursday, the Ascension "
            "marks the last meeting of Jesus with his disciples after his "
            "Resurrection and his ascent into heaven. In France it is one of the "
            "feasts made public holidays in 1802, following the Concordat."
        ),
        "sources": [
            "https://fr.wikipedia.org/wiki/Ascension_(f%C3%AAte)",
            "https://fr.wikipedia.org/wiki/F%C3%AAtes_et_jours_f%C3%A9ri%C3%A9s_en_France",
        ],
    },
    "pentecost": {
        "fr": (
            "La Pentecôte, dont le nom vient du grec « cinquantième jour », célèbre "
            "la venue du Saint-Esprit sur les disciples de Jésus, relatée dans les "
            "Actes des Apôtres. Elle puise son origine dans la fête juive de "
            "Chavouot et tombe le septième dimanche après Pâques."
        ),
        "en": (
            "Pentecost, whose name comes from the Greek for “fiftieth day”, "
            "celebrates the coming of the Holy Spirit upon the disciples of Jesus, "
            "as told in the Acts of the Apostles. It has its roots in the Jewish "
            "festival of Shavuot and falls on the seventh Sunday after Easter."
        ),
        "sources": ["https://fr.wikipedia.org/wiki/Pentec%C3%B4te"],
    },
    "pentecost_monday": {
        "fr": (
            "Le lendemain de la Pentecôte, qui célèbre la venue du Saint-Esprit sur "
            "les disciples de Jésus, le lundi de Pentecôte est férié en France "
            "depuis une loi du 8 mars 1886. De 2004 à 2007, il a perdu son caractère "
            "de jour de repos au titre de la journée de solidarité, avant de "
            "redevenir chômé en 2008."
        ),
        "en": (
            "The day after Pentecost, which celebrates the coming of the Holy "
            "Spirit upon the disciples of Jesus, Whit Monday has been a public "
            "holiday in France since a law of 8 March 1886. From 2004 to 2007 it "
            "lost its status as a day of rest to become the day of solidarity with "
            "the elderly and disabled, before becoming a day off again in 2008."
        ),
        "sources": [
            "https://fr.wikipedia.org/wiki/Pentec%C3%B4te",
            "https://fr.wikipedia.org/wiki/F%C3%AAtes_et_jours_f%C3%A9ri%C3%A9s_en_France",
        ],
    },
    "corpus_christi": {
        "fr": (
            "La Fête-Dieu, ou Corpus Christi, célèbre la présence réelle de Jésus "
            "dans l’eucharistie. Née au XIIIe siècle, notamment sous l’impulsion de "
            "sainte Julienne de Cornillon, elle est célébrée le jeudi qui suit la "
            "fête de la Sainte Trinité, soixante jours après Pâques, ou le dimanche "
            "suivant dans certains pays comme la France."
        ),
        "en": (
            "Corpus Christi celebrates the real presence of Jesus in the Eucharist. "
            "It began in the 13th century, notably at the instigation of Saint "
            "Juliana of Cornillon, and is celebrated on the Thursday after Trinity "
            "Sunday, sixty days after Easter, or on the following Sunday in some "
            "countries such as France."
        ),
        "sources": ["https://fr.wikipedia.org/wiki/F%C3%AAte-Dieu"],
    },
    "french_national_day": {
        "fr": (
            "Le 14 juillet est la fête nationale française, instituée par la loi du "
            "6 juillet 1880. Cette loi ne précise pas l’événement commémoré : la "
            "prise de la Bastille du 14 juillet 1789 ou la Fête de la Fédération du "
            "14 juillet 1790, symbole de l’union de la Nation."
        ),
        "en": (
            "14 July is the French national day, established by the law of 6 July "
            "1880. The law does not specify which event is commemorated: the "
            "storming of the Bastille on 14 July 1789 or the Fête de la Fédération "
            "on 14 July 1790, a symbol of national unity."
        ),
        "sources": ["https://fr.wikipedia.org/wiki/F%C3%AAte_nationale_fran%C3%A7aise"],
    },
    "assumption": {
        "fr": (
            "Le 15 août, l’Assomption célèbre, dans la foi catholique, l’élévation "
            "de la Vierge Marie au ciel, avec son corps et son âme. En 1638, "
            "Louis XIII consacre la France à la Vierge et demande une procession "
            "solennelle chaque 15 août. Le dogme de l’Assomption est proclamé par "
            "Pie XII le 1er novembre 1950."
        ),
        "en": (
            "On 15 August, the Assumption celebrates, in Catholic belief, the "
            "Virgin Mary being taken up into heaven, body and soul. In 1638, "
            "Louis XIII consecrated France to the Virgin and requested a solemn "
            "procession every 15 August. The dogma of the Assumption was proclaimed "
            "by Pius XII on 1 November 1950."
        ),
        "sources": ["https://fr.wikipedia.org/wiki/Assomption"],
    },
    "all_saints": {
        "fr": (
            "Le 1er novembre, la Toussaint honore tous les saints, connus et "
            "inconnus. Elle précède d’un jour la commémoration des fidèles défunts. "
            "En France, l’usage est de se rendre ce jour-là dans les cimetières et "
            "de fleurir les tombes, notamment avec des chrysanthèmes depuis le "
            "XIXe siècle."
        ),
        "en": (
            "On 1 November, All Saints’ Day honours all saints, known and unknown. "
            "It comes the day before the commemoration of all the faithful "
            "departed. In France, people traditionally visit cemeteries on this day "
            "and decorate graves with flowers, notably chrysanthemums since the "
            "19th century."
        ),
        "sources": ["https://fr.wikipedia.org/wiki/Toussaint"],
    },
    "all_souls": {
        "fr": (
            "Le 2 novembre, lendemain de la Toussaint, l’Église catholique commémore "
            "tous les fidèles défunts. Cette journée a été instituée en 998 par "
            "Odilon, abbé de Cluny."
        ),
        "en": (
            "On 2 November, the day after All Saints’ Day, the Catholic Church "
            "commemorates all the faithful departed. This day was instituted in 998 "
            "by Odilo, abbot of Cluny."
        ),
        "sources": [
            "https://fr.wikipedia.org/wiki/Comm%C3%A9moration_de_tous_les_fid%C3%A8les_d%C3%A9funts",
        ],
    },
    "armistice_1918": {
        "fr": (
            "Le 11 novembre commémore l’armistice de 1918, signé à 5 h 15 dans la "
            "clairière de Rethondes, qui met fin aux combats de la Première Guerre "
            "mondiale ; le cessez-le-feu prend effet à 11 h. En France, ce jour est "
            "férié depuis la loi du 24 octobre 1922 et rend hommage à tous les morts "
            "pour la France."
        ),
        "en": (
            "11 November commemorates the Armistice of 1918, signed at 5.15 a.m. in "
            "the Rethondes clearing, which ended the fighting of the First World "
            "War; the ceasefire took effect at 11 a.m. In France, the day has been "
            "a public holiday since the law of 24 October 1922."
        ),
        "sources": [
            "https://fr.wikipedia.org/wiki/Armistice_du_11_novembre_1918",
            "https://fr.wikipedia.org/wiki/F%C3%AAtes_et_jours_f%C3%A9ri%C3%A9s_en_France",
        ],
    },
    "immaculate_conception": {
        "fr": (
            "Le 8 décembre, la fête de l’Immaculée Conception célèbre Marie, "
            "préservée du péché originel dès sa conception. Ce dogme a été proclamé "
            "par le pape Pie IX le 8 décembre 1854 dans la constitution apostolique "
            "Ineffabilis Deus."
        ),
        "en": (
            "On 8 December, the feast of the Immaculate Conception celebrates Mary, "
            "preserved from original sin from the moment of her conception. This "
            "dogma was proclaimed by Pope Pius IX on 8 December 1854 in the "
            "apostolic constitution Ineffabilis Deus."
        ),
        "sources": ["https://fr.wikipedia.org/wiki/Immacul%C3%A9e_Conception"],
    },
    "christmas_eve": {
        "fr": (
            "Le 24 décembre, veille de Noël, est souvent l’occasion d’un réveillon, "
            "repas généralement familial, parfois suivi de la messe de minuit."
        ),
        "en": (
            "24 December, Christmas Eve, is often marked by an evening meal, "
            "usually with family, sometimes followed by Midnight Mass."
        ),
        "sources": ["https://fr.wikipedia.org/wiki/R%C3%A9veillon_de_No%C3%ABl"],
    },
    "christmas": {
        "fr": (
            "Le 25 décembre, Noël célèbre la naissance de Jésus-Christ. La date a "
            "été fixée au IVe siècle, en lien avec les fêtes du solstice d’hiver. La "
            "crèche se popularise au XIIIe siècle avec saint François d’Assise, et "
            "le sapin de Noël à partir du XVIe siècle."
        ),
        "en": (
            "On 25 December, Christmas celebrates the birth of Jesus Christ. The "
            "date was set in the 4th century, in connection with the winter "
            "solstice festivals. The nativity scene became popular in the 13th "
            "century with Saint Francis of Assisi, and the Christmas tree from the "
            "16th century."
        ),
        "sources": ["https://fr.wikipedia.org/wiki/No%C3%ABl"],
    },
    "saint_stephen": {
        "fr": (
            "Le 26 décembre est la fête de saint Étienne, l’un des sept diacres "
            "choisis par les apôtres et regardé comme le premier martyr chrétien. En "
            "Alsace-Moselle, ce jour est un jour férié supplémentaire en vertu du "
            "droit local."
        ),
        "en": (
            "26 December is the feast of Saint Stephen, one of the seven deacons "
            "chosen by the apostles and regarded as the first Christian martyr. In "
            "Alsace-Moselle, this day is an additional public holiday under local "
            "law."
        ),
        "sources": [
            "https://fr.wikipedia.org/wiki/%C3%89tienne_(martyr)",
            "https://fr.wikipedia.org/wiki/F%C3%AAtes_et_jours_f%C3%A9ri%C3%A9s_en_France",
            "https://www.service-public.fr/particuliers/vosdroits/F2405",
        ],
    },
    "boxing_day": {
        "fr": (
            "Le 26 décembre, le Boxing Day est férié depuis 1871 dans de nombreux "
            "pays anglophones ; dans le calendrier liturgique, c’est la fête de "
            "saint Étienne, premier martyr chrétien. La tradition y associe la "
            "charité envers les plus démunis ; aujourd’hui, la journée est surtout "
            "connue pour ses soldes."
        ),
        "en": (
            "On 26 December, Boxing Day has been a public holiday since 1871 in "
            "many English-speaking countries; in the liturgical calendar it is the "
            "feast of Saint Stephen, the first Christian martyr. Tradition links it "
            "with charity towards the poor; today it is mostly known for its sales."
        ),
        "sources": ["https://fr.wikipedia.org/wiki/Boxing_Day"],
    },
    "new_years_eve": {
        "fr": (
            "Le 31 décembre, dernier jour de l’année du calendrier grégorien, est le "
            "jour de la Saint-Sylvestre, du nom du pape Sylvestre Ier. On y fête "
            "l’arrivée de la nouvelle année en veillant jusqu’à minuit : c’est le "
            "réveillon de la Saint-Sylvestre."
        ),
        "en": (
            "31 December, the last day of the year in the Gregorian calendar, is "
            "Saint Sylvester’s Day, named after Pope Sylvester I. The arrival of "
            "the new year is celebrated by staying up until midnight."
        ),
        "sources": ["https://fr.wikipedia.org/wiki/R%C3%A9veillon_de_la_Saint-Sylvestre"],
    },
}

for _key, _texts in EXISTING_TRANSLATIONS.items():
    if _key in ANECDOTES:
        ANECDOTES[_key].update(_texts)

# Fériés propres à la France : anecdote réservée au pays FR.
_FR_ONLY = {"victory_1945", "french_national_day"}

# Noms anglais (holidays, langue en_US), normalisés, vers la clé d'anecdote.
_EN_NAMES: dict[str, str] = {
    "new year's day": "new_year",
    "victory day": "victory_1945",
    "national day": "french_national_day",
    "epiphany": "epiphany",
    "good friday": "good_friday",
    "catholic good friday": "good_friday",
    "holy saturday": "holy_saturday",
    "easter sunday": "easter",
    "easter": "easter",
    "catholic easter sunday": "easter",
    "gregorian easter sunday": "easter",
    "easter monday": "easter_monday",
    "catholic easter monday": "easter_monday",
    "maundy thursday": "maundy_thursday",
    "labor day": "labour_day",
    "labour day": "labour_day",
    "international labor day": "labour_day",
    "international labour day": "labour_day",
    "international workers' day": "labour_day",
    "workers' day": "labour_day",
    "may day": "labour_day",
    "ascension day": "ascension",
    "pentecost": "pentecost",
    "pentecost monday": "pentecost_monday",
    "whit monday": "pentecost_monday",
    "corpus christi": "corpus_christi",
    "assumption day": "assumption",
    "assumption of mary day": "assumption",
    "all saints' day": "all_saints",
    "all souls' day": "all_souls",
    "armistice day": "armistice_1918",
    "immaculate conception": "immaculate_conception",
    "feast of the immaculate conception": "immaculate_conception",
    "christmas eve": "christmas_eve",
    "christmas day": "christmas",
    "saint stephen's day": "saint_stephen",
    "st. stephen's day": "saint_stephen",
    "second day of christmas": "saint_stephen",
    "boxing day": "boxing_day",
    "new year's eve": "new_years_eve",
}

# Alias du nom affiché (autres langues), sans accents, utilisés si le nom
# anglais est indisponible.
_LOCAL_NAMES: dict[str, str] = {
    # français
    "jour de l'an": "new_year",
    "nouvel an": "new_year",
    "epiphanie": "epiphany",
    "vendredi saint": "good_friday",
    "samedi saint": "holy_saturday",
    "jeudi saint": "maundy_thursday",
    "paques": "easter",
    "dimanche de paques": "easter",
    "lundi de paques": "easter_monday",
    "fete du travail": "labour_day",
    "fete de la victoire": "victory_1945",
    "victoire 1945": "victory_1945",
    "fete nationale": "french_national_day",
    "armistice": "armistice_1918",
    "armistice 1918": "armistice_1918",
    "ascension": "ascension",
    "pentecote": "pentecost",
    "lundi de pentecote": "pentecost_monday",
    "fete-dieu": "corpus_christi",
    "assomption": "assumption",
    "toussaint": "all_saints",
    "immaculee conception": "immaculate_conception",
    "noel": "christmas",
    "saint-etienne": "saint_stephen",
    "saint etienne": "saint_stephen",
    "reveillon de noel": "christmas_eve",
    # allemand
    "neujahr": "new_year",
    "neujahrstag": "new_year",
    "heilige drei konige": "epiphany",
    "karfreitag": "good_friday",
    "ostermontag": "easter_monday",
    "tag der arbeit": "labour_day",
    "christi himmelfahrt": "ascension",
    "pfingstmontag": "pentecost_monday",
    "fronleichnam": "corpus_christi",
    "maria himmelfahrt": "assumption",
    "mariä himmelfahrt": "assumption",
    "allerheiligen": "all_saints",
    "heiliger abend": "christmas_eve",
    "1. weihnachtstag": "christmas",
    "erster weihnachtstag": "christmas",
    "weihnachtstag": "christmas",
    "2. weihnachtstag": "saint_stephen",
    "zweiter weihnachtstag": "saint_stephen",
    "silvester": "new_years_eve",
    # espagnol
    "ano nuevo": "new_year",
    "viernes santo": "good_friday",
    "jueves santo": "maundy_thursday",
    "fiesta del trabajo": "labour_day",
    "dia del trabajo": "labour_day",
    "asuncion de la virgen": "assumption",
    "todos los santos": "all_saints",
    "inmaculada concepcion": "immaculate_conception",
    "nochebuena": "christmas_eve",
    "navidad": "christmas",
    "nochevieja": "new_years_eve",
    # italien
    "capodanno": "new_year",
    "epifania": "epiphany",
    "lunedi dell'angelo": "easter_monday",
    "pasquetta": "easter_monday",
    "festa del lavoro": "labour_day",
    "ferragosto": "assumption",
    "ognissanti": "all_saints",
    "tutti i santi": "all_saints",
    "immacolata concezione": "immaculate_conception",
    "natale": "christmas",
    "santo stefano": "saint_stephen",
    # néerlandais
    "nieuwjaarsdag": "new_year",
    "goede vrijdag": "good_friday",
    "tweede paasdag": "easter_monday",
    "dag van de arbeid": "labour_day",
    "hemelvaartsdag": "ascension",
    "tweede pinksterdag": "pentecost_monday",
    "eerste kerstdag": "christmas",
    "tweede kerstdag": "saint_stephen",
    # portugais
    "ano novo": "new_year",
    "sexta-feira santa": "good_friday",
    "dia do trabalhador": "labour_day",
    "dia de todos os santos": "all_saints",
    "nossa senhora da conceicao": "immaculate_conception",
}

_SUFFIX_RE = re.compile(
    r"\s*\((?:observed|observé|substitute day|in lieu|estimated)[^)]*\)\s*$",
    re.IGNORECASE,
)


def _normalize(name: str) -> str:
    """Normaliser un nom de férié : minuscules, apostrophes, espaces."""
    text = unicodedata.normalize("NFC", str(name))
    for apostrophe in ("’", "‘", "`", "ʼ"):
        text = text.replace(apostrophe, "'")
    text = text.replace("\u00a0", " ")
    return re.sub(r"\s+", " ", text).strip().casefold()


def _strip_accents(text: str) -> str:
    decomposed = unicodedata.normalize("NFD", text)
    return "".join(ch for ch in decomposed if unicodedata.category(ch) != "Mn")


def _strip_suffix(name: str) -> str:
    previous = None
    while previous != name:
        previous = name
        name = _SUFFIX_RE.sub("", name).strip()
    return name


def _is_latin(text: str) -> bool:
    return all(
        not ch.isalpha() or "LATIN" in unicodedata.name(ch, "") for ch in text
    )


def easter_sunday(year: int) -> date:
    """Dimanche de Pâques grégorien (algorithme de Butcher-Meeus)."""
    a = year % 19
    b, c = divmod(year, 100)
    d, e = divmod(b, 4)
    f = (b + 8) // 25
    g = (b - f + 1) // 3
    h = (19 * a + b - d - g + 15) % 30
    i, k = divmod(c, 4)
    ell = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * ell) // 451
    month, day = divmod(h + ell - 7 * m + 114, 31)
    return date(year, month, day + 1)


def _french_key(day: date) -> str | None:
    """Reconnaître un jour férié français par sa date (toutes langues)."""
    fixed = {
        (1, 1): "new_year",
        (5, 1): "labour_day",
        (5, 8): "victory_1945",
        (7, 14): "french_national_day",
        (8, 15): "assumption",
        (11, 1): "all_saints",
        (11, 11): "armistice_1918",
        (12, 25): "christmas",
        (12, 26): "saint_stephen",
    }
    if (day.month, day.day) in fixed:
        return fixed[(day.month, day.day)]
    easter = easter_sunday(day.year)
    movable = {
        easter - timedelta(days=2): "good_friday",
        easter + timedelta(days=1): "easter_monday",
        easter + timedelta(days=39): "ascension",
        easter + timedelta(days=50): "pentecost_monday",
    }
    return movable.get(day)


def _parts(names: str) -> list[str]:
    return [_strip_suffix(_normalize(part)) for part in str(names).split(";") if part.strip()]


def _keys_from_names(names: str) -> list[str]:
    found: list[str] = []
    for part in _parts(names):
        key = _EN_NAMES.get(part) or _LOCAL_NAMES.get(_strip_accents(part))
        if key and key not in found:
            found.append(key)
    return found


def _french_name_consistent(name: str, key: str) -> bool:
    """Écarter un férié local d'outre-mer qui tomberait à la date d'un férié national."""
    known = _keys_from_names(name)
    if known:
        return key in known
    parts = _parts(name)
    # Nom en thaï ou en ukrainien : la date suffit, sauf s'il est combiné avec
    # un autre férié non reconnu (cas non rencontré dans holidays).
    return all(not _is_latin(part) for part in parts)


def _effective_subdiv(
    country: str, subdiv: str | None, alsace_moselle: bool
) -> str | None:
    if subdiv:
        return subdiv
    if country == "FR" and alsace_moselle:
        try:
            from .const import effective_subdivision

            return effective_subdivision(country, subdiv, alsace_moselle)
        except Exception:  # noqa: BLE001
            return None
    return None


@lru_cache(maxsize=64)
def _english_names(
    country: str, subdiv: str | None, year: int
) -> dict[date, str] | None:
    """Noms anglais des fériés d'une année, ou None si indisponibles."""
    try:
        import holidays

        obj = holidays.country_holidays(country)
        if "en_US" not in (getattr(obj, "supported_languages", ()) or ()):
            return None
        kwargs: dict[str, Any] = {
            "country": country,
            "years": year,
            "language": "en_US",
        }
        if subdiv:
            kwargs["subdiv"] = subdiv
        return {
            holiday_date: str(name)
            for holiday_date, name in holidays.country_holidays(**kwargs).items()
        }
    except Exception as err:  # noqa: BLE001
        _LOGGER.debug("Noms anglais indisponibles pour %s : %s", country, err)
        return None


def _country_key(
    day: date,
    name: str,
    country: str,
    subdiv: str | None,
    alsace_moselle: bool,
) -> str | None:
    """Anecdote propre au pays, reconnue par le nom anglais du férié."""
    candidates = [
        entry_key
        for entry_key, entry in COUNTRY_ANECDOTES.items()
        if country in entry["countries"]
    ]
    if not candidates:
        return None
    english = _english_names(
        country, _effective_subdiv(country, subdiv, alsace_moselle), day.year
    )
    sources = []
    if english and day in english:
        sources.append(english[day])
    sources.append(name)
    for source in sources:
        parts = _parts(source)
        for entry_key in candidates:
            names = COUNTRY_ANECDOTES[entry_key]["names"]
            if any(part in names for part in parts):
                # Le Labor Day nord-américain n'est reconnu qu'en septembre.
                if entry_key == "north_american_labor_day" and day.month != 9:
                    continue
                return entry_key
    return None


def anecdote_key(
    day: date,
    name: str | None,
    *,
    country: str = "FR",
    subdiv: str | None = None,
    alsace_moselle: bool = False,
) -> str | None:
    """Clé de l'anecdote d'un jour férié, ou None s'il n'est pas reconnu."""
    if not name or not isinstance(day, date):
        return None
    country = (country or "FR").upper()
    key: str | None = None
    if country != "FR":
        key = _country_key(day, name, country, subdiv, alsace_moselle)
        if key is not None:
            return key
    if country == "FR":
        key = _french_key(day)
        if key and not _french_name_consistent(name, key):
            key = None
    else:
        english = _english_names(
            country, _effective_subdiv(country, subdiv, alsace_moselle), day.year
        )
        if english and day in english:
            keys = _keys_from_names(english[day])
            key = keys[0] if keys else None
        if key is None:
            keys = _keys_from_names(name)
            key = keys[0] if keys else None
        if key in _FR_ONLY:
            key = None
        # Le « Labor Day » de septembre (États-Unis, Canada…) est une autre fête
        # que la fête internationale du 1er mai.
        if key == "labour_day" and day.month not in (4, 5):
            key = None
        if key == "armistice_1918" and (day.month, day.day) != (11, 11):
            key = None
    if key in ANECDOTES or key in COUNTRY_ANECDOTES:
        return key
    return None


def get_anecdote(
    day: date | None,
    name: str | None,
    *,
    country: str = "FR",
    subdiv: str | None = None,
    alsace_moselle: bool = False,
) -> dict[str, str] | None:
    """Anecdote d'un férié, ``{"fr": ..., "en": ..., ...}``, ou None.

    Les clés présentes sont les langues disponibles parmi
    ``ANECDOTE_LANGUAGES``. ``fr`` et ``en`` sont toujours présentes.
    """
    if day is None or not name:
        return None
    try:
        key = anecdote_key(
            day,
            name,
            country=country,
            subdiv=subdiv,
            alsace_moselle=alsace_moselle,
        )
    except Exception as err:  # noqa: BLE001
        _LOGGER.debug("Anecdote indisponible pour %s (%s) : %s", name, day, err)
        return None
    if key is None:
        return None
    entry = ANECDOTES.get(key) or COUNTRY_ANECDOTES[key]
    return {
        lang: entry[lang]
        for lang in ANECDOTE_LANGUAGES
        if isinstance(entry.get(lang), str)
    }


def anecdote_settings(settings: dict[str, Any]) -> dict[str, Any]:
    """Extraire de holiday_settings_from_entry les réglages utiles aux anecdotes."""
    return {
        "country": settings.get("country") or "FR",
        "subdiv": settings.get("subdiv"),
        "alsace_moselle": bool(settings.get("alsace_moselle", False)),
    }


def normalize_language(language: str | None) -> str | None:
    """Ramener une langue Home Assistant (``de-DE``, ``pt-BR``…) à fr/en/de/es/it/nl/pt."""
    if not language:
        return None
    primary = str(language).replace("-", "_").split("_")[0].lower()
    return primary if primary in ANECDOTE_LANGUAGES else None


def localize_anecdote(
    anecdote: dict[str, str] | None, language: str | None
) -> str | None:
    """Texte de l'anecdote dans la langue demandée, sinon en anglais, sinon en français."""
    if not anecdote:
        return None
    lang = normalize_language(language)
    if lang and anecdote.get(lang):
        return anecdote[lang]
    return anecdote.get("en") or anecdote.get("fr")


def country_language(country: str | None, fallback: str | None = None) -> str:
    """Langue d'un pays si elle fait partie des 7 langues, sinon fr ou en."""
    code = (country or "").upper()
    if code in COUNTRY_LANGUAGES:
        return COUNTRY_LANGUAGES[code]
    return "en" if normalize_language(fallback) == "en" else "fr"


def country_flag(country: str | None) -> str:
    """Drapeau emoji d'un code pays ISO (ex. BE -> 🇧🇪)."""
    code = (country or "").upper()
    if len(code) != 2 or not code.isalpha():
        return ""
    return "".join(chr(0x1F1E6 + ord(ch) - ord("A")) for ch in code)
