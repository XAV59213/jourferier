/* Carte Lovelace native « Jours fériés » — intégration jourferier */
const CARD_TAG = "jour-ferie-card";
const DEFAULT_TITLE = "Jours fériés 🎉";
const NO_HOLIDAY = ["aucun", "none", "unknown", "unavailable", ""];

class JourFerieCard extends HTMLElement {
  static getConfigForm() {
    return {
      schema: [
        { name: "entity", required: true, selector: { entity: { filter: { domain: "sensor" } } } },
        { name: "title", selector: { text: {} } },
        { name: "language", selector: { select: { options: ["auto", "fr", "en", "de", "es", "it", "nl", "pt"] } } },
        { name: "show_anecdote", selector: { boolean: {} } },
      ],
      computeLabel: (s) => ({
        entity: "Capteur jour férié",
        title: "Titre",
        language: "Langue des anecdotes",
        show_anecdote: "Afficher les anecdotes",
      }[s.name] || s.name),
    };
  }

  static _lang(config, hass) {
    const supported = ["fr", "en", "de", "es", "it", "nl", "pt"];
    let lang = config.language || "fr";
    if (lang === "auto") {
      lang = (hass && hass.language) || (hass && hass.locale && hass.locale.language) || "fr";
    }
    lang = String(lang).replace("-", "_").split("_")[0].toLowerCase();
    return supported.includes(lang) ? lang : "en";
  }

  static _pick(translations, lang, fr, en) {
    if (translations && typeof translations === "object") {
      if (translations[lang]) return translations[lang];
      if (translations.en) return translations.en;
      if (translations.fr) return translations.fr;
    }
    if (lang === "fr") return fr;
    return en || fr;
  }

  static _anecdote(label, text) {
    return `<p class="anec">✨ <b>${label} :</b> ${JourFerieCard._esc(text)}</p>`;
  }

  static getStubConfig(hass) {
    const ent = hass && hass.states["sensor.jour_ferie"] ? "sensor.jour_ferie"
      : Object.keys((hass && hass.states) || {}).find((e) => e.startsWith("sensor.jour_ferie")) || "sensor.jour_ferie";
    return { entity: ent, title: DEFAULT_TITLE };
  }

  setConfig(config) {
    if (!config || !config.entity) throw new Error("Indique une entité (ex. sensor.jour_ferie)");
    this._config = { title: DEFAULT_TITLE, language: "fr", show_anecdote: true, ...config };
    if (this._config.show_anecdote === undefined || this._config.show_anecdote === null) {
      this._config.show_anecdote = true;
    }
    if (!this.shadowRoot) this.attachShadow({ mode: "open" });
    this._render();
  }

  set hass(hass) {
    const st = hass.states[this._config.entity];
    const key = st ? st.last_updated + st.state : "none";
    this._hass = hass;
    if (key === this._key) return;
    this._key = key;
    this._render();
  }

  getCardSize() { return 2; }

  static _esc(v) {
    return String(v ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  }

  _render() {
    if (!this.shadowRoot || !this._config) return;
    const esc = JourFerieCard._esc;
    const st = this._hass ? this._hass.states[this._config.entity] : undefined;
    let body;
    if (!st) {
      body = `<p class="warn">Entité introuvable : ${esc(this._config.entity)}</p>`;
    } else {
      const a = st.attributes || {};
      const name = a.holiday_name || st.state;
      const today = NO_HOLIDAY.includes(String(name).toLowerCase())
        ? "Aujourd'hui, pas de jour férié."
        : `Aujourd'hui, c'est <b>${esc(name)}</b>.`;
      const lang = JourFerieCard._lang(this._config, this._hass);
      const labels = {
        fr: ["Le saviez-vous ?", "À propos du prochain jour férié"],
        en: ["Did you know?", "About the next holiday"],
        de: ["Schon gewusst?", "Zum nächsten Feiertag"],
        es: ["¿Sabías que?", "Sobre el próximo festivo"],
        it: ["Lo sapevi?", "Sul prossimo giorno festivo"],
        nl: ["Wist je dat?", "Over de volgende feestdag"],
        pt: ["Sabia que?", "Sobre o próximo feriado"],
      }[lang];
      const showAnec = this._config.show_anecdote !== false;
      const isHoliday = !NO_HOLIDAY.includes(String(name).toLowerCase());
      let todayAnec = "";
      const ta = JourFerieCard._pick(a.anecdote_translations, lang, a.anecdote, a.anecdote_en);
      if (showAnec && isHoliday && ta) {
        todayAnec = JourFerieCard._anecdote(labels[0], ta);
      }
      let next = "";
      const n = Number(a.days_until);
      if (a.next_holiday && a.days_until !== undefined && a.days_until !== null && !Number.isNaN(n)) {
        next = `<p>Le prochain jour férié est <b>${esc(a.next_holiday)}</b> dans <b>${n} ${Math.abs(n) <= 1 ? "jour" : "jours"}</b>.</p>`;
        const na = JourFerieCard._pick(a.next_holiday_anecdote_translations, lang, a.next_holiday_anecdote, a.next_holiday_anecdote_en);
        if (showAnec && na) {
          next += JourFerieCard._anecdote(labels[1], na);
        }
      }
      body = `<p>${today}</p>${todayAnec}${next}`;
    }
    const title = this._config.title ? `<div class="title">${esc(this._config.title)}</div>` : "";
    this.shadowRoot.innerHTML = `
      <style>
        ha-card { padding: 16px; }
        .title { font-size: 1.3em; font-weight: 500; margin-bottom: 8px; color: var(--primary-text-color); }
        p { margin: 4px 0; color: var(--primary-text-color); line-height: 1.5; }
        .warn { color: var(--error-color); }
        .anec { background: var(--secondary-background-color); border-left: 3px solid var(--primary-color); padding: 8px 10px; border-radius: 6px; margin: 6px 0 10px; font-size: 0.95em; }
      </style>
      <ha-card>${title}${body}</ha-card>`;
  }
}

if (!customElements.get(CARD_TAG)) customElements.define(CARD_TAG, JourFerieCard);
window.customCards = window.customCards || [];
if (!window.customCards.some((c) => c.type === CARD_TAG)) {
  window.customCards.push({
    type: CARD_TAG,
    name: "Jours fériés",
    description: "Affiche le jour férié du jour, le prochain jour férié et leurs anecdotes (intégration Jour Férié).",
    preview: true,
    documentationURL: "https://github.com/XAV59213/jourferier",
  });
}
