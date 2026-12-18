/* Local storefront translations. No network requests or customer data processing. */
(() => {
'use strict';
const languages = {en:'English',fr:'Français',es:'Español',pt:'Português',zh:'简体中文',hi:'हिन्दी',pa:'ਪੰਜਾਬੀ',ar:'العربية',ur:'اردو',bn:'বাংলা',tl:'Filipino',de:'Deutsch',it:'Italiano'};
const codes=Object.keys(languages).slice(1);
const rows=`Credit or debit card after confirmation|Carte de crédit ou débit après confirmation|Tarjeta de crédito o débito tras confirmación|Cartão de crédito ou débito após confirmação|确认后使用信用卡或借记卡|पुष्टि के बाद क्रेडिट या डेबिट कार्ड|ਪੁਸ਼ਟੀ ਤੋਂ ਬਾਅਦ ਕ੍ਰੈਡਿਟ ਜਾਂ ਡੈਬਿਟ ਕਾਰਡ|بطاقة ائتمان أو خصم بعد التأكيد|تصدیق کے بعد کریڈٹ یا ڈیبٹ کارڈ|নিশ্চিতকরণের পরে ক্রেডিট বা ডেবিট কার্ড|Credit o debit card pagkatapos makumpirma|Kredit- oder Debitkarte nach Bestätigung|Carta di credito o debito dopo conferma
Pay securely with Stripe|Payer en toute sécurité avec Stripe|Pagar de forma segura con Stripe|Pagar com segurança com Stripe|通过 Stripe 安全付款|Stripe से सुरक्षित भुगतान करें|Stripe ਨਾਲ ਸੁਰੱਖਿਅਤ ਭੁਗਤਾਨ ਕਰੋ|ادفع بأمان عبر Stripe|Stripe سے محفوظ ادائیگی کریں|Stripe দিয়ে নিরাপদে পেমেন্ট করুন|Magbayad nang ligtas gamit ang Stripe|Sicher mit Stripe bezahlen|Paga in sicurezza con Stripe
Add to cart|Ajouter au panier|Añadir al carrito|Adicionar ao carrinho|加入购物车|कार्ट में जोड़ें|ਕਾਰਟ ਵਿੱਚ ਪਾਓ|أضف إلى السلة|کارٹ میں شامل کریں|কার্টে যোগ করুন|Idagdag sa cart|In den Warenkorb|Aggiungi al carrello
Add selected size to cart|Ajouter la taille choisie au panier|Añadir tamaño elegido al carrito|Adicionar tamanho escolhido ao carrinho|将所选尺寸加入购物车|चुना आकार कार्ट में जोड़ें|ਚੁਣਿਆ ਆਕਾਰ ਕਾਰਟ ਵਿੱਚ ਪਾਓ|أضف المقاس المحدد إلى السلة|منتخب سائز کارٹ میں شامل کریں|নির্বাচিত আকার কার্টে যোগ করুন|Idagdag ang napiling laki sa cart|Gewählte Größe in den Warenkorb|Aggiungi la misura scelta al carrello
Add complete trio to cart|Ajouter le trio complet au panier|Añadir el trío completo al carrito|Adicionar trio completo ao carrinho|将三件套加入购物车|पूरा तीन का सेट कार्ट में जोड़ें|ਪੂਰਾ ਤਿੰਨ ਦਾ ਸੈੱਟ ਕਾਰਟ ਵਿੱਚ ਪਾਓ|أضف الطقم الثلاثي إلى السلة|تینوں کا سیٹ کارٹ میں شامل کریں|তিনটির সেট কার্টে যোগ করুন|Idagdag ang tatlong piraso sa cart|Komplettes Dreierset in den Warenkorb|Aggiungi il trio completo al carrello
Add complete Royal Arch to cart|Ajouter l’arche royale complète au panier|Añadir el arco real completo al carrito|Adicionar arco real completo ao carrinho|将完整皇家拱门加入购物车|पूरा रॉयल आर्च कार्ट में जोड़ें|ਪੂਰਾ ਰਾਇਲ ਆਰਚ ਕਾਰਟ ਵਿੱਚ ਪਾਓ|أضف القوس الملكي الكامل إلى السلة|مکمل رائل آرچ کارٹ میں شامل کریں|সম্পূর্ণ রয়্যাল আর্চ কার্টে যোগ করুন|Idagdag ang buong Royal Arch sa cart|Kompletten Royal Arch in den Warenkorb|Aggiungi l’arco reale completo al carrello
Add rainbow arch to cart|Ajouter l’arche arc-en-ciel au panier|Añadir arco iris al carrito|Adicionar arco-íris ao carrinho|将彩虹拱门加入购物车|रेनबो आर्च कार्ट में जोड़ें|ਰੇਨਬੋ ਆਰਚ ਕਾਰਟ ਵਿੱਚ ਪਾਓ|أضف قوس قزح إلى السلة|رینبو آرچ کارٹ میں شامل کریں|রেইনবো আর্চ কার্টে যোগ করুন|Idagdag ang rainbow arch sa cart|Regenbogenbogen in den Warenkorb|Aggiungi arco arcobaleno al carrello
Add package to cart|Ajouter le forfait au panier|Añadir paquete al carrito|Adicionar pacote ao carrinho|将套餐加入购物车|पैकेज कार्ट में जोड़ें|ਪੈਕੇਜ ਕਾਰਟ ਵਿੱਚ ਪਾਓ|أضف الباقة إلى السلة|پیکیج کارٹ میں شامل کریں|প্যাকেজ কার্টে যোগ করুন|Idagdag ang package sa cart|Paket in den Warenkorb|Aggiungi pacchetto al carrello
Added to cart|Ajouté au panier|Añadido al carrito|Adicionado ao carrinho|已加入购物车|कार्ट में जोड़ा गया|ਕਾਰਟ ਵਿੱਚ ਪਾਇਆ|تمت الإضافة إلى السلة|کارٹ میں شامل ہوگیا|কার্টে যোগ হয়েছে|Naidagdag sa cart|Im Warenkorb|Aggiunto al carrello
Order type|Type de commande|Tipo de pedido|Tipo de pedido|订单类型|ऑर्डर प्रकार|ਆਰਡਰ ਦੀ ਕਿਸਮ|نوع الطلب|آرڈر کی قسم|অর্ডারের ধরন|Uri ng order|Bestellart|Tipo di ordine
Checkout|Paiement et commande|Finalizar pedido|Finalizar pedido|结账|चेकआउट|ਚੈੱਕਆਉਟ|إتمام الطلب|چیک آؤٹ|চেকআউট|Checkout|Zur Kasse|Cassa
Proceed to checkout|Passer à la commande|Ir al pago|Ir para finalizar pedido|前往结账|चेकआउट पर जाएँ|ਚੈੱਕਆਉਟ ਤੇ ਜਾਓ|انتقل لإتمام الطلب|چیک آؤٹ پر جائیں|চেকআউটে যান|Magpatuloy sa checkout|Zur Kasse gehen|Procedi alla cassa
Place order|Passer la commande|Realizar pedido|Fazer pedido|下单|ऑर्डर दें|ਆਰਡਰ ਕਰੋ|إرسال الطلب|آرڈر دیں|অর্ডার করুন|Mag-order|Bestellung aufgeben|Effettua ordine
Equipment subtotal|Sous-total du matériel|Subtotal del equipo|Subtotal do equipamento|设备小计|उपकरण उप-योग|ਸਾਜ਼ੋ-ਸਾਮਾਨ ਦਾ ਉਪ-ਜੋੜ|المجموع الفرعي للمعدات|سامان کا ذیلی مجموعہ|সরঞ্জামের উপমোট|Subtotal ng kagamitan|Zwischensumme der Ausstattung|Subtotale attrezzatura
Delivery|Livraison|Entrega|Entrega|配送|डिलीवरी|ਡਿਲਿਵਰੀ|التوصيل|ڈیلیوری|ডেলিভারি|Paghahatid|Lieferung|Consegna
Order submitted|Commande envoyée|Pedido enviado|Pedido enviado|订单已提交|ऑर्डर भेजा गया|ਆਰਡਰ ਭੇਜਿਆ|تم إرسال الطلب|آرڈر بھیج دیا گیا|অর্ডার পাঠানো হয়েছে|Naipadala ang order|Bestellung gesendet|Ordine inviato
Order and rental information|Informations de commande et location|Información de pedidos y alquiler|Informações de pedidos e aluguel|订单和租赁信息|ऑर्डर और किराये की जानकारी|ਆਰਡਰ ਅਤੇ ਕਿਰਾਏ ਦੀ ਜਾਣਕਾਰੀ|معلومات الطلب والتأجير|آرڈر اور کرائے کی معلومات|অর্ডার ও ভাড়ার তথ্য|Impormasyon sa order at rental|Bestell- und Mietinformationen|Informazioni su ordini e noleggio
Home|Accueil|Inicio|Início|首页|होम|ਮੁੱਖ ਪੰਨਾ|الرئيسية|ہوم|হোম|Home|Startseite|Home
Shop|Boutique|Tienda|Loja|商店|दुकान|ਦੁਕਾਨ|المتجر|دکان|দোকান|Mamili|Shop|Negozio
Gallery|Galerie|Galería|Galeria|作品展示|गैलरी|ਗੈਲਰੀ|المعرض|گیلری|গ্যালারি|Galeriya|Galerie|Galleria
Cart|Panier|Carrito|Carrinho|购物车|कार्ट|ਕਾਰਟ|السلة|کارٹ|কার্ট|Cart|Warenkorb|Carrello
Account|Compte|Cuenta|Conta|账户|खाता|ਖਾਤਾ|الحساب|اکاؤنٹ|অ্যাকাউন্ট|Account|Konto|Account
Buy|Acheter|Comprar|Comprar|购买|खरीदें|ਖਰੀਦੋ|شراء|خریدیں|কিনুন|Bilhin|Kaufen|Acquista
Rent|Louer|Alquilar|Alugar|租赁|किराए पर लें|ਕਿਰਾਏ ਤੇ ਲਓ|استئجار|کرایہ پر لیں|ভাড়া নিন|Arkilahin|Mieten|Noleggia
Rent per day|Location par jour|Alquiler por día|Aluguel por dia|按天租赁|प्रतिदिन किराया|ਰੋਜ਼ਾਨਾ ਕਿਰਾਇਆ|إيجار يومي|روزانہ کرایہ|দৈনিক ভাড়া|Arkilahin kada araw|Miete pro Tag|Noleggio al giorno
Purchase|Achat|Compra|Compra|购买|खरीद|ਖਰੀਦ|شراء|خریداری|ক্রয়|Pagbili|Kauf|Acquisto
Rental|Location|Alquiler|Aluguel|租赁|किराया|ਕਿਰਾਇਆ|إيجار|کرایہ|ভাড়া|Pag-upa|Miete|Noleggio
Purchase only|Achat uniquement|Solo compra|Somente compra|仅供购买|केवल खरीद|ਸਿਰਫ਼ ਖਰੀਦ|للشراء فقط|صرف خریداری|শুধু ক্রয়|Bilhin lamang|Nur Kauf|Solo acquisto
/day|/jour|/día|/dia|/天|/दिन|/ਦਿਨ|/يوم|/دن|/দিন|/araw|/Tag|/giorno
Shop equipment|Acheter ou louer du matériel|Comprar o alquilar equipos|Comprar ou alugar equipamentos|选购或租赁设备|उपकरण खरीदें या किराए पर लें|ਸਾਮਾਨ ਖਰੀਦੋ ਜਾਂ ਕਿਰਾਏ ਤੇ ਲਓ|تسوق معدات المناسبات|سامان خریدیں یا کرایہ پر لیں|সরঞ্জাম কিনুন বা ভাড়া নিন|Mamili ng kagamitan|Veranstaltungsausstattung|Attrezzature per eventi
Shop to buy|Acheter|Comprar|Comprar|购买设备|खरीदारी करें|ਖਰੀਦੋ|تسوق للشراء|خریداری کریں|কিনুন|Mamili|Zum Kauf|Acquista
Shop to rent|Louer|Alquilar|Alugar|租赁设备|किराए पर लें|ਕਿਰਾਏ ਤੇ ਲਓ|تسوق للاستئجار|کرایہ پر لیں|ভাড়া নিন|Umupa|Zur Miete|Noleggia
Make your event unforgettable.|Rendez votre événement inoubliable.|Haz que tu evento sea inolvidable.|Torne seu evento inesquecível.|让您的活动令人难忘。|अपने आयोजन को यादगार बनाएं।|ਆਪਣੇ ਸਮਾਗਮ ਨੂੰ ਯਾਦਗਾਰ ਬਣਾਓ।|اجعل مناسبتك لا تُنسى.|اپنی تقریب کو یادگار بنائیں۔|আপনার অনুষ্ঠানকে স্মরণীয় করুন।|Gawing di malilimutan ang iyong okasyon.|Machen Sie Ihr Event unvergesslich.|Rendi indimenticabile il tuo evento.
Custom backdrops, cake stands and event equipment. Buy or rent in three simple steps.|Décors sur mesure, supports à gâteaux et matériel événementiel. Achetez ou louez en trois étapes.|Fondos personalizados, soportes para pasteles y equipos para eventos. Compra o alquila en tres pasos.|Painéis personalizados, suportes para bolos e equipamentos para eventos. Compre ou alugue em três passos.|定制背景板、蛋糕架及活动设备。三步即可购买或租赁。|कस्टम बैकड्रॉप, केक स्टैंड और आयोजन उपकरण। तीन आसान चरणों में खरीदें या किराए पर लें।|ਕਸਟਮ ਬੈਕਡ੍ਰੌਪ, ਕੇਕ ਸਟੈਂਡ ਅਤੇ ਸਮਾਗਮ ਸਾਮਾਨ। ਤਿੰਨ ਸੌਖੇ ਕਦਮਾਂ ਵਿੱਚ ਖਰੀਦੋ ਜਾਂ ਕਿਰਾਏ ਤੇ ਲਓ।|خلفيات وحوامل كعك ومعدات مناسبات حسب الطلب. اشترِ أو استأجر في ثلاث خطوات.|حسب ضرورت بیک ڈراپس، کیک اسٹینڈ اور تقریبات کا سامان۔ تین آسان مراحل میں خریدیں یا کرایہ پر لیں۔|কাস্টম ব্যাকড্রপ, কেক স্ট্যান্ড ও অনুষ্ঠানের সরঞ্জাম। তিন ধাপে কিনুন বা ভাড়া নিন।|Custom na backdrop, cake stand at kagamitan sa okasyon. Bumili o umupa sa tatlong hakbang.|Individuelle Hintergründe, Tortenständer und Eventausstattung. In drei Schritten kaufen oder mieten.|Fondali su misura, alzate per torte e attrezzature per eventi. Acquista o noleggia in tre passaggi.
Explore design inspiration|Explorer les idées déco|Explorar ideas de diseño|Explorar ideias de decoração|探索布置灵感|डिज़ाइन प्रेरणा देखें|ਡਿਜ਼ਾਈਨ ਦੇ ਵਿਚਾਰ ਵੇਖੋ|استكشف أفكار التصميم|ڈیزائن کے خیالات دیکھیں|ডিজাইনের অনুপ্রেরণা দেখুন|Tumingin ng mga ideya|Designideen entdecken|Esplora idee di design
Choose equipment|Choisissez le matériel|Elige el equipo|Escolha o equipamento|选择设备|उपकरण चुनें|ਸਾਮਾਨ ਚੁਣੋ|اختر المعدات|سامان منتخب کریں|সরঞ্জাম বেছে নিন|Pumili ng kagamitan|Ausstattung auswählen|Scegli l'attrezzatura
Select size and colour|Sélectionnez taille et couleur|Selecciona tamaño y color|Selecione tamanho e cor|选择尺寸和颜色|आकार और रंग चुनें|ਆਕਾਰ ਅਤੇ ਰੰਗ ਚੁਣੋ|اختر المقاس واللون|سائز اور رنگ منتخب کریں|আকার ও রং বাছুন|Pumili ng laki at kulay|Größe und Farbe wählen|Scegli taglia e colore
Request your order|Demander votre commande|Solicita tu pedido|Solicite seu pedido|提交订单申请|ऑर्डर का अनुरोध करें|ਆਰਡਰ ਦੀ ਬੇਨਤੀ ਕਰੋ|اطلب تقديم طلبك|آرڈر کی درخواست کریں|অর্ডারের অনুরোধ করুন|Humiling ng order|Bestellung anfragen|Richiedi il tuo ordine
Category|Catégorie|Categoría|Categoria|类别|श्रेणी|ਸ਼੍ਰੇਣੀ|الفئة|زمرہ|বিভাগ|Kategorya|Kategorie|Categoria
All products|Tous les produits|Todos los productos|Todos os produtos|所有产品|सभी उत्पाद|ਸਾਰੇ ਉਤਪਾਦ|جميع المنتجات|تمام مصنوعات|সব পণ্য|Lahat ng produkto|Alle Produkte|Tutti i prodotti
New design|Nouveau design|Nuevo diseño|Novo design|新款设计|नया डिज़ाइन|ਨਵਾਂ ਡਿਜ਼ਾਈਨ|تصميم جديد|نیا ڈیزائن|নতুন ডিজাইন|Bagong disenyo|Neues Design|Nuovo design
Size|Taille|Tamaño|Tamanho|尺寸|आकार|ਆਕਾਰ|المقاس|سائز|আকার|Laki|Größe|Dimensione
Colour|Couleur|Color|Cor|颜色|रंग|ਰੰਗ|اللون|رنگ|রং|Kulay|Farbe|Colore
Size & colour preview|Aperçu taille et couleur|Vista previa de tamaño y color|Prévia de tamanho e cor|尺寸和颜色预览|आकार और रंग का पूर्वावलोकन|ਆਕਾਰ ਅਤੇ ਰੰਗ ਦੀ ਝਲਕ|معاينة المقاس واللون|سائز اور رنگ کا پیش منظر|আকার ও রঙের পূর্বরূপ|Preview ng laki at kulay|Größen- und Farbvorschau|Anteprima dimensione e colore
Styled photo|Photo mise en scène|Foto decorada|Foto produzida|布置效果图|सजाई गई तस्वीर|ਸਜਾਈ ਹੋਈ ਤਸਵੀਰ|صورة منسقة|سجی ہوئی تصویر|সাজানো ছবি|Larawang may dekorasyon|Dekoriertes Foto|Foto allestita
Add to quote|Ajouter au devis|Añadir a cotización|Adicionar ao orçamento|加入报价单|कोटेशन में जोड़ें|ਕੋਟੇਸ਼ਨ ਵਿੱਚ ਸ਼ਾਮਲ ਕਰੋ|أضف إلى عرض السعر|کوٹیشن میں شامل کریں|কোটেশনে যোগ করুন|Idagdag sa quote|Zum Angebot hinzufügen|Aggiungi al preventivo
Add selected size to quote|Ajouter la taille choisie au devis|Añadir tamaño elegido a cotización|Adicionar tamanho escolhido ao orçamento|将选定尺寸加入报价单|चुना आकार कोटेशन में जोड़ें|ਚੁਣਿਆ ਆਕਾਰ ਕੋਟੇਸ਼ਨ ਵਿੱਚ ਪਾਓ|أضف المقاس المحدد إلى عرض السعر|منتخب سائز کوٹیشن میں شامل کریں|নির্বাচিত আকার কোটেশনে যোগ করুন|Idagdag ang napiling laki sa quote|Gewählte Größe zum Angebot hinzufügen|Aggiungi dimensione scelta al preventivo
Add complete trio to quote|Ajouter le trio complet au devis|Añadir el trío completo|Adicionar trio completo|将整套三件加入报价单|पूरा तीन का सेट जोड़ें|ਪੂਰਾ ਤਿੰਨ ਦਾ ਸੈੱਟ ਸ਼ਾਮਲ ਕਰੋ|أضف المجموعة الثلاثية الكاملة|مکمل تین کا سیٹ شامل کریں|পুরো তিনটির সেট যোগ করুন|Idagdag ang buong tatluhan|Komplettes Dreierset hinzufügen|Aggiungi il trio completo
Add complete Royal Arch to quote|Ajouter l'arche royale complète au devis|Añadir el arco real completo|Adicionar arco real completo|将完整皇家拱门加入报价单|पूरा रॉयल आर्च जोड़ें|ਪੂਰਾ ਰੌਇਲ ਆਰਚ ਸ਼ਾਮਲ ਕਰੋ|أضف القوس الملكي الكامل|مکمل رائل آرچ شامل کریں|সম্পূর্ণ রয়্যাল আর্চ যোগ করুন|Idagdag ang buong Royal Arch|Kompletten Royal-Bogen hinzufügen|Aggiungi l'arco reale completo
Complete set of three|Ensemble complet de trois|Juego completo de tres|Conjunto completo de três|完整三件套|तीन का पूरा सेट|ਤਿੰਨ ਦਾ ਪੂਰਾ ਸੈੱਟ|مجموعة كاملة من ثلاث قطع|تین کا مکمل سیٹ|তিনটির সম্পূর্ণ সেট|Kumpletong set ng tatlo|Komplettes Dreierset|Set completo di tre
One item|Un article|Una unidad|Uma unidade|单件|एक वस्तु|ਇੱਕ ਚੀਜ਼|قطعة واحدة|ایک عدد|একটি পণ্য|Isang item|Ein Artikel|Un articolo
Included|Inclus|Incluido|Incluído|已包含|शामिल|ਸ਼ਾਮਲ|مشمول|شامل|অন্তর্ভুক্ত|Kasama|Inklusive|Incluso
Small|Petit|Pequeño|Pequeno|小号|छोटा|ਛੋਟਾ|صغير|چھوٹا|ছোট|Maliit|Klein|Piccolo
Medium|Moyen|Mediano|Médio|中号|मध्यम|ਦਰਮਿਆਨਾ|متوسط|درمیانہ|মাঝারি|Katamtaman|Mittel|Medio
Large|Grand|Grande|Grande|大号|बड़ा|ਵੱਡਾ|كبير|بڑا|বড়|Malaki|Groß|Grande
Rectangle backdrop|Fond rectangulaire|Fondo rectangular|Painel retangular|矩形背景板|आयताकार बैकड्रॉप|ਆਇਤਾਕਾਰ ਬੈਕਡ੍ਰੌਪ|خلفية مستطيلة|مستطیل بیک ڈراپ|আয়তাকার ব্যাকড্রপ|Parihabang backdrop|Rechteckiger Hintergrund|Fondale rettangolare
Classic arch|Arche classique|Arco clásico|Arco clássico|经典拱门|क्लासिक आर्च|ਕਲਾਸਿਕ ਆਰਚ|قوس كلاسيكي|کلاسک آرچ|ক্লাসিক আর্চ|Klasikong arko|Klassischer Bogen|Arco classico
Layered Rainbow Arch|Arche arc-en-ciel à étages|Arco iris en capas|Arco-íris em camadas|层叠彩虹拱门|परतदार इंद्रधनुष आर्च|ਪਰਤਦਾਰ ਸਤਰੰਗੀ ਆਰਚ|قوس قزح متعدد الطبقات|تہہ دار قوس قزح آرچ|স্তরযুক্ত রংধনু আর্চ|Patong-patong na rainbow arch|Mehrschichtiger Regenbogenbogen|Arco arcobaleno a strati
Royal Wave Triple Arch Backdrop|Fond royal à trois arches ondulées|Fondo real de triple arco ondulado|Painel real de arco triplo ondulado|皇家波浪三拱背景板|रॉयल वेव ट्रिपल आर्च बैकड्रॉप|ਰੌਇਲ ਵੇਵ ਤਿੰਨ ਆਰਚ ਬੈਕਡ੍ਰੌਪ|خلفية ملكية متموجة بثلاثة أقواس|رائل ویو ٹرپل آرچ بیک ڈراپ|রয়্যাল ওয়েভ তিন আর্চ ব্যাকড্রপ|Royal Wave triple arch backdrop|Royal Wave Dreifachbogen|Fondale Royal Wave a triplo arco
Square cake stand|Support carré à gâteau|Soporte cuadrado para pastel|Suporte quadrado para bolo|方形蛋糕架|चौकोर केक स्टैंड|ਚੌਰਸ ਕੇਕ ਸਟੈਂਡ|حامل كعك مربع|مربع کیک اسٹینڈ|বর্গাকার কেক স্ট্যান্ড|Parisukat na cake stand|Quadratischer Tortenständer|Alzata quadrata per torta
Fluted round cake pedestal|Socle rond cannelé|Pedestal redondo acanalado|Pedestal redondo canelado|圆形凹槽蛋糕台|गोल धारीदार केक पेडस्टल|ਗੋਲ ਧਾਰੀਦਾਰ ਕੇਕ ਸਟੈਂਡ|قاعدة كعك دائرية مخددة|گول دھاری دار کیک اسٹینڈ|গোল খাঁজকাটা কেক স্ট্যান্ড|Bilog na fluted cake pedestal|Geriffelter runder Tortenständer|Piedistallo tondo scanalato
Classic portable bar|Bar portable classique|Bar portátil clásico|Bar portátil clássico|经典便携吧台|क्लासिक पोर्टेबल बार|ਕਲਾਸਿਕ ਪੋਰਟੇਬਲ ਬਾਰ|بار متنقل كلاسيكي|کلاسک پورٹیبل بار|ক্লাসিক পোর্টেবল বার|Klasikong portable bar|Klassische mobile Bar|Bar portatile classico
Champagne wall|Mur à champagne|Muro de champán|Painel de champanhe|香槟展示墙|शैम्पेन वॉल|ਸ਼ੈਂਪੇਨ ਵਾਲ|جدار الشمبانيا|شیمپین وال|শ্যাম্পেন ওয়াল|Champagne wall|Champagnerwand|Parete champagne
glasses|verres|copas|taças|杯|गिलास|ਗਲਾਸ|كؤوس|گلاس|গ্লাস|baso|Gläser|bicchieri
Classic candy cart|Chariot à bonbons classique|Carrito clásico de dulces|Carrinho clássico de doces|经典糖果车|क्लासिक कैंडी कार्ट|ਕਲਾਸਿਕ ਕੈਂਡੀ ਕਾਰਟ|عربة حلوى كلاسيكية|کلاسک کینڈی کارٹ|ক্লাসিক ক্যান্ডি কার্ট|Klasikong candy cart|Klassischer Süßigkeitenwagen|Carrello classico per dolci
Classic welcome stand|Support d'accueil classique|Soporte clásico de bienvenida|Suporte clássico de boas-vindas|经典欢迎牌架|क्लासिक स्वागत स्टैंड|ਕਲਾਸਿਕ ਸਵਾਗਤ ਸਟੈਂਡ|حامل ترحيب كلاسيكي|کلاسک ویلکم اسٹینڈ|ক্লাসিক স্বাগত স্ট্যান্ড|Klasikong welcome stand|Klassischer Willkommensständer|Supporto di benvenuto classico
Travel bag|Sac de transport|Bolsa de transporte|Bolsa de transporte|携带包|ट्रैवल बैग|ਟਰੈਵਲ ਬੈਗ|حقيبة نقل|ٹریول بیگ|ভ্রমণ ব্যাগ|Travel bag|Transporttasche|Borsa da trasporto
Backdrops|Décors de fond|Fondos|Painéis de fundo|背景板|बैकड्रॉप|ਬੈਕਡ੍ਰੌਪ|خلفيات|بیک ڈراپس|ব্যাকড্রপ|Mga backdrop|Hintergründe|Fondali
Cake stands|Supports à gâteaux|Soportes para pasteles|Suportes para bolos|蛋糕架|केक स्टैंड|ਕੇਕ ਸਟੈਂਡ|حوامل الكعك|کیک اسٹینڈ|কেক স্ট্যান্ড|Mga cake stand|Tortenständer|Alzate per torte
Portable bars|Bars portables|Bares portátiles|Bares portáteis|便携吧台|पोर्टेबल बार|ਪੋਰਟੇਬਲ ਬਾਰ|بارات متنقلة|پورٹیبل بار|পোর্টেবল বার|Mga portable bar|Mobile Bars|Bar portatili
Champagne walls|Murs à champagne|Muros de champán|Painéis de champanhe|香槟展示墙|शैम्पेन वॉल|ਸ਼ੈਂਪੇਨ ਵਾਲ|جدران الشمبانيا|شیمپین والز|শ্যাম্পেন ওয়াল|Mga champagne wall|Champagnerwände|Pareti champagne
Candy carts|Chariots à bonbons|Carritos de dulces|Carrinhos de doces|糖果车|कैंडी कार्ट|ਕੈਂਡੀ ਕਾਰਟ|عربات الحلوى|کینڈی کارٹس|ক্যান্ডি কার্ট|Mga candy cart|Süßigkeitenwagen|Carrelli per dolci
Welcome stands|Supports d'accueil|Soportes de bienvenida|Suportes de boas-vindas|欢迎牌架|स्वागत स्टैंड|ਸਵਾਗਤ ਸਟੈਂਡ|حوامل الترحيب|ویلکم اسٹینڈ|স্বাগত স্ট্যান্ড|Mga welcome stand|Willkommensständer|Supporti di benvenuto
Travel bags|Sacs de transport|Bolsas de transporte|Bolsas de transporte|携带包|ट्रैवल बैग|ਟਰੈਵਲ ਬੈਗ|حقائب نقل|ٹریول بیگز|ভ্রমণ ব্যাগ|Mga travel bag|Transporttaschen|Borse da trasporto
Classic Arch Backdrop Trio|Trio d'arches classiques|Trío de fondos de arco clásico|Trio de painéis em arco clássico|经典拱门背景三件套|क्लासिक आर्च बैकड्रॉप तिकड़ी|ਕਲਾਸਿਕ ਆਰਚ ਬੈਕਡ੍ਰੌਪ ਤਿੰਨ ਸੈੱਟ|مجموعة خلفيات الأقواس الكلاسيكية الثلاثية|کلاسک آرچ بیک ڈراپ تین کا سیٹ|ক্লাসিক আর্চ ব্যাকড্রপ তিনটির সেট|Trio ng klasikong arch backdrop|Klassisches Bogen-Dreierset|Trio di fondali ad arco classico
Fluted Round Cake Pedestal Trio|Trio de socles ronds cannelés|Trío de pedestales redondos acanalados|Trio de pedestais redondos canelados|圆形凹槽蛋糕台三件套|गोल धारीदार केक स्टैंड तिकड़ी|ਗੋਲ ਧਾਰੀਦਾਰ ਕੇਕ ਸਟੈਂਡ ਤਿੰਨ ਸੈੱਟ|مجموعة قواعد الكعك الدائرية المخددة الثلاثية|گول دھاری دار کیک اسٹینڈ تین کا سیٹ|গোল খাঁজকাটা কেক স্ট্যান্ড তিনটির সেট|Trio ng bilog na fluted cake pedestal|Geriffeltes Tortenständer-Dreierset|Trio di piedistalli tondi scanalati
Pure White|Blanc pur|Blanco puro|Branco puro|纯白|शुद्ध सफेद|ਸ਼ੁੱਧ ਚਿੱਟਾ|أبيض نقي|خالص سفید|খাঁটি সাদা|Purong puti|Reinweiß|Bianco puro
Matte Black|Noir mat|Negro mate|Preto fosco|哑光黑|मैट काला|ਮੈਟ ਕਾਲਾ|أسود مطفي|میٹ سیاہ|ম্যাট কালো|Matte black|Mattschwarz|Nero opaco
Ivory / Cream|Ivoire / crème|Marfil / crema|Marfim / creme|象牙白／奶油色|आइवरी / क्रीम|ਆਈਵਰੀ / ਕਰੀਮ|عاجي / كريمي|آئیوری / کریم|আইভরি / ক্রিম|Ivory / Cream|Elfenbein / Creme|Avorio / crema
Champagne Beige|Beige champagne|Beige champán|Bege champanhe|香槟米色|शैम्पेन बेज|ਸ਼ੈਂਪੇਨ ਬੇਜ|بيج شامبانيا|شیمپین بیج|শ্যাম্পেন বেইজ|Champagne beige|Champagnerbeige|Beige champagne
Blush Pink|Rose poudré|Rosa suave|Rosa suave|淡粉色|हल्का गुलाबी|ਹਲਕਾ ਗੁਲਾਬੀ|وردي ناعم|ہلکا گلابی|হালকা গোলাপি|Blush pink|Puderrosa|Rosa cipria
Sage Green|Vert sauge|Verde salvia|Verde sálvia|鼠尾草绿|सेज हरा|ਸੇਜ ਹਰਾ|أخضر مريمي|سیج سبز|সেজ সবুজ|Sage green|Salbeigrün|Verde salvia
Baby Blue|Bleu ciel|Azul bebé|Azul bebê|浅蓝色|हल्का नीला|ਹਲਕਾ ਨੀਲਾ|أزرق فاتح|ہلکا نیلا|হালকা নীল|Baby blue|Babyblau|Azzurro pastello
Navy Blue|Bleu marine|Azul marino|Azul-marinho|藏蓝色|नेवी नीला|ਨੇਵੀ ਨੀਲਾ|أزرق كحلي|نیوی بلیو|নেভি নীল|Navy blue|Marineblau|Blu navy
Royal Blue|Bleu royal|Azul real|Azul royal|宝蓝色|रॉयल नीला|ਰੌਇਲ ਨੀਲਾ|أزرق ملكي|شاہی نیلا|রয়্যাল নীল|Royal blue|Königsblau|Blu reale
Emerald Green|Vert émeraude|Verde esmeralda|Verde esmeralda|祖母绿|पन्ना हरा|ਪੰਨਾ ਹਰਾ|أخضر زمردي|زمردی سبز|পান্না সবুজ|Emerald green|Smaragdgrün|Verde smeraldo
Forest Green|Vert forêt|Verde bosque|Verde floresta|森林绿|वन हरा|ਜੰਗਲੀ ਹਰਾ|أخضر غابي|جنگلی سبز|বন সবুজ|Forest green|Waldgrün|Verde foresta
Olive Green|Vert olive|Verde oliva|Verde oliva|橄榄绿|जैतूनी हरा|ਜੈਤੂਨੀ ਹਰਾ|أخضر زيتوني|زیتونی سبز|জলপাই সবুজ|Olive green|Olivgrün|Verde oliva
Lavender|Lavande|Lavanda|Lavanda|薰衣草紫|लैवेंडर|ਲੈਵੈਂਡਰ|لافندر|لیونڈر|ল্যাভেন্ডার|Lavender|Lavendel|Lavanda
Lilac|Lilas|Lila|Lilás|淡紫色|लीलैक|ਲੀਲੈਕ|ليلكي|لائلک|লাইলাক|Lilac|Flieder|Lilla
Dusty Rose|Rose fané|Rosa empolvado|Rosa antigo|灰玫瑰色|डस्टी रोज़|ਡਸਟੀ ਰੋਜ਼|وردي غباري|مدھم گلابی|ডাস্টি রোজ|Dusty rose|Altrosa|Rosa antico
Burgundy|Bordeaux|Borgoña|Borgonha|酒红色|बरगंडी|ਬਰਗੰਡੀ|عنابي|برگنڈی|বারগান্ডি|Burgundy|Bordeaux|Bordeaux
Terracotta|Terracotta|Terracota|Terracota|陶土色|टेराकोटा|ਟੈਰਾਕੋਟਾ|تيراكوتا|ٹیراکوٹا|টেরাকোটা|Terracotta|Terrakotta|Terracotta
Peach|Pêche|Melocotón|Pêssego|蜜桃色|पीच|ਪੀਚ|خوخي|آڑوئی|পিচ|Peach|Pfirsich|Pesca
Mustard|Moutarde|Mostaza|Mostarda|芥末黄|सरसों पीला|ਸਰ੍ਹੋਂ ਪੀਲਾ|خردلي|سرسوں رنگ|সরিষা হলুদ|Mustard|Senfgelb|Senape
Chocolate Brown|Brun chocolat|Marrón chocolate|Marrom chocolate|巧克力棕|चॉकलेट भूरा|ਚਾਕਲੇਟ ਭੂਰਾ|بني شوكولاتة|چاکلیٹ بھورا|চকলেট বাদামি|Chocolate brown|Schokoladenbraun|Marrone cioccolato
Taupe|Taupe|Topo|Cinza amarronzado|灰褐色|टोप|ਟੋਪ|بني رمادي|سرمئی بھورا|ধূসর বাদামি|Taupe|Taupe|Tortora
Light Grey|Gris clair|Gris claro|Cinza claro|浅灰色|हल्का धूसर|ਹਲਕਾ ਸਲੇਟੀ|رمادي فاتح|ہلکا سرمئی|হালকা ধূসর|Light grey|Hellgrau|Grigio chiaro
Charcoal|Anthracite|Carbón|Grafite|炭灰色|चारकोल|ਚਾਰਕੋਲ|فحمي|چارکول|চারকোল|Charcoal|Anthrazit|Antracite
Red|Rouge|Rojo|Vermelho|红色|लाल|ਲਾਲ|أحمر|سرخ|লাল|Pula|Rot|Rosso
Event packages|Forfaits événementiels|Paquetes para eventos|Pacotes para eventos|活动套餐|आयोजन पैकेज|ਸਮਾਗਮ ਪੈਕੇਜ|باقات المناسبات|تقریبات کے پیکج|ইভেন্ট প্যাকেজ|Mga event package|Eventpakete|Pacchetti per eventi
Wedding package|Forfait mariage|Paquete de boda|Pacote de casamento|婚礼套餐|शादी का पैकेज|ਵਿਆਹ ਪੈਕੇਜ|باقة زفاف|شادی پیکج|বিয়ের প্যাকেজ|Wedding package|Hochzeitspaket|Pacchetto matrimonio
Birthday package|Forfait anniversaire|Paquete de cumpleaños|Pacote de aniversário|生日套餐|जन्मदिन पैकेज|ਜਨਮਦਿਨ ਪੈਕੇਜ|باقة عيد ميلاد|سالگرہ پیکج|জন্মদিন প্যাকেজ|Birthday package|Geburtstagspaket|Pacchetto compleanno
Baby shower package|Forfait fête prénatale|Paquete de baby shower|Pacote chá de bebê|迎婴派对套餐|बेबी शावर पैकेज|ਬੇਬੀ ਸ਼ਾਵਰ ਪੈਕੇਜ|باقة استقبال مولود|بیبی شاور پیکج|বেবি শাওয়ার প্যাকেজ|Baby shower package|Babypartypaket|Pacchetto baby shower
Corporate package|Forfait entreprise|Paquete corporativo|Pacote corporativo|企业活动套餐|कॉर्पोरेट पैकेज|ਕਾਰਪੋਰੇਟ ਪੈਕੇਜ|باقة شركات|کارپوریٹ پیکج|কর্পোরেট প্যাকেজ|Corporate package|Firmenpaket|Pacchetto aziendale
Your cart|Votre panier|Tu carrito|Seu carrinho|您的购物车|आपका कार्ट|ਤੁਹਾਡਾ ਕਾਰਟ|سلتك|آپ کا کارٹ|আপনার কার্ট|Iyong cart|Ihr Warenkorb|Il tuo carrello
Quote type|Type de devis|Tipo de cotización|Tipo de orçamento|报价类型|कोटेशन प्रकार|ਕੋਟੇਸ਼ਨ ਕਿਸਮ|نوع عرض السعر|کوٹیشن کی قسم|কোটেশনের ধরন|Uri ng quote|Angebotsart|Tipo di preventivo
One-day rental|Location d'un jour|Alquiler por un día|Aluguel de um dia|一日租赁|एक दिन का किराया|ਇੱਕ ਦਿਨ ਦਾ ਕਿਰਾਇਆ|إيجار ليوم واحد|ایک دن کا کرایہ|এক দিনের ভাড়া|Isang araw na upa|Tagesmiete|Noleggio di un giorno
Event date|Date de l'événement|Fecha del evento|Data do evento|活动日期|आयोजन की तारीख|ਸਮਾਗਮ ਦੀ ਤਾਰੀਖ|تاريخ المناسبة|تقریب کی تاریخ|অনুষ্ঠানের তারিখ|Petsa ng okasyon|Veranstaltungsdatum|Data dell'evento
Grab & Go or delivery|Retrait ou livraison|Recogida o entrega|Retirada ou entrega|自提或配送|पिकअप या डिलीवरी|ਪਿਕਅੱਪ ਜਾਂ ਡਿਲੀਵਰੀ|استلام أو توصيل|پک اپ یا ڈیلیوری|পিকআপ বা ডেলিভারি|Pickup o delivery|Abholung oder Lieferung|Ritiro o consegna
Decide later|Décider plus tard|Decidir más tarde|Decidir depois|稍后决定|बाद में तय करें|ਬਾਅਦ ਵਿੱਚ ਫੈਸਲਾ ਕਰੋ|قرر لاحقاً|بعد میں فیصلہ کریں|পরে সিদ্ধান্ত নিন|Magpasya mamaya|Später entscheiden|Decidi dopo
Grab & Go — free|Retrait — gratuit|Recogida — gratis|Retirada — grátis|自提 — 免费|पिकअप — मुफ़्त|ਪਿਕਅੱਪ — ਮੁਫ਼ਤ|استلام — مجاني|پک اپ — مفت|পিকআপ — বিনামূল্যে|Pickup — libre|Abholung — kostenlos|Ritiro — gratuito
Request delivery quote|Demander un devis de livraison|Solicitar cotización de entrega|Solicitar orçamento de entrega|申请配送报价|डिलीवरी कोटेशन मांगें|ਡਿਲੀਵਰੀ ਕੋਟੇਸ਼ਨ ਮੰਗੋ|اطلب عرض سعر للتوصيل|ڈیلیوری کوٹیشن مانگیں|ডেলিভারির কোটেশন চান|Humiling ng delivery quote|Lieferangebot anfragen|Richiedi preventivo consegna
Delivery postal code|Code postal de livraison|Código postal de entrega|Código postal de entrega|配送邮编|डिलीवरी पोस्टल कोड|ਡਿਲੀਵਰੀ ਪੋਸਟਲ ਕੋਡ|الرمز البريدي للتوصيل|ڈیلیوری پوسٹل کوڈ|ডেলিভারির পোস্টাল কোড|Postal code ng delivery|Lieferpostleitzahl|CAP di consegna
Optional|Facultatif|Opcional|Opcional|选填|वैकल्पिक|ਵਿਕਲਪਿਕ|اختياري|اختیاری|ঐচ্ছিক|Opsyonal|Optional|Facoltativo
Morning|Matin|Mañana|Manhã|上午|सुबह|ਸਵੇਰ|صباحاً|صبح|সকাল|Umaga|Vormittag|Mattina
Afternoon|Après-midi|Tarde|Tarde|下午|दोपहर|ਦੁਪਹਿਰ|بعد الظهر|دوپہر|বিকেল|Hapon|Nachmittag|Pomeriggio
Evening|Soir|Noche|Noite|晚上|शाम|ਸ਼ਾਮ|مساءً|شام|সন্ধ্যা|Gabi|Abend|Sera
Remove|Retirer|Eliminar|Remover|移除|हटाएं|ਹਟਾਓ|إزالة|ہٹائیں|সরান|Alisin|Entfernen|Rimuovi
Quantity|Quantité|Cantidad|Quantidade|数量|मात्रा|ਮਾਤਰਾ|الكمية|تعداد|পরিমাণ|Dami|Menge|Quantità
Estimated subtotal|Sous-total estimé|Subtotal estimado|Subtotal estimado|预估小计|अनुमानित उप-योग|ਅਨੁਮਾਨਿਤ ਜੋੜ|المجموع الفرعي التقديري|تخمینی ذیلی کل|আনুমানিক উপমোট|Tinatayang subtotal|Geschätzte Zwischensumme|Subtotale stimato
Package savings|Économies du forfait|Ahorro del paquete|Economia do pacote|套餐优惠|पैकेज की बचत|ਪੈਕੇਜ ਬਚਤ|توفير الباقة|پیکج کی بچت|প্যাকেজ সাশ্রয়|Tipid sa package|Paketersparnis|Risparmio pacchetto
Save price estimate|Enregistrer le devis estimatif|Guardar presupuesto estimado|Salvar estimativa|保存估价|मूल्य अनुमान सहेजें|ਕੀਮਤ ਅਨੁਮਾਨ ਸੰਭਾਲੋ|احفظ التقدير|تخمینہ محفوظ کریں|মূল্যের অনুমান সংরক্ষণ করুন|I-save ang estimate|Kostenschätzung speichern|Salva stima del prezzo
Your name|Votre nom|Tu nombre|Seu nome|您的姓名|आपका नाम|ਤੁਹਾਡਾ ਨਾਮ|اسمك|آپ کا نام|আপনার নাম|Iyong pangalan|Ihr Name|Il tuo nome
Email address|Adresse courriel|Correo electrónico|Endereço de e-mail|电子邮箱|ईमेल पता|ਈਮੇਲ ਪਤਾ|البريد الإلكتروني|ای میل پتہ|ইমেইল ঠিকানা|Email address|E-Mail-Adresse|Indirizzo e-mail
Preferred payment method|Mode de paiement préféré|Método de pago preferido|Método de pagamento preferido|首选付款方式|पसंदीदा भुगतान तरीका|ਪਸੰਦੀਦਾ ਭੁਗਤਾਨ ਤਰੀਕਾ|طريقة الدفع المفضلة|پسندیدہ ادائیگی کا طریقہ|পছন্দের পেমেন্ট পদ্ধতি|Gustong paraan ng pagbabayad|Bevorzugte Zahlungsmethode|Metodo di pagamento preferito
Arrange with us later|À convenir plus tard|Coordinar después|Combinar depois|稍后联系我们安排|बाद में तय करें|ਬਾਅਦ ਵਿੱਚ ਤੈਅ ਕਰੋ|اتفق معنا لاحقاً|بعد میں طے کریں|পরে ঠিক করুন|Ayusin natin mamaya|Später vereinbaren|Concorda più tardi
Cash|Espèces|Efectivo|Dinheiro|现金|नकद|ਨਕਦ|نقداً|نقد|নগদ|Cash|Barzahlung|Contanti
Submit order request|Envoyer la demande de commande|Enviar solicitud de pedido|Enviar pedido|提交订单申请|ऑर्डर अनुरोध भेजें|ਆਰਡਰ ਬੇਨਤੀ ਭੇਜੋ|أرسل طلب الشراء|آرڈر کی درخواست بھیجیں|অর্ডার অনুরোধ পাঠান|Isumite ang order request|Bestellanfrage absenden|Invia richiesta d'ordine
Contact us|Contactez-nous|Contáctanos|Contate-nos|联系我们|संपर्क करें|ਸਾਡੇ ਨਾਲ ਸੰਪਰਕ ਕਰੋ|اتصل بنا|رابطہ کریں|যোগাযোগ করুন|Makipag-ugnayan|Kontakt|Contattaci
Close|Fermer|Cerrar|Fechar|关闭|बंद करें|ਬੰਦ ਕਰੋ|إغلاق|بند کریں|বন্ধ করুন|Isara|Schließen|Chiudi
My account|Mon compte|Mi cuenta|Minha conta|我的账户|मेरा खाता|ਮੇਰਾ ਖਾਤਾ|حسابي|میرا اکاؤنٹ|আমার অ্যাকাউন্ট|Aking account|Mein Konto|Il mio account
Sign in|Se connecter|Iniciar sesión|Entrar|登录|साइन इन|ਸਾਈਨ ਇਨ|تسجيل الدخول|سائن ان|লগ ইন|Mag-sign in|Anmelden|Accedi
Create account|Créer un compte|Crear cuenta|Criar conta|创建账户|खाता बनाएं|ਖਾਤਾ ਬਣਾਓ|إنشاء حساب|اکاؤنٹ بنائیں|অ্যাকাউন্ট তৈরি করুন|Gumawa ng account|Konto erstellen|Crea account
Email|Courriel|Correo electrónico|E-mail|电子邮箱|ईमेल|ਈਮੇਲ|البريد الإلكتروني|ای میل|ইমেইল|Email|E-Mail|E-mail
Password|Mot de passe|Contraseña|Senha|密码|पासवर्ड|ਪਾਸਵਰਡ|كلمة المرور|پاس ورڈ|পাসওয়ার্ড|Password|Passwort|Password
Forgot password?|Mot de passe oublié ?|¿Olvidaste tu contraseña?|Esqueceu a senha?|忘记密码？|पासवर्ड भूल गए?|ਪਾਸਵਰਡ ਭੁੱਲ ਗਏ?|نسيت كلمة المرور؟|پاس ورڈ بھول گئے؟|পাসওয়ার্ড ভুলে গেছেন?|Nakalimutan ang password?|Passwort vergessen?|Password dimenticata?
Send recovery link|Envoyer le lien de récupération|Enviar enlace de recuperación|Enviar link de recuperação|发送重置链接|रिकवरी लिंक भेजें|ਰਿਕਵਰੀ ਲਿੰਕ ਭੇਜੋ|أرسل رابط الاستعادة|بحالی کا لنک بھیجیں|রিকভারি লিংক পাঠান|Ipadala ang recovery link|Wiederherstellungslink senden|Invia link di recupero
Back to sign in|Retour à la connexion|Volver al inicio de sesión|Voltar ao login|返回登录|साइन इन पर लौटें|ਸਾਈਨ ਇਨ ਤੇ ਵਾਪਸ|العودة لتسجيل الدخول|سائن ان پر واپس جائیں|লগ ইনে ফিরে যান|Bumalik sa sign in|Zurück zur Anmeldung|Torna all'accesso
Set your password|Définir votre mot de passe|Establecer contraseña|Definir sua senha|设置密码|पासवर्ड सेट करें|ਪਾਸਵਰਡ ਸੈੱਟ ਕਰੋ|عيّن كلمة المرور|پاس ورڈ مقرر کریں|পাসওয়ার্ড সেট করুন|Itakda ang password|Passwort festlegen|Imposta password
New password|Nouveau mot de passe|Nueva contraseña|Nova senha|新密码|नया पासवर्ड|ਨਵਾਂ ਪਾਸਵਰਡ|كلمة مرور جديدة|نیا پاس ورڈ|নতুন পাসওয়ার্ড|Bagong password|Neues Passwort|Nuova password
Save password|Enregistrer le mot de passe|Guardar contraseña|Salvar senha|保存密码|पासवर्ड सहेजें|ਪਾਸਵਰਡ ਸੰਭਾਲੋ|احفظ كلمة المرور|پاس ورڈ محفوظ کریں|পাসওয়ার্ড সংরক্ষণ করুন|I-save ang password|Passwort speichern|Salva password
Sign out|Se déconnecter|Cerrar sesión|Sair|退出登录|साइन आउट|ਸਾਈਨ ਆਊਟ|تسجيل الخروج|سائن آؤٹ|লগ আউট|Mag-sign out|Abmelden|Esci
My confirmed orders|Mes commandes confirmées|Mis pedidos confirmados|Meus pedidos confirmados|已确认订单|मेरे पुष्टि किए गए ऑर्डर|ਮੇਰੇ ਪੁਸ਼ਟੀਸ਼ੁਦਾ ਆਰਡਰ|طلباتي المؤكدة|میرے تصدیق شدہ آرڈر|আমার নিশ্চিত অর্ডার|Mga nakumpirmang order|Meine bestätigten Bestellungen|I miei ordini confermati
My reservations|Mes réservations|Mis reservas|Minhas reservas|我的预订|मेरे आरक्षण|ਮੇਰੀਆਂ ਰਿਜ਼ਰਵੇਸ਼ਨਾਂ|حجوزاتي|میری بکنگز|আমার বুকিং|Mga reservation ko|Meine Reservierungen|Le mie prenotazioni
My purchase and rental quotations|Mes devis d'achat et de location|Mis cotizaciones de compra y alquiler|Meus orçamentos de compra e aluguel|我的购买与租赁报价|मेरे खरीद और किराया कोटेशन|ਮੇਰੇ ਖਰੀਦ ਅਤੇ ਕਿਰਾਇਆ ਕੋਟੇਸ਼ਨ|عروض أسعار الشراء والإيجار الخاصة بي|میری خرید و کرایہ کوٹیشنز|আমার ক্রয় ও ভাড়ার কোটেশন|Mga quote sa pagbili at pag-upa|Meine Kauf- und Mietangebote|I miei preventivi di acquisto e noleggio
Download PDF quotation|Télécharger le devis PDF|Descargar cotización PDF|Baixar orçamento em PDF|下载PDF报价单|PDF कोटेशन डाउनलोड करें|PDF ਕੋਟੇਸ਼ਨ ਡਾਊਨਲੋਡ ਕਰੋ|نزّل عرض السعر PDF|PDF کوٹیشن ڈاؤن لوڈ کریں|PDF কোটেশন ডাউনলোড করুন|I-download ang PDF quote|PDF-Angebot herunterladen|Scarica preventivo PDF
Download invoice|Télécharger la facture|Descargar factura|Baixar fatura|下载发票|चालान डाउनलोड करें|ਇਨਵੌਇਸ ਡਾਊਨਲੋਡ ਕਰੋ|نزّل الفاتورة|انوائس ڈاؤن لوڈ کریں|ইনভয়েস ডাউনলোড করুন|I-download ang invoice|Rechnung herunterladen|Scarica fattura
Pay securely with Stripe|Payer en toute sécurité avec Stripe|Pagar de forma segura con Stripe|Pagar com segurança pelo Stripe|通过 Stripe 安全付款|Stripe से सुरक्षित भुगतान|Stripe ਨਾਲ ਸੁਰੱਖਿਅਤ ਭੁਗਤਾਨ|ادفع بأمان عبر Stripe|Stripe کے ذریعے محفوظ ادائیگی|Stripe দিয়ে নিরাপদে পেমেন্ট|Magbayad nang ligtas sa Stripe|Sicher mit Stripe bezahlen|Paga in sicurezza con Stripe
Request cancellation|Demander l'annulation|Solicitar cancelación|Solicitar cancelamento|申请取消|रद्द करने का अनुरोध करें|ਰੱਦ ਕਰਨ ਦੀ ਬੇਨਤੀ ਕਰੋ|اطلب الإلغاء|منسوخی کی درخواست کریں|বাতিলের অনুরোধ করুন|Humiling ng pagkansela|Stornierung beantragen|Richiedi annullamento
Privacy and order information|Confidentialité et commandes|Privacidad e información de pedidos|Privacidade e informações de pedidos|隐私与订单信息|गोपनीयता और ऑर्डर जानकारी|ਗੋਪਨੀਯਤਾ ਅਤੇ ਆਰਡਰ ਜਾਣਕਾਰੀ|الخصوصية ومعلومات الطلب|رازداری اور آرڈر کی معلومات|গোপনীয়তা ও অর্ডারের তথ্য|Privacy at impormasyon sa order|Datenschutz und Bestellinformationen|Informazioni su privacy e ordini
Rental and order policies|Conditions de location et de commande|Políticas de alquiler y pedidos|Políticas de aluguel e pedidos|租赁及订单政策|किराया और ऑर्डर नीतियां|ਕਿਰਾਏ ਅਤੇ ਆਰਡਰ ਨੀਤੀਆਂ|سياسات الإيجار والطلبات|کرایہ اور آرڈر کی پالیسیاں|ভাড়া ও অর্ডারের নীতিমালা|Mga patakaran sa upa at order|Miet- und Bestellbedingungen|Condizioni di noleggio e ordine
Language|Langue|Idioma|Idioma|语言|भाषा|ਭਾਸ਼ਾ|اللغة|زبان|ভাষা|Wika|Sprache|Lingua
Some detailed descriptions, policies and documents may remain in English.|Certaines descriptions détaillées, conditions et documents peuvent rester en anglais.|Algunas descripciones detalladas, políticas y documentos pueden estar en inglés.|Algumas descrições detalhadas, políticas e documentos podem estar em inglês.|部分详细说明、条款和文件可能仍为英文。|कुछ विस्तृत विवरण, नीतियां और दस्तावेज़ अंग्रेज़ी में हो सकते हैं।|ਕੁਝ ਵਿਸਤ੍ਰਿਤ ਵੇਰਵੇ, ਨੀਤੀਆਂ ਅਤੇ ਦਸਤਾਵੇਜ਼ ਅੰਗਰੇਜ਼ੀ ਵਿੱਚ ਰਹਿ ਸਕਦੇ ਹਨ।|قد تبقى بعض الأوصاف التفصيلية والسياسات والوثائق باللغة الإنجليزية.|کچھ تفصیلی وضاحتیں، پالیسیاں اور دستاویزات انگریزی میں ہو سکتی ہیں۔|কিছু বিস্তারিত বিবরণ, নীতি ও নথি ইংরেজিতে থাকতে পারে।|Maaaring manatiling Ingles ang ilang detalyadong paglalarawan, patakaran at dokumento.|Einige ausführliche Beschreibungen, Bedingungen und Dokumente können auf Englisch bleiben.|Alcune descrizioni dettagliate, condizioni e documenti potrebbero restare in inglese.
Choose a product, then select your size and colour. Prices in CAD before tax.|Choisissez un produit, puis sa taille et sa couleur. Prix en CAD hors taxes.|Elige un producto, su tamaño y color. Precios en CAD antes de impuestos.|Escolha um produto, tamanho e cor. Preços em CAD antes dos impostos.|请选择产品、尺寸和颜色。价格为加元，未含税。|उत्पाद, आकार और रंग चुनें। कीमतें कर से पहले CAD में हैं।|ਉਤਪਾਦ, ਆਕਾਰ ਅਤੇ ਰੰਗ ਚੁਣੋ। ਕੀਮਤਾਂ ਟੈਕਸ ਤੋਂ ਪਹਿਲਾਂ CAD ਵਿੱਚ ਹਨ।|اختر المنتج ثم المقاس واللون. الأسعار بالدولار الكندي قبل الضريبة.|مصنوعات، سائز اور رنگ منتخب کریں۔ قیمتیں ٹیکس سے پہلے CAD میں ہیں۔|পণ্য, আকার ও রং বাছুন। দাম কর ছাড়া কানাডীয় ডলারে।|Pumili ng produkto, laki at kulay. Presyo sa CAD bago ang buwis.|Wählen Sie Produkt, Größe und Farbe. Preise in CAD vor Steuern.|Scegli prodotto, dimensione e colore. Prezzi in CAD al netto delle imposte.
Review your equipment and delivery preferences.|Vérifiez votre matériel et vos préférences de livraison.|Revisa tu equipo y preferencias de entrega.|Revise seu equipamento e preferências de entrega.|查看设备和配送偏好。|अपने उपकरण और डिलीवरी विकल्पों की समीक्षा करें।|ਆਪਣੇ ਸਾਮਾਨ ਅਤੇ ਡਿਲੀਵਰੀ ਵਿਕਲਪਾਂ ਦੀ ਸਮੀਖਿਆ ਕਰੋ।|راجع معداتك وخيارات التوصيل.|اپنے سامان اور ڈیلیوری کے اختیارات کا جائزہ لیں۔|আপনার সরঞ্জাম ও ডেলিভারি পছন্দ পর্যালোচনা করুন।|Suriin ang kagamitan at gustong delivery.|Überprüfen Sie Ausstattung und Lieferwünsche.|Rivedi attrezzature e preferenze di consegna.
We confirm availability and final prices before sending your invoice. No payment or booking is made yet.|Nous confirmons la disponibilité et les prix finaux avant la facture. Aucun paiement ni réservation pour l'instant.|Confirmamos disponibilidad y precios finales antes de enviar la factura. Todavía no hay pago ni reserva.|Confirmamos disponibilidade e preços finais antes da fatura. Ainda não há pagamento nem reserva.|我们在发送发票前确认库存和最终价格。尚未付款或预订。|चालान भेजने से पहले उपलब्धता और अंतिम कीमत की पुष्टि करते हैं। अभी भुगतान या बुकिंग नहीं हुई है।|ਇਨਵੌਇਸ ਭੇਜਣ ਤੋਂ ਪਹਿਲਾਂ ਉਪਲਬਧਤਾ ਅਤੇ ਅੰਤਿਮ ਕੀਮਤਾਂ ਦੀ ਪੁਸ਼ਟੀ ਕਰਦੇ ਹਾਂ। ਹਾਲੇ ਭੁਗਤਾਨ ਜਾਂ ਬੁਕਿੰਗ ਨਹੀਂ ਹੋਈ।|نؤكد التوفر والأسعار النهائية قبل إرسال الفاتورة. لم يتم الدفع أو الحجز بعد.|انوائس سے پہلے دستیابی اور حتمی قیمتوں کی تصدیق کریں گے۔ ابھی ادائیگی یا بکنگ نہیں ہوئی۔|ইনভয়েস পাঠানোর আগে উপলব্ধতা ও চূড়ান্ত দাম নিশ্চিত করি। এখনও পেমেন্ট বা বুকিং হয়নি।|Kinukumpirma namin ang availability at huling presyo bago ang invoice. Wala pang bayad o booking.|Wir bestätigen Verfügbarkeit und Endpreise vor Rechnungsstellung. Noch keine Zahlung oder Buchung.|Confermiamo disponibilità e prezzi finali prima della fattura. Nessun pagamento o prenotazione effettuati.
Do not send money until we confirm your order and payment instructions.|N'envoyez pas d'argent avant notre confirmation de commande et des instructions de paiement.|No envíes dinero hasta que confirmemos el pedido y las instrucciones de pago.|Não envie dinheiro até confirmarmos o pedido e as instruções de pagamento.|在我们确认订单和付款说明之前，请勿汇款。|ऑर्डर और भुगतान निर्देशों की पुष्टि तक पैसे न भेजें।|ਆਰਡਰ ਅਤੇ ਭੁਗਤਾਨ ਹਦਾਇਤਾਂ ਦੀ ਪੁਸ਼ਟੀ ਤੱਕ ਪੈਸੇ ਨਾ ਭੇਜੋ।|لا ترسل المال حتى نؤكد الطلب وتعليمات الدفع.|آرڈر اور ادائیگی کی ہدایات کی تصدیق تک رقم نہ بھیجیں۔|অর্ডার ও পেমেন্ট নির্দেশ নিশ্চিত না হওয়া পর্যন্ত টাকা পাঠাবেন না।|Huwag magpadala ng pera hanggang makumpirma ang order at paraan ng pagbabayad.|Senden Sie kein Geld vor Bestätigung der Bestellung und Zahlungsanweisungen.|Non inviare denaro prima della conferma dell'ordine e delle istruzioni di pagamento.
I agree that T Dot Backdrops may use these details to respond to my request.|J'accepte que T Dot Backdrops utilise ces informations pour répondre à ma demande.|Acepto que T Dot Backdrops use estos datos para responder a mi solicitud.|Concordo que a T Dot Backdrops use esses dados para responder à minha solicitação.|我同意 T Dot Backdrops 使用这些信息回复我的请求。|मैं सहमत हूं कि T Dot Backdrops मेरे अनुरोध का उत्तर देने के लिए इन विवरणों का उपयोग कर सकता है।|ਮੈਂ ਸਹਿਮਤ ਹਾਂ ਕਿ T Dot Backdrops ਮੇਰੀ ਬੇਨਤੀ ਦੇ ਜਵਾਬ ਲਈ ਇਹ ਵੇਰਵੇ ਵਰਤ ਸਕਦਾ ਹੈ।|أوافق على استخدام T Dot Backdrops لهذه البيانات للرد على طلبي.|میں متفق ہوں کہ T Dot Backdrops میری درخواست کا جواب دینے کے لیے یہ معلومات استعمال کر سکتا ہے۔|আমার অনুরোধের উত্তর দিতে T Dot Backdrops এই তথ্য ব্যবহার করতে পারবে বলে সম্মত হচ্ছি।|Sumasang-ayon akong gamitin ng T Dot Backdrops ang impormasyong ito para sagutin ang aking kahilingan.|Ich stimme zu, dass T Dot Backdrops diese Angaben zur Beantwortung meiner Anfrage nutzt.|Acconsento all'uso di questi dati da parte di T Dot Backdrops per rispondere alla mia richiesta.
Delivery charges are not included.|Les frais de livraison ne sont pas inclus.|Los gastos de entrega no están incluidos.|Os custos de entrega não estão incluídos.|不含配送费。|डिलीवरी शुल्क शामिल नहीं है।|ਡਿਲੀਵਰੀ ਖਰਚੇ ਸ਼ਾਮਲ ਨਹੀਂ ਹਨ।|رسوم التوصيل غير مشمولة.|ڈیلیوری چارجز شامل نہیں ہیں۔|ডেলিভারি চার্জ অন্তর্ভুক্ত নয়।|Hindi kasama ang delivery fee.|Lieferkosten sind nicht enthalten.|Spese di consegna non incluse.
Standard white|Blanc standard|Blanco estándar|Branco padrão|标准白色|मानक सफेद|ਮਿਆਰੀ ਚਿੱਟਾ|أبيض قياسي|معیاری سفید|স্ট্যান্ডার্ড সাদা|Standard na puti|Standardweiß|Bianco standard
Change colour|Changer de couleur|Cambiar color|Alterar cor|更改颜色|रंग बदलें|ਰੰਗ ਬਦਲੋ|غيّر اللون|رنگ تبدیل کریں|রং পরিবর্তন করুন|Palitan ang kulay|Farbe ändern|Cambia colore
View details|Voir les détails|Ver detalles|Ver detalhes|查看详情|विवरण देखें|ਵੇਰਵੇ ਵੇਖੋ|عرض التفاصيل|تفصیلات دیکھیں|বিস্তারিত দেখুন|Tingnan ang detalye|Details ansehen|Vedi dettagli
Request a quote|Demander un devis|Solicitar cotización|Solicitar orçamento|申请报价|कोटेशन मांगें|ਕੋਟੇਸ਼ਨ ਮੰਗੋ|اطلب عرض سعر|کوٹیشن مانگیں|কোটেশন চান|Humiling ng quote|Angebot anfragen|Richiedi preventivo
Preview size and colour|Aperçu taille et couleur|Vista previa de tamaño y color|Prévia de tamanho e cor|预览尺寸和颜色|आकार और रंग देखें|ਆਕਾਰ ਅਤੇ ਰੰਗ ਦੀ ਝਲਕ|عاين المقاس واللون|سائز اور رنگ دیکھیں|আকার ও রং দেখুন|I-preview ang laki at kulay|Größe und Farbe ansehen|Anteprima di dimensione e colore
Full construction dimensions|Dimensions complètes|Dimensiones completas|Dimensões completas|完整结构尺寸|पूर्ण निर्माण आयाम|ਪੂਰੇ ਨਿਰਮਾਣ ਮਾਪ|أبعاد البناء الكاملة|مکمل تعمیراتی پیمائش|সম্পূর্ণ নির্মাণের মাপ|Buong sukat|Vollständige Konstruktionsmaße|Dimensioni costruttive complete
More event planning tools|Autres outils de planification|Más herramientas de planificación|Mais ferramentas de planejamento|更多活动规划工具|अधिक आयोजन योजना उपकरण|ਹੋਰ ਸਮਾਗਮ ਯੋਜਨਾ ਸਾਧਨ|المزيد من أدوات التخطيط|مزید تقریب کی منصوبہ بندی کے ٹولز|আরও ইভেন্ট পরিকল্পনা সরঞ্জাম|Iba pang planning tools|Weitere Planungswerkzeuge|Altri strumenti di pianificazione
Check availability and update estimate|Vérifier la disponibilité et actualiser le devis|Verificar disponibilidad y actualizar presupuesto|Verificar disponibilidade e atualizar estimativa|检查库存并更新估价|उपलब्धता जांचें और अनुमान अपडेट करें|ਉਪਲਬਧਤਾ ਜਾਂਚੋ ਅਤੇ ਅਨੁਮਾਨ ਅੱਪਡੇਟ ਕਰੋ|تحقق من التوفر وحدّث التقدير|دستیابی چیک کریں اور تخمینہ اپ ڈیٹ کریں|উপলব্ধতা দেখুন ও অনুমান আপডেট করুন|Suriin ang availability at i-update ang estimate|Verfügbarkeit prüfen und Schätzung aktualisieren|Verifica disponibilità e aggiorna stima
Reference image|Image de référence|Imagen de referencia|Imagem de referência|参考图片|संदर्भ चित्र|ਹਵਾਲਾ ਤਸਵੀਰ|صورة مرجعية|حوالہ تصویر|রেফারেন্স ছবি|Reference image|Referenzbild|Immagine di riferimento
Custom design inspiration|Inspiration de design personnalisé|Inspiración de diseño a medida|Inspiração de design personalizado|定制设计灵感|कस्टम डिज़ाइन प्रेरणा|ਕਸਟਮ ਡਿਜ਼ਾਈਨ ਦੇ ਵਿਚਾਰ|إلهام تصميم مخصص|حسب ضرورت ڈیزائن کے خیالات|কাস্টম ডিজাইনের অনুপ্রেরণা|Mga ideya para sa custom design|Individuelle Designideen|Idee di design su misura
CAD before tax|CAD hors taxes|CAD antes de impuestos|CAD antes dos impostos|加元，未含税|कर से पहले CAD|ਟੈਕਸ ਤੋਂ ਪਹਿਲਾਂ CAD|دولار كندي قبل الضريبة|ٹیکس سے پہلے CAD|কর ছাড়া CAD|CAD bago ang buwis|CAD vor Steuern|CAD al netto delle imposte
Before tax|Hors taxes|Antes de impuestos|Antes dos impostos|未含税|कर से पहले|ਟੈਕਸ ਤੋਂ ਪਹਿਲਾਂ|قبل الضريبة|ٹیکس سے پہلے|কর ছাড়া|Bago ang buwis|Vor Steuern|Al netto delle imposte
Your cart is empty.|Votre panier est vide.|Tu carrito está vacío.|Seu carrinho está vazio.|您的购物车为空。|आपका कार्ट खाली है।|ਤੁਹਾਡਾ ਕਾਰਟ ਖਾਲੀ ਹੈ।|سلتك فارغة.|آپ کا کارٹ خالی ہے۔|আপনার কার্ট খালি।|Walang laman ang cart.|Ihr Warenkorb ist leer.|Il carrello è vuoto.
Signed in.|Connecté.|Sesión iniciada.|Sessão iniciada.|已登录。|साइन इन हो गया।|ਸਾਈਨ ਇਨ ਹੋ ਗਿਆ।|تم تسجيل الدخول.|سائن ان ہوگیا۔|লগ ইন হয়েছে।|Naka-sign in.|Angemeldet.|Accesso effettuato.
Welcome. Sign in or create an account.|Bienvenue. Connectez-vous ou créez un compte.|Bienvenido. Inicia sesión o crea una cuenta.|Bem-vindo. Entre ou crie uma conta.|欢迎。请登录或创建账户。|स्वागत है। साइन इन करें या खाता बनाएं।|ਜੀ ਆਇਆਂ ਨੂੰ। ਸਾਈਨ ਇਨ ਕਰੋ ਜਾਂ ਖਾਤਾ ਬਣਾਓ।|مرحباً. سجّل الدخول أو أنشئ حساباً.|خوش آمدید۔ سائن ان کریں یا اکاؤنٹ بنائیں۔|স্বাগতম। লগ ইন করুন বা অ্যাকাউন্ট তৈরি করুন।|Maligayang pagdating. Mag-sign in o gumawa ng account.|Willkommen. Melden Sie sich an oder erstellen Sie ein Konto.|Benvenuto. Accedi o crea un account.
Reorder / new estimate|Recommander / nouveau devis|Volver a pedir / nuevo presupuesto|Pedir novamente / nova estimativa|再次订购／新估价|फिर ऑर्डर / नया अनुमान|ਮੁੜ ਆਰਡਰ / ਨਵਾਂ ਅਨੁਮਾਨ|إعادة الطلب / تقدير جديد|دوبارہ آرڈر / نیا تخمینہ|আবার অর্ডার / নতুন অনুমান|Umorder muli / bagong estimate|Erneut bestellen / neue Schätzung|Riordina / nuova stima
Read our quotation and rental information|Lire nos informations de devis et de location|Leer información de cotización y alquiler|Ler informações de orçamento e aluguel|阅读报价和租赁信息|कोटेशन और किराए की जानकारी पढ़ें|ਕੋਟੇਸ਼ਨ ਅਤੇ ਕਿਰਾਇਆ ਜਾਣਕਾਰੀ ਪੜ੍ਹੋ|اقرأ معلومات عرض السعر والإيجار|کوٹیشن اور کرایہ کی معلومات پڑھیں|কোটেশন ও ভাড়ার তথ্য পড়ুন|Basahin ang impormasyon sa quote at pag-upa|Angebots- und Mietinformationen lesen|Leggi informazioni su preventivo e noleggio
Design with balloons & fabric|Créer un décor avec ballons et tissu|Diseñar con globos y tela|Criar decoração com balões e tecido|设计气球和布幔装饰|गुब्बारों और कपड़े से डिज़ाइन करें|ਗੁਬਾਰਿਆਂ ਅਤੇ ਕੱਪੜੇ ਨਾਲ ਡਿਜ਼ਾਈਨ ਕਰੋ|صمم بالبالونات والأقمشة|غباروں اور کپڑے سے ڈیزائن کریں|বেলুন ও কাপড় দিয়ে সাজান|Magdisenyo gamit ang lobo at tela|Mit Ballons und Stoff gestalten|Progetta con palloncini e tessuto
Create your own event look. Fabric and balloons are for visual inspiration only. We do not sell or rent decorations.|Créez votre décor. Les tissus et ballons sont uniquement à titre d'inspiration. Nous ne vendons ni ne louons de décorations.|Crea tu decoración. Las telas y globos son solo inspiración visual. No vendemos ni alquilamos decoraciones.|Crie sua decoração. Tecidos e balões servem apenas como inspiração visual. Não vendemos nem alugamos decorações.|创建您的活动布置。布幔和气球仅供视觉参考。我们不出售或出租装饰品。|अपना आयोजन सजाएं। कपड़ा और गुब्बारे केवल दृश्य प्रेरणा के लिए हैं। हम सजावट न बेचते हैं न किराए पर देते हैं।|ਆਪਣਾ ਸਮਾਗਮ ਸਜਾਓ। ਕੱਪੜਾ ਅਤੇ ਗੁਬਾਰੇ ਸਿਰਫ਼ ਦਿੱਖ ਦੀ ਪ੍ਰੇਰਣਾ ਲਈ ਹਨ। ਅਸੀਂ ਸਜਾਵਟ ਵੇਚਦੇ ਜਾਂ ਕਿਰਾਏ ਤੇ ਨਹੀਂ ਦਿੰਦੇ।|ابتكر مظهر مناسبتك. الأقمشة والبالونات للإلهام البصري فقط. لا نبيع ولا نؤجر الزينة.|اپنی تقریب کا ڈیزائن بنائیں۔ کپڑا اور غبارے صرف بصری مثال ہیں۔ ہم سجاوٹ فروخت یا کرایہ پر نہیں دیتے۔|নিজের অনুষ্ঠানের সাজ তৈরি করুন। কাপড় ও বেলুন কেবল দৃশ্যগত অনুপ্রেরণার জন্য। আমরা সাজসজ্জা বিক্রি বা ভাড়া দিই না।|Gumawa ng sariling disenyo. Ang tela at lobo ay inspirasyon lamang. Hindi kami nagbebenta o nagpapaupa ng dekorasyon.|Gestalten Sie Ihr Event. Stoffe und Ballons dienen nur als visuelle Inspiration. Wir verkaufen oder vermieten keine Dekoration.|Crea il tuo allestimento. Tessuti e palloncini sono solo di ispirazione visiva. Non vendiamo né noleggiamo decorazioni.
Fabric draping colour|Couleur du drapé|Color de tela|Cor do tecido|布幔颜色|कपड़े का रंग|ਕੱਪੜੇ ਦਾ ਰੰਗ|لون القماش|کپڑے کا رنگ|কাপড়ের রং|Kulay ng tela|Stofffarbe|Colore del tessuto
No fabric|Sans tissu|Sin tela|Sem tecido|无布幔|बिना कपड़े|ਕੱਪੜਾ ਨਹੀਂ|بدون قماش|بغیر کپڑے|কাপড় নেই|Walang tela|Kein Stoff|Senza tessuto
Balloon arrangement|Disposition des ballons|Arreglo de globos|Arranjo de balões|气球布置|गुब्बारों की सजावट|ਗੁਬਾਰਿਆਂ ਦੀ ਸਜਾਵਟ|ترتيب البالونات|غباروں کی ترتیب|বেলুনের সাজ|Ayos ng lobo|Ballonanordnung|Disposizione palloncini
No balloons|Sans ballons|Sin globos|Sem balões|无气球|बिना गुब्बारे|ਗੁਬਾਰੇ ਨਹੀਂ|بدون بالونات|بغیر غبارے|বেলুন নেই|Walang lobo|Keine Ballons|Senza palloncini
Left-side garland|Guirlande à gauche|Guirnalda izquierda|Guirlanda à esquerda|左侧花环|बाईं ओर माला|ਖੱਬੇ ਪਾਸੇ ਮਾਲਾ|إكليل على اليسار|بائیں طرف مالا|বাম দিকে মালা|Garland sa kaliwa|Girlande links|Ghirlanda a sinistra
Right-side garland|Guirlande à droite|Guirnalda derecha|Guirlanda à direita|右侧花环|दाईं ओर माला|ਸੱਜੇ ਪਾਸੇ ਮਾਲਾ|إكليل على اليمين|دائیں طرف مالا|ডান দিকে মালা|Garland sa kanan|Girlande rechts|Ghirlanda a destra
Two side garlands|Deux guirlandes latérales|Dos guirnaldas laterales|Duas guirlandas laterais|两侧花环|दोनों तरफ माला|ਦੋਵੇਂ ਪਾਸੇ ਮਾਲਾ|إكليلان جانبيان|دونوں طرف مالا|দুই পাশে মালা|Dalawang garland|Zwei seitliche Girlanden|Due ghirlande laterali
Top and side garland|Guirlande en haut et sur le côté|Guirnalda superior y lateral|Guirlanda superior e lateral|顶部和侧面花环|ऊपर और किनारे माला|ਉੱਪਰ ਅਤੇ ਪਾਸੇ ਮਾਲਾ|إكليل علوي وجانبي|اوپر اور سائیڈ مالا|ওপরে ও পাশে মালা|Garland sa itaas at gilid|Girlande oben und seitlich|Ghirlanda superiore e laterale
Choose up to three balloon colours|Choisissez jusqu'à trois couleurs de ballons|Elige hasta tres colores de globos|Escolha até três cores de balões|最多选择三种气球颜色|तीन तक गुब्बारों के रंग चुनें|ਤਿੰਨ ਤੱਕ ਗੁਬਾਰਿਆਂ ਦੇ ਰੰਗ ਚੁਣੋ|اختر حتى ثلاثة ألوان للبالونات|تین تک غباروں کے رنگ منتخب کریں|তিনটি পর্যন্ত বেলুনের রং বাছুন|Pumili ng hanggang tatlong kulay ng lobo|Bis zu drei Ballonfarben wählen|Scegli fino a tre colori dei palloncini
Balloon colour|Couleur du ballon|Color del globo|Cor do balão|气球颜色|गुब्बारे का रंग|ਗੁਬਾਰੇ ਦਾ ਰੰਗ|لون البالون|غبارے کا رنگ|বেলুনের রং|Kulay ng lobo|Ballonfarbe|Colore del palloncino
Clear decorations|Effacer les décorations|Borrar decoraciones|Limpar decorações|清除装饰|सजावट हटाएं|ਸਜਾਵਟ ਹਟਾਓ|أزل الزينة|سجاوٹ ہٹائیں|সাজ সরান|Alisin ang dekorasyon|Dekoration entfernen|Rimuovi decorazioni
Download design preview|Télécharger l'aperçu du décor|Descargar vista previa|Baixar prévia do design|下载设计预览|डिज़ाइन पूर्वावलोकन डाउनलोड करें|ਡਿਜ਼ਾਈਨ ਝਲਕ ਡਾਊਨਲੋਡ ਕਰੋ|نزّل معاينة التصميم|ڈیزائن کا پیش منظر ڈاؤن لوڈ کریں|ডিজাইনের পূর্বরূপ ডাউনলোড করুন|I-download ang design preview|Designvorschau herunterladen|Scarica anteprima del design
Edit event design|Modifier le décor|Editar diseño del evento|Editar design do evento|编辑活动设计|आयोजन डिज़ाइन बदलें|ਸਮਾਗਮ ਡਿਜ਼ਾਈਨ ਬਦਲੋ|عدّل تصميم المناسبة|تقریب کا ڈیزائن بدلیں|অনুষ্ঠানের ডিজাইন সম্পাদনা করুন|I-edit ang disenyo|Eventdesign bearbeiten|Modifica design evento
Metallic Gold|Or métallisé|Dorado metálico|Dourado metálico|金属金|धातुई सोना|ਮੈਟਲਿਕ ਸੋਨਾ|ذهبي معدني|دھاتی سنہری|মেটালিক সোনালি|Metallic gold|Metallic-Gold|Oro metallizzato
Metallic Silver|Argent métallisé|Plateado metálico|Prata metálica|金属银|धातुई चांदी|ਮੈਟਲਿਕ ਚਾਂਦੀ|فضي معدني|دھاتی چاندی|মেটালিক রুপালি|Metallic silver|Metallic-Silber|Argento metallizzato
Rose Gold|Or rose|Oro rosa|Ouro rosé|玫瑰金|रोज़ गोल्ड|ਰੋਜ਼ ਗੋਲਡ|ذهبي وردي|روز گولڈ|রোজ গোল্ড|Rose gold|Roségold|Oro rosa
None|Aucun|Ninguno|Nenhum|无|कोई नहीं|ਕੋਈ ਨਹੀਂ|لا شيء|کوئی نہیں|কিছুই নয়|Wala|Keine|Nessuno
Visual inspiration only|Inspiration visuelle uniquement|Solo inspiración visual|Apenas inspiração visual|仅供视觉参考|केवल दृश्य प्रेरणा|ਸਿਰਫ਼ ਦਿੱਖ ਦੀ ਪ੍ਰੇਰਣਾ|للإلهام البصري فقط|صرف بصری مثال|কেবল দৃশ্যগত অনুপ্রেরণা|Inspirasyon lamang|Nur visuelle Inspiration|Solo ispirazione visiva
Customize event design|Personnaliser le décor|Personalizar el diseño|Personalizar decoração|自定义活动设计|आयोजन डिज़ाइन करें|ਸਮਾਗਮ ਡਿਜ਼ਾਈਨ ਬਣਾਓ|خصص تصميم المناسبة|تقریب کا ڈیزائن بنائیں|অনুষ্ঠানের ডিজাইন করুন|I-customize ang disenyo|Eventdesign gestalten|Personalizza l'allestimento
Search decorations|Rechercher des décorations|Buscar decoraciones|Pesquisar decorações|搜索装饰|सजावट खोजें|ਸਜਾਵਟ ਖੋਜੋ|ابحث عن الزينة|سجاوٹ تلاش کریں|সাজসজ্জা খুঁজুন|Maghanap ng dekorasyon|Dekoration suchen|Cerca decorazioni
Drapery|Drapé|Cortinaje|Cortinas|布幔|पर्दे|ਪਰਦੇ|الستائر|پردے|পর্দা|Drapery|Vorhänge|Tendaggi
Drapery style|Style de drapé|Estilo de cortinaje|Estilo de cortina|布幔款式|पर्दे का प्रकार|ਪਰਦੇ ਦੀ ਸ਼ੈਲੀ|نمط الستائر|پردے کا انداز|পর্দার ধরন|Uri ng drapery|Vorhangstil|Stile dei tendaggi
Pleated satin|Satin plissé|Satén plisado|Cetim plissado|褶皱缎面|प्लीटेड साटन|ਪਲੀਟਿਡ ਸਾਟਿਨ|ساتان مطوي|پلیٹڈ ساٹن|ভাঁজ করা সাটিন|Pleated satin|Plissierter Satin|Raso plissettato
Velvet|Velours|Terciopelo|Veludo|天鹅绒|मखमल|ਮਖਮਲ|مخمل|مخمل|মখমল|Velvet|Samt|Velluto
Sheer voile|Voilage transparent|Velo transparente|Voil transparente|透明薄纱|पारदर्शी वॉयल|ਪਾਰਦਰਸ਼ੀ ਵੌਇਲ|فوال شفاف|شفاف وائل|স্বচ্ছ ভয়েল|Sheer voile|Transparenter Voile|Voile trasparente
Swag drapery|Drapé festonné|Cortinaje festoneado|Drapeado festonado|垂幔|झूलता पर्दा|ਲਟਕਦਾ ਪਰਦਾ|ستائر متدلية|جھولتا پردہ|ঝুলন্ত পর্দা|Swag drapery|Schaldrappierung|Tendaggio a festone
Side curtains|Rideaux latéraux|Cortinas laterales|Cortinas laterais|侧帘|किनारे के पर्दे|ਪਾਸੇ ਦੇ ਪਰਦੇ|ستائر جانبية|سائیڈ کے پردے|পাশের পর্দা|Mga kurtina sa gilid|Seitenvorhänge|Tende laterali
Balloons|Ballons|Globos|Balões|气球|गुब्बारे|ਗੁਬਾਰੇ|بالونات|غبارے|বেলুন|Mga lobo|Ballons|Palloncini
Flowers|Fleurs|Flores|Flores|鲜花|फूल|ਫੁੱਲ|زهور|پھول|ফুল|Mga bulaklak|Blumen|Fiori
Flower type|Type de fleur|Tipo de flor|Tipo de flor|花卉种类|फूल का प्रकार|ਫੁੱਲ ਦੀ ਕਿਸਮ|نوع الزهور|پھول کی قسم|ফুলের ধরন|Uri ng bulaklak|Blumenart|Tipo di fiore
Flower colour|Couleur des fleurs|Color de las flores|Cor das flores|花卉颜色|फूल का रंग|ਫੁੱਲ ਦਾ ਰੰਗ|لون الزهور|پھول کا رنگ|ফুলের রং|Kulay ng bulaklak|Blumenfarbe|Colore dei fiori
Flower placement|Emplacement des fleurs|Ubicación de flores|Posição das flores|花卉位置|फूलों का स्थान|ਫੁੱਲਾਂ ਦੀ ਥਾਂ|موضع الزهور|پھولوں کی جگہ|ফুলের অবস্থান|Posisyon ng bulaklak|Blumenposition|Posizione dei fiori
No flowers|Sans fleurs|Sin flores|Sem flores|无花卉|बिना फूल|ਫੁੱਲ ਨਹੀਂ|بدون زهور|بغیر پھول|ফুল নেই|Walang bulaklak|Keine Blumen|Senza fiori
Roses|Roses|Rosas|Rosas|玫瑰|गुलाब|ਗੁਲਾਬ|ورود|گلاب|গোলাপ|Mga rosas|Rosen|Rose
Hydrangeas|Hortensias|Hortensias|Hortênsias|绣球花|हाइड्रेंजिया|ਹਾਈਡ੍ਰੇਂਜੀਆ|كوبية|ہائیڈرینجیا|হাইড্রেঞ্জা|Hydrangeas|Hortensien|Ortensie
Peonies|Pivoines|Peonías|Peônias|牡丹|पियोनी|ਪੀਓਨੀ|فاوانيا|پیونی|পিওনি|Peonies|Pfingstrosen|Peonie
Orchids|Orchidées|Orquídeas|Orquídeas|兰花|ऑर्किड|ਆਰਕਿਡ|أوركيد|آرکڈ|অর্কিড|Mga orchid|Orchideen|Orchidee
Daisies|Marguerites|Margaritas|Margaridas|雏菊|डेज़ी|ਡੇਜ਼ੀ|أقحوان|ڈیزی|ডেইজি|Daisies|Gänseblümchen|Margherite
Greenery|Feuillage|Follaje|Folhagem|绿叶|हरियाली|ਹਰਿਆਲੀ|خضرة|سبزہ|সবুজ পাতা|Mga dahon|Grünpflanzen|Fogliame
Pampas grass|Herbe de la pampa|Hierba de la pampa|Capim dos pampas|蒲苇|पम्पास घास|ਪੰਪਾਸ ਘਾਹ|عشب البامباس|پامپاس گھاس|পাম্পাস ঘাস|Pampas grass|Pampasgras|Erba della pampa
Tulips|Tulipes|Tulipanes|Tulipas|郁金香|ट्यूलिप|ਟਿਊਲਿਪ|توليب|ٹیولپ|টিউলিপ|Mga tulip|Tulpen|Tulipani
Sunflowers|Tournesols|Girasoles|Girassóis|向日葵|सूरजमुखी|ਸੂਰਜਮੁਖੀ|عباد الشمس|سورج مکھی|সূর্যমুখী|Sunflowers|Sonnenblumen|Girasoli
Ornaments|Ornements|Adornos|Enfeites|装饰品|सजावटी वस्तुएँ|ਸਜਾਵਟਾਂ|زينة|آرائش|অলংকার|Mga palamuti|Ornamente|Ornamenti
Ornament type|Type d'ornement|Tipo de adorno|Tipo de enfeite|装饰品种类|सजावट का प्रकार|ਸਜਾਵਟ ਦੀ ਕਿਸਮ|نوع الزينة|آرائش کی قسم|অলংকারের ধরন|Uri ng palamuti|Ornamentart|Tipo di ornamento
Ornament colour|Couleur de l'ornement|Color del adorno|Cor do enfeite|装饰品颜色|सजावट का रंग|ਸਜਾਵਟ ਦਾ ਰੰਗ|لون الزينة|آرائش کا رنگ|অলংকারের রং|Kulay ng palamuti|Ornamentfarbe|Colore dell'ornamento
Ornament placement|Emplacement des ornements|Ubicación de adornos|Posição dos enfeites|装饰品位置|सजावट का स्थान|ਸਜਾਵਟ ਦੀ ਥਾਂ|موضع الزينة|آرائش کی جگہ|অলংকারের অবস্থান|Posisyon ng palamuti|Ornamentposition|Posizione ornamentale
No ornaments|Sans ornements|Sin adornos|Sem enfeites|无装饰品|बिना सजावट|ਸਜਾਵਟ ਨਹੀਂ|بدون زينة|بغیر آرائش|অলংকার নেই|Walang palamuti|Keine Ornamente|Senza ornamenti
Tropical leaves|Feuilles tropicales|Hojas tropicales|Folhas tropicais|热带叶片|उष्णकटिबंधीय पत्ते|ਗਰਮ ਖੇਤਰ ਦੇ ਪੱਤੇ|أوراق استوائية|استوائی پتے|গ্রীষ্মমণ্ডলীয় পাতা|Mga tropikal na dahon|Tropische Blätter|Foglie tropicali
Butterflies|Papillons|Mariposas|Borboletas|蝴蝶|तितलियाँ|ਤਿਤਲੀਆਂ|فراشات|تتلیاں|প্রজাপতি|Paru-paro|Schmetterlinge|Farfalle
Stars|Étoiles|Estrellas|Estrelas|星星|सितारे|ਤਾਰੇ|نجوم|ستارے|তারা|Mga bituin|Sterne|Stelle
Hanging ornaments|Ornements suspendus|Adornos colgantes|Enfeites suspensos|悬挂装饰|लटकती सजावट|ਲਟਕਦੀ ਸਜਾਵਟ|زينة معلقة|لٹکتی آرائش|ঝুলন্ত অলংকার|Nakasabit na palamuti|Hängende Ornamente|Ornamenti sospesi
Decorative bows|Nœuds décoratifs|Lazos decorativos|Laços decorativos|装饰蝴蝶结|सजावटी बो|ਸਜਾਵਟੀ ਬੋ|فيونكات|آرائشی ربن|সাজানো বো|Mga pandekorasyong bow|Dekoschleifen|Fiocchi decorativi
Fairy lights|Guirlandes lumineuses|Luces de hadas|Luzes decorativas|彩灯串|झिलमिल लाइट|ਝਿਲਮਿਲ ਲਾਈਟਾਂ|أضواء زينة|جھلمل روشنیاں|ফেয়ারি লাইট|Fairy lights|Lichterketten|Luci decorative
Feathers|Plumes|Plumas|Penas|羽毛|पंख|ਖੰਭ|ريش|پر|পালক|Mga balahibo|Federn|Piume
Ribbons|Rubans|Cintas|Fitas|丝带|रिबन|ਰਿਬਨ|شرائط|ربن|ফিতা|Mga laso|Bänder|Nastri
Lanterns|Lanternes|Faroles|Lanternas|灯笼|लालटेन|ਲਾਲਟੈਨ|فوانيس|لالٹین|লণ্ঠন|Mga parol|Laternen|Lanterne
Both sides|Deux côtés|Ambos lados|Ambos os lados|两侧|दोनों ओर|ਦੋਵੇਂ ਪਾਸੇ|الجانبان|دونوں طرف|দুই পাশে|Magkabilang gilid|Beide Seiten|Entrambi i lati
Left side|Côté gauche|Lado izquierdo|Lado esquerdo|左侧|बाईं ओर|ਖੱਬੇ ਪਾਸੇ|الجانب الأيسر|بائیں طرف|বাম পাশে|Kaliwang gilid|Linke Seite|Lato sinistro
Right side|Côté droit|Lado derecho|Lado direito|右侧|दाईं ओर|ਸੱਜੇ ਪਾਸੇ|الجانب الأيمن|دائیں طرف|ডান পাশে|Kanang gilid|Rechte Seite|Lato destro
Top corners|Coins supérieurs|Esquinas superiores|Cantos superiores|顶部两角|ऊपरी कोने|ਉੱਪਰਲੇ ਕੋਨੇ|الزوايا العلوية|اوپری کونے|উপরের কোণ|Mga sulok sa itaas|Obere Ecken|Angoli superiori
Automatic design|Design automatique|Diseño automático|Design automático|自动设计|स्वचालित डिज़ाइन|ਆਟੋਮੈਟਿਕ ਡਿਜ਼ਾਈਨ|تصميم تلقائي|خودکار ڈیزائن|স্বয়ংক্রিয় ডিজাইন|Awtomatikong disenyo|Automatisches Design|Design automatico
Style it for me|Créer mon décor|Diseña por mí|Crie meu estilo|为我设计|मेरे लिए डिज़ाइन करें|ਮੇਰੇ ਲਈ ਡਿਜ਼ਾਈਨ ਕਰੋ|صمم لي|میرے لیے ڈیزائن کریں|আমার জন্য ডিজাইন করুন|Idisenyo para sa akin|Für mich gestalten|Crea il mio stile
Try another design|Essayer un autre décor|Probar otro diseño|Experimentar outro design|尝试另一种设计|दूसरा डिज़ाइन आज़माएं|ਹੋਰ ਡਿਜ਼ਾਈਨ ਅਜ਼ਮਾਓ|جرّب تصميماً آخر|دوسرا ڈیزائن آزمائیں|অন্য ডিজাইন চেষ্টা করুন|Subukan ang ibang disenyo|Anderes Design ausprobieren|Prova un altro design
Not sure what to choose? Get a coordinated look for your selected equipment.|Vous hésitez ? Obtenez un décor assorti au matériel choisi.|¿No sabes qué elegir? Obtén un diseño coordinado para el equipo seleccionado.|Não sabe o que escolher? Crie uma decoração harmoniosa para o equipamento escolhido.|不确定如何选择？为所选设备生成协调搭配。|क्या चुनें समझ नहीं आ रहा? अपने चुने उपकरण के लिए मेल खाता डिज़ाइन पाएं।|ਕੀ ਚੁਣਨਾ ਹੈ ਪਤਾ ਨਹੀਂ? ਚੁਣੇ ਸਾਮਾਨ ਲਈ ਮੇਲ ਖਾਂਦਾ ਡਿਜ਼ਾਈਨ ਲਓ।|لا تعرف ماذا تختار؟ احصل على تصميم متناسق للمعدات المختارة.|انتخاب میں الجھن ہے؟ منتخب سامان کے لیے ہم آہنگ ڈیزائن حاصل کریں۔|কী বাছবেন বুঝতে পারছেন না? নির্বাচিত সরঞ্জামের জন্য মানানসই ডিজাইন পান।|Hindi sigurado sa pipiliin? Kumuha ng tugmang disenyo para sa kagamitan.|Unsicher bei der Auswahl? Erhalten Sie ein abgestimmtes Design für Ihre Ausstattung.|Non sai cosa scegliere? Ottieni un design coordinato per l'attrezzatura scelta.
Event occasion|Type d'événement|Tipo de evento|Tipo de evento|活动类型|आयोजन का प्रकार|ਸਮਾਗਮ ਦੀ ਕਿਸਮ|نوع المناسبة|تقریب کی قسم|অনুষ্ঠানের ধরন|Uri ng okasyon|Veranstaltungsanlass|Tipo di evento
Any occasion|Toute occasion|Cualquier ocasión|Qualquer ocasião|任何场合|कोई भी अवसर|ਕੋਈ ਵੀ ਸਮਾਗਮ|أي مناسبة|کوئی بھی تقریب|যেকোনো অনুষ্ঠান|Anumang okasyon|Jeder Anlass|Ogni occasione
Wedding|Mariage|Boda|Casamento|婚礼|शादी|ਵਿਆਹ|زفاف|شادی|বিয়ে|Kasal|Hochzeit|Matrimonio
Birthday|Anniversaire|Cumpleaños|Aniversário|生日|जन्मदिन|ਜਨਮਦਿਨ|عيد ميلاد|سالگرہ|জন্মদিন|Kaarawan|Geburtstag|Compleanno
Baby shower|Fête prénatale|Baby shower|Chá de bebê|迎婴派对|बेबी शावर|ਬੇਬੀ ਸ਼ਾਵਰ|استقبال مولود|بیبی شاور|বেবি শাওয়ার|Baby shower|Babyparty|Baby shower
Corporate event|Événement d'entreprise|Evento corporativo|Evento corporativo|企业活动|कॉर्पोरेट आयोजन|ਕਾਰਪੋਰੇਟ ਸਮਾਗਮ|مناسبة شركات|کارپوریٹ تقریب|কর্পোরেট অনুষ্ঠান|Corporate event|Firmenveranstaltung|Evento aziendale
Graduation|Remise des diplômes|Graduación|Formatura|毕业典礼|स्नातक समारोह|ਗ੍ਰੈਜੂਏਸ਼ਨ|تخرج|گریجویشن|স্নাতক অনুষ্ঠান|Graduation|Abschlussfeier|Laurea
Holiday celebration|Fête de fin d'année|Celebración festiva|Celebração festiva|节日庆典|त्योहार का उत्सव|ਤਿਉਹਾਰ ਦਾ ਸਮਾਗਮ|احتفال بالأعياد|تہوار کی تقریب|উৎসব উদযাপন|Pagdiriwang ng holiday|Festtagsfeier|Celebrazione festiva
Royal Emerald & Gold|Émeraude royale et or|Esmeralda real y oro|Esmeralda real e dourado|皇家祖母绿与金色|रॉयल पन्ना और सोना|ਰੌਇਲ ਪੰਨਾ ਅਤੇ ਸੋਨਾ|زمرد ملكي وذهبي|شاہی زمرد اور سنہری|রয়্যাল পান্না ও সোনালি|Royal emerald at gold|Königliches Smaragdgrün und Gold|Smeraldo reale e oro
Ivory & Champagne|Ivoire et champagne|Marfil y champán|Marfim e champanhe|象牙白与香槟色|आइवरी और शैम्पेन|ਆਈਵਰੀ ਅਤੇ ਸ਼ੈਂਪੇਨ|عاجي وشامبانيا|آئیوری اور شیمپین|আইভরি ও শ্যাম্পেন|Ivory at champagne|Elfenbein und Champagner|Avorio e champagne
Blush Romance|Romance poudrée|Romance rosa|Romance rosa|淡粉浪漫|गुलाबी रोमांस|ਗੁਲਾਬੀ ਰੋਮਾਂਸ|رومانسية وردية|گلابی رومان|গোলাপি রোমান্স|Blush romance|Puderrosa-Romantik|Romanticismo rosa
Midnight & Gold|Minuit et or|Medianoche y oro|Meia-noite e dourado|午夜黑与金色|आधी रात और सोना|ਅੱਧੀ ਰਾਤ ਅਤੇ ਸੋਨਾ|أسود منتصف الليل وذهبي|آدھی رات اور سنہری|মধ্যরাত ও সোনালি|Midnight at gold|Mitternacht und Gold|Mezzanotte e oro
Garden Elegance|Élégance du jardin|Elegancia de jardín|Elegância do jardim|花园雅致|बगीचे की सुंदरता|ਬਾਗ਼ ਦੀ ਸੁੰਦਰਤਾ|أناقة الحديقة|باغ کی خوبصورتی|বাগানের আভিজাত্য|Eleganteng hardin|Garteneleganz|Eleganza del giardino
Blue & Silver|Bleu et argent|Azul y plata|Azul e prata|蓝色与银色|नीला और चांदी|ਨੀਲਾ ਅਤੇ ਚਾਂਦੀ|أزرق وفضي|نیلا اور چاندی|নীল ও রুপালি|Blue at silver|Blau und Silber|Blu e argento
Lavender Dream|Rêve lavande|Sueño lavanda|Sonho lavanda|薰衣草之梦|लैवेंडर सपना|ਲੈਵੈਂਡਰ ਸੁਪਨਾ|حلم اللافندر|لیونڈر خواب|ল্যাভেন্ডার স্বপ্ন|Lavender dream|Lavendeltraum|Sogno lavanda
Terracotta & Cream|Terracotta et crème|Terracota y crema|Terracota e creme|陶土色与奶油色|टेराकोटा और क्रीम|ਟੈਰਾਕੋਟਾ ਅਤੇ ਕਰੀਮ|تيراكوتا وكريمي|ٹیراکوٹا اور کریم|টেরাকোটা ও ক্রিম|Terracotta at cream|Terrakotta und Creme|Terracotta e crema
Ruby Celebration|Célébration rubis|Celebración rubí|Celebração rubi|红宝石庆典|माणिक उत्सव|ਰੂਬੀ ਜਸ਼ਨ|احتفال ياقوتي|یاقوتی جشن|রুবি উদযাপন|Ruby celebration|Rubinfeier|Celebrazione rubino
Winter White & Silver|Blanc hivernal et argent|Blanco invernal y plata|Branco de inverno e prata|冬日白与银色|सर्दियों का सफेद और चांदी|ਸਰਦੀਆਂ ਦਾ ਚਿੱਟਾ ਅਤੇ ਚਾਂਦੀ|أبيض شتوي وفضي|سردیوں کا سفید اور چاندی|শীতকালীন সাদা ও রুপালি|Winter white at silver|Winterweiß und Silber|Bianco invernale e argento
Sunshine Celebration|Célébration ensoleillée|Celebración soleada|Celebração ensolarada|阳光庆典|धूप का उत्सव|ਧੁੱਪ ਦਾ ਜਸ਼ਨ|احتفال مشمس|دھوپ بھرا جشن|রৌদ্রোজ্জ্বল উদযাপন|Sunshine celebration|Sonnenscheinfeier|Celebrazione solare
Modern Monochrome|Monochrome moderne|Monocromo moderno|Monocromático moderno|现代单色|आधुनिक मोनोक्रोम|ਆਧੁਨਿਕ ਮੋਨੋਕ੍ਰੋਮ|أحادي اللون عصري|جدید یک رنگ|আধুনিক একরঙা|Modern monochrome|Modernes Monochrom|Monocromatico moderno
`;
const dictionaries = Object.fromEntries(codes.map(c=>[c,new Map()]));
for(const row of rows.trim().split('\n')){
 const [key,...values]=row.split('|'); 
 if(values.length!==codes.length){console.warn('Invalid translation row',key);continue;}
 codes.forEach((c,i)=>dictionaries[c].set(key.toLowerCase(),values[i]));
}
const escapeRegex=s=>s.replace(/[.*+?^${}()|[\]\\]/g,'\\$&');
const keys=[...dictionaries.fr.keys()].sort((a,b)=>b.length-a.length);
const pattern=new RegExp('(^|[^a-zA-Z])('+keys.map(escapeRegex).join('|')+')(?=$|[^a-zA-Z])','gi');
let current='en';
try {const saved=localStorage.getItem('tdot-language');if(Object.hasOwn(languages,saved))current=saved;}catch{}
const sourceNodes=new WeakMap(),sourceAttributes=new WeakMap();
function translate(value,locale=current){
 if(locale==='en'||!dictionaries[locale]||!value)return value;
 const trim=value.trim(),dict=dictionaries[locale];
 if(!trim)return value;
 const exact=dict.get(trim.toLowerCase());
 if(exact)return value.replace(trim,()=>exact);
 // Localize short compound labels (prices, sizes, options and product names).
 if(trim.length<=105) return value.replace(pattern,(_,prefix,term)=>prefix+(dict.get(term.toLowerCase())||term));
 return value;
}
const excluded='script, style, noscript, textarea, input, [contenteditable], [data-no-translate], .notranslate';
function eligible(el){return el&&!el.closest(excluded);}
function updateText(node){
 if(!eligible(node.parentElement))return;
 const old=sourceNodes.get(node),value=node.nodeValue;
 const original=old&&old.rendered===value?old.original:value;
 const parent=node.parentElement;
 if(parent.tagName==='OPTION'&&!parent.hasAttribute('value'))parent.setAttribute('value',parent.value);
 const rendered=translate(original);
 sourceNodes.set(node,{original,rendered});
 if(value!==rendered)node.nodeValue=rendered;
}
function updateAttributes(el){
 if(!eligible(el))return;
 let state=sourceAttributes.get(el)||{};
 for(const key of ['aria-label','title','alt','placeholder']){
  const value=el.getAttribute(key);if(value===null){delete state[key];continue;}
  const original=state[key]&&state[key].rendered===value?state[key].original:value;
  const rendered=translate(original);
  state[key]={original,rendered};
  if(value!==rendered)el.setAttribute(key,rendered);
 }
 sourceAttributes.set(el,state);
}
let observer,queued=false,picker,note;
function render(){
 if(observer)observer.disconnect();
 document.documentElement.lang=current;
 const walker=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT);
 let node;while((node=walker.nextNode()))updateText(node);
 for(const el of document.querySelectorAll('[aria-label],[title],[alt],[placeholder]'))updateAttributes(el);
 if(picker){picker.value=current;picker.setAttribute('aria-label',translate('Language')); }
 if(note){note.textContent=translate('Some detailed descriptions, policies and documents may remain in English.');note.hidden=current==='en';note.dir='auto';}
 if(observer)observer.observe(document.body,{subtree:true,childList:true,characterData:true});
}
function schedule(){if(!queued){queued=true;requestAnimationFrame(()=>{queued=false;render();});}}
function setLanguage(code){
 if(!Object.hasOwn(languages,code))return;
 current=code;try{localStorage.setItem('tdot-language',code);}catch{}
 render();
}
function init(){
 const header=document.querySelector('header');if(!header)return;
 const container=document.createElement('div');container.className='language-control';container.dataset.noTranslate='true';
 const icon=document.createElement('span');icon.textContent='🌐';icon.setAttribute('aria-hidden','true');
 picker=document.createElement('select');picker.id='site-language';picker.setAttribute('aria-label','Language');
 for(const [code,name] of Object.entries(languages)){const option=document.createElement('option');option.value=code;option.textContent=name;option.lang=code;picker.append(option);}
 picker.addEventListener('change',()=>setLanguage(picker.value));container.append(icon,picker);header.append(container);
 note=document.createElement('p');note.className='language-disclaimer';note.dataset.noTranslate='true';note.hidden=true;header.after(note);
 observer=new MutationObserver(schedule);render();
}
window.TDotLang={translate,setLanguage, get language(){return current;},original:node=>sourceNodes.get(node)?.original||node.nodeValue};
if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',init,{once:true});else init();
})();
