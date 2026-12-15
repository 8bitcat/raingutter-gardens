// «Fler spel från 8bitcat»: alla våra andra appar som är ute i App Store (ikonerna ligger i img/more/, så rutan
// fungerar utan nät). Länken har kampanjkod, så att App Store Connect visar hur många som kom härifrån.
// Den här listan är bara RESERV utan nät: rutan läser https://appar.8bitcat.io/flerspel via flerspel8.hamta (js/flerspel8.js,
// kopierad oförändrad från appar-8bitcat/klient), som visar alla våra spel som är ute, utan Raingutter själv.
export const MORE = [
  { id: '6818844405', en: 'Pixelcity', sv: 'Pixelcity' },
  { id: '6839119728', en: 'Smartphone Empire', sv: 'Smartphone Empire' },
  { id: '6844266864', en: 'Add & Conquer', sv: 'Add & Conquer' },
  { id: '6843474604', en: 'Moon Dust Inc', sv: 'Moon Dust Inc' },
  { id: '6845551031', en: 'Survive the Sea', sv: 'Survive the Sea' },
  { id: '6843512242', en: 'Last Fire: Survive the Night', sv: 'Last Fire: Survive the Night' },
  { id: '6840295031', en: 'Imperium: Laws & Nations', sv: 'Imperium: Laws & Nations' },
  { id: '6845627013', en: 'Kurvkungen', sv: 'Kurvkungen' },
  { id: '6843678986', en: '2011 Jupiter Incident Lite', sv: '2011 Jupiter Incident Lite' },
  { id: '6841989640', en: 'Momiji: Learn Japanese', sv: 'Momiji: Lär dig japanska' },
  { id: '6840662887', en: 'Strength Stretching', sv: 'Strength Stretching' },
  { id: '6821125548', en: 'Pixelskolan', sv: 'Pixelskolan', only: 'sv' },
  { id: '6842198520', en: 'Elprisprognos', sv: 'Elprisprognos', only: 'sv' },
];
export const moreUrl = (id) => `https://apps.apple.com/app/id${id}?pt=129555837&ct=raingutter-flerspel&mt=8`;
export const BUNDLE = 'io.eightbitcat.raingutter';
// reservlistan i flerspel8-formatet ({ id, bundle, namn, ikon, url }); ikonen är då appens egen bild i img/more/
export const reserv = (lang) => MORE.filter((m) => !m.only || m.only === lang).map((m) => ({ id: m.id, bundle: '', namn: m[lang] || m.en, ikon: null, url: moreUrl(m.id) }));
