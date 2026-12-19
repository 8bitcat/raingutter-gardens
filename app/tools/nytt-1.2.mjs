// Byter «What's New» i app/appstore-*.md till texten för 1.2 (19 dec 2026). Namnen på kvarteren, Veckans storm och
// Wrens garderob är desamma som i spelets ordlistor (js/i18n-*.js). Kör: node app/tools/nytt-1.2.mjs
import fs from 'fs';
import path from 'path';
import { fileURLToPath } from 'url';
const APP = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const T = {
  'appstore-en.md': `Raingutter Gardens is now Let It Rain. Same cozy rain puzzles, new name.

Three new districts: the Pump House, where pumps lift the water up a pipe, the Frost Quarter, where stoves melt the ice, and Steam Hill, where boilers turn the rain into steam.

Storm of the Week: one tough roof every week, with its own Game Center leaderboard.

Build your own roof and send the code to a friend.

Wren's Wardrobe: three new raincoats with matching boots. The neighbors now place orders from your greenhouse, and the town blooms with every roof you save.`,
  'appstore.md': `Raingutter Gardens heter nu Let It Rain. Samma mysiga regnpussel, nytt namn.

Tre nya kvarter: Pumphuset, där pumpar lyfter vattnet genom ett rör, Frostkvarteret, där kaminer smälter isen, och Ångbacken, där pannor gör regnet till ånga.

Veckans storm: ett svårt tak varje vecka, med en egen topplista i Game Center.

Bygg ditt eget tak och skicka koden till en vän.

Wrens garderob: tre nya regnrockar med stövlar som passar. Grannarna beställer nu från ditt växthus, och staden blommar för varje tak du räddar.`,
  'appstore-da.md': `Raingutter Gardens hedder nu Let It Rain. De samme hyggelige regnpuslespil, nyt navn.

Tre nye kvarterer: Pumpehuset, hvor pumper løfter vandet op gennem et rør, Frostkvarteret, hvor brændeovne smelter isen, og Dampbakken, hvor kedler gør regnen til damp.

Ugens storm: et svært tag hver uge med sin egen rangliste i Game Center.

Byg dit eget tag, og send koden til en ven.

Wrens garderobe: tre nye regnfrakker med matchende gummistøvler. Naboerne bestiller nu fra dit drivhus, og byen blomstrer for hvert tag, du redder.`,
  'appstore-de-DE.md': `Raingutter Gardens heißt jetzt Let It Rain. Dieselben gemütlichen Regenrätsel, neuer Name.

Drei neue Viertel: das Pumpenhaus, wo Pumpen das Wasser durch ein Rohr nach oben heben, das Frostviertel, wo Öfen das Eis schmelzen, und der Dampfhügel, wo Kessel den Regen in Dampf verwandeln.

Sturm der Woche: jede Woche ein schweres Dach mit eigener Bestenliste in Game Center.

Baue dein eigenes Dach und schicke den Code an einen Freund.

Wrens Kleiderschrank: drei neue Regenmäntel mit passenden Stiefeln. Die Nachbarn bestellen jetzt aus deinem Gewächshaus, und die Stadt erblüht mit jedem Dach, das du rettest.`,
  'appstore-es-ES.md': `Raingutter Gardens ahora se llama Let It Rain. Los mismos puzles de lluvia acogedores, con nuevo nombre.

Tres barrios nuevos: la Casa de bombas, donde las bombas suben el agua por una tubería; el Barrio Escarcha, donde las estufas derriten el hielo, y la Colina del Vapor, donde las calderas convierten la lluvia en vapor.

Tormenta de la semana: un tejado difícil cada semana, con su propia clasificación en Game Center.

Construye tu propio tejado y envía el código a un amigo.

Armario de Wren: tres impermeables nuevos con botas a juego. Los vecinos ahora hacen pedidos a tu invernadero, y la ciudad florece con cada tejado que salvas.`,
  'appstore-fr-FR.md': `Raingutter Gardens s'appelle désormais Let It Rain. Les mêmes puzzles de pluie douillets, un nouveau nom.

Trois nouveaux quartiers : la Maison des pompes, où des pompes font monter l'eau dans un tuyau, le Quartier du Givre, où des poêles font fondre la glace, et la Colline à Vapeur, où des chaudières changent la pluie en vapeur.

Orage de la semaine : un toit difficile chaque semaine, avec son propre classement Game Center.

Construis ton propre toit et envoie le code à un ami.

Garde-robe de Wren : trois nouveaux imperméables avec des bottes assorties. Les voisins passent maintenant commande à ta serre, et la ville fleurit à chaque toit que tu sauves.`,
  'appstore-id.md': `Raingutter Gardens kini bernama Let It Rain. Teka-teki hujan yang sama santainya, dengan nama baru.

Tiga kampung baru: Rumah Pompa, tempat pompa mengangkat air lewat pipa, Kampung Embun Beku, tempat tungku mencairkan es, dan Bukit Uap, tempat ketel mengubah hujan menjadi uap.

Badai Minggu Ini: satu atap sulit setiap minggu, dengan papan peringkat sendiri di Game Center.

Bangun atapmu sendiri dan kirim kodenya ke teman.

Lemari Wren: tiga jas hujan baru dengan sepatu bot yang serasi. Para tetangga kini memesan dari rumah kacamu, dan kota bermekaran di setiap atap yang kamu selamatkan.`,
  'appstore-it.md': `Raingutter Gardens ora si chiama Let It Rain. Gli stessi rilassanti puzzle di pioggia, con un nuovo nome.

Tre nuovi quartieri: la Casa delle pompe, dove le pompe sollevano l'acqua lungo un tubo, il Quartiere del Gelo, dove le stufe sciolgono il ghiaccio, e la Collina del Vapore, dove le caldaie trasformano la pioggia in vapore.

Tempesta della settimana: un tetto difficile ogni settimana, con la sua classifica in Game Center.

Costruisci il tuo tetto e invia il codice a un amico.

Guardaroba di Wren: tre nuovi impermeabili con stivali abbinati. Ora i vicini ordinano dalla tua serra, e la città fiorisce a ogni tetto che salvi.`,
  'appstore-no.md': `Raingutter Gardens heter nå Let It Rain. De samme koselige regnpuslespillene, nytt navn.

Tre nye kvartaler: Pumpehuset, der pumper løfter vannet opp gjennom et rør, Frostkvartalet, der ovner smelter isen, og Dampbakken, der kjeler gjør regnet til damp.

Ukens storm: ett vanskelig tak hver uke, med egen toppliste i Game Center.

Bygg ditt eget tak og send koden til en venn.

Wrens garderobe: tre nye regnfrakker med støvler som passer. Naboene bestiller nå fra drivhuset ditt, og byen blomstrer for hvert tak du redder.`,
  'appstore-nl-NL.md': `Raingutter Gardens heet nu Let It Rain. Dezelfde gezellige regenpuzzels, nieuwe naam.

Drie nieuwe wijken: het Pomphuis, waar pompen het water door een buis omhoog brengen, de Vorstwijk, waar kachels het ijs laten smelten, en de Stoomheuvel, waar ketels de regen in stoom veranderen.

Storm van de week: elke week één lastig dak, met een eigen ranglijst in Game Center.

Bouw je eigen dak en stuur de code naar een vriend.

Wrens kledingkast: drie nieuwe regenjassen met bijpassende laarzen. De buren bestellen nu bij je kas, en de stad bloeit op met elk dak dat je redt.`,
  'appstore-pl.md': `Raingutter Gardens nazywa się teraz Let It Rain. Te same przytulne deszczowe łamigłówki, nowa nazwa.

Trzy nowe dzielnice: Pompownia, gdzie pompy podnoszą wodę rurą, Mroźna Dzielnica, gdzie piecyki topią lód, i Parowe Wzgórze, gdzie kotły zamieniają deszcz w parę.

Burza tygodnia: co tydzień jeden trudny dach z własnym rankingiem w Game Center.

Zbuduj własny dach i wyślij kod znajomemu.

Szafa Wren: trzy nowe płaszcze przeciwdeszczowe z pasującymi kaloszami. Sąsiedzi zamawiają teraz z twojej szklarni, a miasto rozkwita z każdym uratowanym dachem.`,
  'appstore-pt-BR.md': `Raingutter Gardens agora se chama Let It Rain. Os mesmos quebra-cabeças aconchegantes de chuva, com nome novo.

Três bairros novos: a Casa das Bombas, onde bombas levam a água por um cano, o Bairro da Geada, onde fogareiros derretem o gelo, e a Colina do Vapor, onde caldeiras transformam a chuva em vapor.

Tempestade da semana: um telhado difícil toda semana, com seu próprio ranking no Game Center.

Construa seu próprio telhado e envie o código para um amigo.

Guarda-roupa da Wren: três capas de chuva novas com botas combinando. Os vizinhos agora fazem pedidos à sua estufa, e a cidade floresce a cada telhado que você salva.`,
  'appstore-tr.md': `Raingutter Gardens artık Let It Rain adını taşıyor. Aynı rahatlatıcı yağmur bulmacaları, yeni bir isim.

Üç yeni mahalle: pompaların suyu bir borudan yukarı taşıdığı Pompa Evi, sobaların buzu erittiği Ayaz Mahallesi ve kazanların yağmuru buhara çevirdiği Buhar Tepesi.

Haftanın Fırtınası: her hafta zor bir çatı ve Game Center'da kendi sıralaması.

Kendi çatını yap ve kodunu bir arkadaşına gönder.

Wren'in Gardırobu: uyumlu çizmeleriyle üç yeni yağmurluk. Komşular artık seranından sipariş veriyor ve kurtardığın her çatıyla şehir çiçek açıyor.`,
  'appstore-vi.md': `Raingutter Gardens nay đổi tên thành Let It Rain. Vẫn là những câu đố mưa ấm cúng, với tên mới.

Ba khu phố mới: Nhà bơm, nơi máy bơm đưa nước lên qua ống, Khu Sương Giá, nơi lò sưởi làm tan băng, và Đồi Hơi Nước, nơi nồi hơi biến mưa thành hơi nước.

Bão của tuần: mỗi tuần một mái nhà khó, với bảng xếp hạng riêng trong Game Center.

Tự xây mái nhà của bạn và gửi mã cho bạn bè.

Tủ đồ của Wren: ba chiếc áo mưa mới cùng đôi ủng hợp màu. Hàng xóm giờ đặt hàng từ nhà kính của bạn, và thành phố nở hoa với mỗi mái nhà bạn cứu.`,
  'appstore-ar-SA.md': `أصبح اسم Raingutter Gardens الآن Let It Rain. ألغاز المطر المريحة نفسها، باسم جديد.

ثلاثة أحياء جديدة: بيت المضخات، حيث ترفع المضخات الماء عبر أنبوب، وحي الصقيع، حيث تذيب المدافئ الجليد، وتل البخار، حيث تحوّل الغلايات المطر إلى بخار.

عاصفة الأسبوع: سطح صعب كل أسبوع، مع لوحة صدارة خاصة به في Game Center.

ابنِ سطحك الخاص وأرسل الرمز إلى صديق.

خزانة رين: ثلاثة معاطف مطر جديدة مع أحذية مطابقة. يطلب الجيران الآن من دفيئتك، وتزهر المدينة مع كل سطح تنقذه.`,
};
for (const [fil, text] of Object.entries(T)) {
  const p = path.join(APP, fil);
  const md = fs.readFileSync(p, 'utf8');
  const nl = md.includes('\r\n') ? '\r\n' : '\n';
  const re = /(\*\*What's New\*\*[^\n]*\r?\n```\r?\n)[\s\S]*?(\r?\n```)/;
  if (!re.test(md)) throw new Error(`hittar inte What's New i ${fil}`);
  if (text.length > 4000) throw new Error(`${fil} för lång`);
  fs.writeFileSync(p, md.replace(re, (_, a, b) => a + text.replace(/\n/g, nl) + b));
  console.log(`✓ ${fil} (${text.length} tecken)`);
}
