const root = document.documentElement;
const buttons = document.querySelectorAll('[data-lang-toggle]');
function setLang(lang) {
  root.lang = lang;
  buttons.forEach(b => { b.textContent = lang === 'es' ? 'English' : 'Español'; b.setAttribute('aria-label', lang === 'es' ? 'Switch to English' : 'Cambiar a español'); });
  try { localStorage.setItem('lang', lang); } catch (e) {}
}
let saved = null;
try { saved = localStorage.getItem('lang'); } catch (e) {}
setLang(saved === 'es' ? 'es' : 'en');
buttons.forEach(b => b.addEventListener('click', () => setLang(root.lang === 'es' ? 'en' : 'es')));
