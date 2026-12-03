import i18n from 'i18next';
import { initReactI18next } from 'react-i18next';
import en from './locales/en/common.json';
import te from './locales/te/common.json';
const saved = localStorage.getItem('agrisense-language') || 'en';
i18n.use(initReactI18next).init({resources:{en:{translation:en},te:{translation:te}},lng:saved,fallbackLng:'en',interpolation:{escapeValue:false}});
export default i18n;
