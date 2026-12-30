// « C'est quoi ? » : une phrase par ingrédient, affichée par l'appui long (courses et recettes).
// Une ligne = « noms | séparés | par | des barres : texte ». Accents, majuscules et pluriels ignorés.
// Le nom doit commencer le libellé (après « filets de », « feuilles de »…). S'il est suivi de « de »,
// « au » ou « en poudre », l'ingrédient a sans doute changé de nature (beurre / beurre de pomme) :
// on n'affiche rien, sauf si le nom finit par « * ».
const TXT = `
sel et poivre : Sel fin et poivre moulu, à doser selon votre goût.
sel|sel de table : Sel fin de cuisine.
gros sel|sel casher|sel kasher : Sel en gros cristaux, pour l'eau de cuisson ou pour saler une viande.
sel de mer|fleur de sel : Sel obtenu par évaporation de l'eau de mer.
sel assaisonne|sel d ail|sel d oignon|sel de celeri : Sel fin mélangé à des aromates en poudre. Salez moins le reste du plat.
poivre|poivre noir|poivre en grain|poivre au citron|poivre assaisonne : Épice piquante, plus parfumée quand elle est moulue au dernier moment.
poivre blanc : Poivre débarrassé de son enveloppe : discret dans les sauces claires.
poivre de cayenne|piment de cayenne : Piment rouge séché et moulu, très fort. Une pincée suffit.
sucre|sucre blanc|sucre en poudre : Sucre blanc classique.
sucre glace : Sucre broyé très fin, pour les glaçages et les crèmes.
cassonade|sucre roux|sucre brun : Sucre roux au goût léger de caramel.
sucre a la cannelle : Sucre mélangé à de la cannelle moulue.
sucre de palme : Sucre tiré de la sève de palmier, au goût de caramel. À défaut : cassonade.
edulcorant* : Poudre ou liquide au goût sucré, qui remplace le sucre.
miel : Produit sucré et liquide fabriqué par les abeilles.
sirop d erable : Sève d'érable réduite en sirop, spécialité du Canada.
sirop de glucose|sirop de mai : Sirop épais et incolore qui garde les desserts moelleux. À défaut : golden syrup ou miel doux.
golden syrup : Sirop de sucre anglais, doré et épais. À défaut : miel doux.
sirop de chocolat : Sauce sucrée au cacao, pour les glaces et le lait.
melasse : Sirop noir et épais issu du raffinage du sucre, au goût de réglisse.
beurre|beurre doux|beurre sale : Matière grasse issue de la crème du lait.
beurre de cacahuete* : Pâte à tartiner de cacahuètes grillées et broyées.
beurre de pomme : Compote de pommes épicée et très réduite, à tartiner. Ne contient pas de beurre.
ghee : Beurre clarifié indien : il supporte bien la cuisson à feu vif.
margarine : Matière grasse à base d'huiles végétales, utilisée comme le beurre.
graisse vegetale|shortening : Graisse végétale solide et sans goût (type Végétaline), pour les pâtes et la friture.
saindoux : Graisse de porc fondue, blanche et solide.
graisse de bacon : Graisse rendue par le bacon à la cuisson.
farine|farine de ble : Farine de blé blanche, type T45 ou T55.
farine complete : Farine de blé moulue avec son enveloppe, plus riche en fibres (T150).
farine de force|farine a pain : Farine riche en gluten, pour le pain et la brioche. Cherchez « farine de gruau » ou T45 à pain.
farine a levure incorporee|farine auto levante : Farine déjà mélangée à de la levure chimique (« farine à gâteaux »).
farine sans gluten : Mélange de farines sans blé (riz, maïs, fécules) qui remplace la farine classique.
farine de matza : Pain azyme réduit en poudre. À défaut : chapelure fine ou crackers nature mixés.
farine de riz : Riz moulu très fin, sans gluten.
farine de seigle : Farine brune au goût rustique, pour les pains denses.
farine d epeautre : Farine d'un blé ancien, au léger goût de noisette.
farine de pois chiche : Farine jaune sans gluten, utilisée pour la socca et les beignets indiens.
farine de sarrasin : Farine grise au goût de noisette, celle des galettes bretonnes.
farine de mai* : Maïs moulu finement. La « masa harina » sert à faire les tortillas mexicaines.
fecule de mai|maizena : Poudre blanche très fine (type Maïzena) qui épaissit sauces et crèmes.
fecule de pomme de terre : Poudre blanche qui épaissit les sauces et allège les gâteaux.
fecule de tapioca|tapioca : Amidon tiré du manioc, en poudre ou en petites perles, qui épaissit les desserts.
semoule de mai|polenta : Maïs concassé, la base de la polenta et du pain de maïs.
semoule : Blé dur concassé.
boulgour : Blé précuit et concassé, la base du taboulé libanais.
couscous : Fine semoule de blé roulée et précuite, prête en 5 minutes.
quinoa : Petites graines d'Amérique du Sud, sans gluten, cuites comme du riz.
orge : Céréale en petits grains ronds. « Perlé » : débarrassé de son enveloppe, donc plus rapide à cuire.
flocon d avoine|avoine : Grains d'avoine aplatis, pour le porridge, le granola et les biscuits.
son d avoine|son de ble|son : Enveloppe du grain de céréale, très riche en fibres.
germe de ble : Cœur du grain de blé en petites paillettes, au goût de noisette.
gluten de ble|gluten : Protéine du blé en poudre, qui rend la pâte à pain plus élastique.
levure chimique : Poudre blanche en sachet qui fait gonfler les gâteaux au four. Différente de la levure de boulanger.
levure de boulanger*|levure|levure seche|levure active : Levure vivante qui fait lever le pain et la brioche. Différente de la levure chimique.
levure maltee : Paillettes jaunes au goût de fromage, à parsemer sur les plats.
levain : Pâte de farine et d'eau fermentée, qui fait lever le pain.
bicarbonate : Poudre blanche qui fait gonfler les pâtes contenant un ingrédient acide.
creme de tartre : Poudre blanche acide qui stabilise les blancs en neige. À défaut : quelques gouttes de citron.
gomme xanthane : Poudre épaississante, qui remplace le gluten dans les pâtes sans gluten.
gelatine* : Poudre ou feuilles qui font prendre crèmes et gelées en refroidissant.
gelee a la fraise|gelee a l orange|gelee au citron : Poudre sucrée et parfumée (type Jell-O) à dissoudre dans l'eau : elle prend en dessert gélifié.
pectine* : Gélifiant naturel des fruits, qui fait prendre les confitures.
oeuf|oeuf dur|gros oeuf : Œuf de poule.
blanc d oeuf : Partie transparente de l'œuf, celle qu'on monte en neige.
jaune d oeuf : Partie jaune de l'œuf, qui lie les sauces et les crèmes.
substitut d oeuf : Préparation liquide ou en poudre qui remplace les œufs.
lait|lait entier|lait ecreme|lait demi ecreme : Lait de vache. L'entier est le plus crémeux.
lait ribot|babeurre : Lait fermenté un peu acide, vendu près du lait. À défaut : lait + un filet de citron, 10 minutes de repos.
lait concentre non sucre|lait evapore : Lait épaissi en boîte, sans sucre ajouté. À ne pas confondre avec le lait concentré sucré.
lait concentre sucre : Lait épais et très sucré, en boîte ou en tube.
lait en poudre : Lait séché, à mélanger à l'eau ou directement dans la pâte.
lait de coco : Liquide blanc et crémeux tiré de la chair de noix de coco, en boîte.
lait de soja*|lait d amande : Boisson végétale qui remplace le lait.
lait de poule : Boisson de Noël au lait, aux œufs et au sucre, parfumée à la muscade.
creme liquide|creme liquide entiere : Crème fluide à 30 % de matière grasse, qui peut se monter en chantilly.
creme liquide legere : Crème fluide allégée. Elle ne monte pas en chantilly.
creme fraiche : Crème épaisse légèrement acide.
creme aigre : Crème épaisse et acidulée (sour cream). À défaut : crème fraîche avec un peu de citron.
creme fouettee : Crème battue et sucrée, type chantilly.
creme fouettee surgelee : Crème fouettée toute prête (type Cool Whip). À défaut : chantilly bien ferme.
creme de coco : Partie épaisse et grasse du lait de coco.
creme de guimauve : Pâte à tartiner blanche et très sucrée, au goût de guimauve (type Fluff).
yaourt|yaourt nature|yaourt vanille : Lait fermenté, en pot.
yaourt grec : Yaourt égoutté, plus épais et plus crémeux.
fromage|fromage light : Fromage au choix : un fromage à pâte dure qui fond bien convient en général.
parmesan : Fromage italien dur et salé, à râper.
pecorino romano|pecorino : Fromage italien de brebis, dur et bien salé. À défaut : parmesan.
asiago : Fromage italien de vache au goût de noisette. À défaut : parmesan jeune.
cheddar : Fromage anglais à pâte ferme, souvent orange, qui fond très bien.
melange cheddar et monterey jack : Mélange de deux fromages râpés qui fondent bien. À défaut : cheddar et mozzarella.
monterey jack* : Fromage américain doux et fondant. À défaut : gouda jeune ou mozzarella.
velveeta : Fromage fondu américain en bloc, très coulant. À défaut : cheddar à burger en tranches.
mozzarella : Fromage italien doux, qui file en fondant.
fromage frais : Fromage à tartiner nature, doux et crémeux (type Philadelphia ou St Môret).
cottage cheese : Fromage frais en petits grains, peu gras.
ricotta : Fromage frais italien, doux et un peu granuleux.
mascarpone : Crème italienne très épaisse, celle du tiramisu.
feta : Fromage grec de brebis en saumure, friable et salé.
fromage de chevre : Fromage au lait de chèvre, frais ou affiné.
bleu|gorgonzola|roquefort|fromage roquefort : Fromage à moisissures bleues, au goût marqué.
emmental|gruyere : Fromage à pâte pressée au goût de noisette, qui gratine bien.
provolone : Fromage italien à pâte ferme et filante. À défaut : mozzarella ou scamorza.
gouda : Fromage hollandais à pâte ferme, doux et fondant.
brie : Fromage à pâte molle et à croûte blanche.
fontina : Fromage italien du Val d'Aoste, très fondant. À défaut : raclette ou comté jeune.
munster : La version américaine est un fromage doux et fondant, bien moins fort que le munster d'Alsace.
boursin : Fromage frais à tartiner, à l'ail et aux fines herbes.
sauce au fromage : Sauce crémeuse au fromage fondu.
tofu : Bloc blanc à base de lait de soja caillé, riche en protéines. Le ferme se poêle bien.
tempeh : Galette de graines de soja fermentées, ferme, au goût de champignon.
proteine de soja texturee : Petits morceaux secs de soja, à réhydrater, qui remplacent la viande hachée.
huile|huile vegetale|huile de colza|huile de tournesol|huile de carthame : Huile au goût neutre, pour la cuisson et les gâteaux.
huile d olive : Huile tirée des olives, au goût fruité.
huile de sesame : Huile très parfumée, surtout utilisée en cuisine asiatique, par petites touches.
huile d arachide : Huile neutre qui supporte bien la friture. Attention aux allergies à l'arachide.
huile de coco : Huile solide à température ambiante, au parfum de coco si elle est vierge.
huile de noix : Huile au goût prononcé de noix, pour les salades. À ne pas chauffer.
huile pimentee : Huile infusée au piment.
spray de cuisson|aerosol de cuisson : Huile en bombe, pour graisser un moule ou une poêle. À défaut : un peu d'huile au pinceau.
vinaigre|vinaigre blanc|vinaigre de vin|vinaigre de vin blanc|vinaigre de vin rouge : Liquide acide qui relève sauces et salades.
vinaigre de cidre : Vinaigre de pomme, doux et fruité.
vinaigre de riz : Vinaigre asiatique très doux, celui du riz à sushi.
vinaigre balsamique : Vinaigre italien brun, doux et légèrement sucré.
vinaigre de xere : Vinaigre espagnol au goût de noix.
vinaigre de malt : Vinaigre brun anglais, celui du fish and chips.
vinaigre de framboise|vinaigre d estragon : Vinaigre parfumé, pour les salades.
sauce soja : Sauce salée et brune à base de soja fermenté.
sauce soja sucree : Sauce soja indonésienne (ketjap manis), épaisse et sucrée.
sauce worcestershire : Sauce anglaise brune aux anchois, au vinaigre et aux épices. Quelques gouttes suffisent.
sauce poisson : Sauce asiatique très salée à base de poisson fermenté (nuoc-mâm).
sauce huitre : Sauce asiatique brune, épaisse et légèrement sucrée, aux extraits d'huître.
sauce hoisin : Sauce chinoise épaisse et sucrée au soja et à l'ail, celle du canard laqué.
sauce teriyaki : Sauce japonaise sucrée-salée à base de soja.
sauce tomate|sauce a pizza|sauce pour pate : Sauce de tomates cuites et assaisonnées.
sauce piquante|tabasco|sauce piment chaud : Sauce au piment et au vinaigre, à doser goutte à goutte.
sauce pimentee|sauce sriracha|sauce piment ail|sambal oelek|sauce piment|sauce au piment : Sauce ou pâte de piment rouge, souvent à l'ail.
sauce au piment doux : Sauce asiatique sucrée et légèrement piquante, celle des nems.
sauce barbecue : Sauce tomate épaisse, sucrée et fumée.
sauce enchilada : Sauce mexicaine à la tomate et au piment, pour napper les tortillas.
sauce taco : Sauce tomate épicée, fluide, pour garnir les tacos.
sauce adobo : Sauce mexicaine rouge et fumée, au piment et au vinaigre.
sauce alfredo : Sauce crémeuse au beurre et au parmesan, pour les pâtes.
sauce ranch*|vinaigrette ranch : Sauce américaine crémeuse à l'ail et aux herbes.
sauce brune : Jus de viande épaissi (gravy), servi avec viande et purée.
sauce aux canneberge : Sauce aigre-douce aux canneberges, servie avec la dinde.
sauce a 1|sauce raifort : Sauce relevée servie avec le bœuf.
salsa|pico de gallo|salsa verde : Sauce mexicaine de tomates, oignon et piment, en morceaux.
guacamole : Purée d'avocat au citron vert et à la coriandre.
pesto : Sauce italienne au basilic, au parmesan, aux pignons et à l'huile d'olive.
ketchup : Sauce tomate sucrée et vinaigrée.
mayonnaise vegetale : Mayonnaise sans œuf.
mayonnaise : Sauce froide à base d'huile et de jaune d'œuf.
moutarde|moutarde jaune : Condiment de graines de moutarde et de vinaigre.
moutarde de dijon : Moutarde forte française classique.
moutarde en poudre : Graines de moutarde moulues. À défaut : un peu de moutarde de Dijon.
moutarde a l ancienne : Moutarde avec les graines entières, plus douce.
moutarde au miel : Moutarde douce mélangée à du miel.
relish de cornichon|relish : Condiment sucré de cornichons hachés, pour burgers et hot-dogs.
chutney* : Condiment indien aigre-doux de fruits cuits aux épices.
tzatziki : Sauce grecque au yaourt, au concombre et à l'ail.
pate a tartiner : Pâte sucrée à étaler, souvent chocolat et noisettes.
vinaigrette : Sauce froide d'huile et de vinaigre.
vinaigrette italienne : Vinaigrette à l'ail et aux herbes, en bouteille ou en sachet à mélanger.
fumee liquide : Arôme liquide au goût de feu de bois. Quelques gouttes suffisent.
arome pour sauce : Concentré brun qui colore et parfume les sauces.
tahini : Purée de graines de sésame, la base du houmous.
houmou|hummu : Purée de pois chiches, de sésame et de citron.
miso : Pâte japonaise de soja fermenté, très salée, pour les soupes et les marinades.
wasabi* : Pâte ou poudre verte japonaise, très piquante au nez.
raifort : Racine blanche piquante comme la moutarde, râpée ou en pot.
pate de curry* : Pâte concentrée d'épices, d'herbes et de piment, à délayer dans du lait de coco.
harissa : Purée de piment rouge d'Afrique du Nord.
mirin : Vin de riz doux japonais, pour les sauces et les laquages.
vin de riz|sake : Alcool de riz asiatique, pour boire ou cuisiner.
vin blanc|vin rouge|vin : Vin de cuisine : un vin sec et simple convient.
xere|madere|marsala|porto|vermouth : Vin enrichi en alcool, qui parfume sauces et desserts.
biere|biere brune : Bière, pour attendrir une viande ou alléger une pâte.
rhum|cognac|bourbon|whisky|vodka|tequila|brandy : Alcool fort, qui parfume sauces et desserts.
liqueur de cafe : Liqueur sucrée au café (type Kahlúa).
amaretto : Liqueur italienne au goût d'amande.
grand marnier : Liqueur française à l'orange et au cognac.
baileys|creme irlandaise : Liqueur crémeuse au whisky irlandais.
kirsch : Eau-de-vie de cerise.
eau|eau chaude|eau froide|eau bouillante|eau du robinet : Eau du robinet, rien à acheter.
eau gazeuse|ginger ale|cola|soda : Boisson gazeuse.
eau de rose : Eau parfumée aux pétales de rose, pour les desserts orientaux.
glacon : Cubes de glace.
cafe|cafe noir : Café préparé, ou en grains moulus.
cafe soluble : Café en poudre qui se dissout dans l'eau.
bouillon|bouillon de volaille|bouillon de boeuf|bouillon de legume|bouillon de poulet|bouillon de dinde : Liquide salé et parfumé pour cuire ou mouiller un plat. Un cube dans de l'eau chaude convient.
cube de bouillon* : Bouillon concentré, à dissoudre dans de l'eau chaude.
jus de citron : Jus d'un citron jaune pressé : environ 3 c. à soupe par citron.
jus de citron vert : Jus d'un citron vert pressé : environ 2 c. à soupe par citron.
jus d orange|jus de pomme|jus d anana|jus de tomate|jus de legume : Jus en bouteille, ou fraîchement pressé.
jus de cornichon : Liquide vinaigré du bocal de cornichons.
jus de palourde : Bouillon salé de palourdes, en bouteille. À défaut : fumet de poisson.
concentre de jus d orange : Jus d'orange très réduit, vendu surgelé. À défaut : jus d'orange réduit à la casserole.
zeste de citron|zeste d orange|zeste de citron vert|zeste : Fine couche colorée de l'écorce, à râper sans la partie blanche. Préférez un fruit non traité.
citron : Agrume jaune et acide.
citron vert|quartier de citron vert : Petit agrume vert, plus parfumé que le citron jaune.
orange : Agrume sucré et juteux.
mandarine : Petit agrume sucré, facile à éplucher. Existe aussi en boîte.
pamplemousse : Gros agrume un peu amer.
ail|ail frai|tete d ail : Bulbe très parfumé, fait de plusieurs gousses.
gousse d ail : Un des petits quartiers qui composent une tête d'ail.
ail en poudre : Ail séché et moulu, au goût plus doux que l'ail frais.
oignon|oignon jaune|oignon doux|oignon espagnol|oignon blanc : Bulbe qui sert de base à beaucoup de plats. Les doux se mangent bien crus.
oignon rouge : Oignon violet et doux, bon cru en salade.
oignon nouveau|cebette : Jeune oignon à longue tige verte. On mange le blanc et le vert.
oignon en poudre|oignon seche : Oignon déshydraté, en poudre ou en flocons.
oignon frit : Oignons croustillants tout prêts, à parsemer.
echalote : Petit bulbe rosé, plus fin que l'oignon.
poireau : Long légume blanc et vert de la famille de l'oignon.
ciboulette : Herbe en fines tiges vertes, au léger goût d'oignon.
carotte|mini carotte : Légume racine orange, doux et croquant.
celeri|branche de celeri : Céleri branche : longues tiges vertes et croquantes.
panai : Racine blanche proche de la carotte, au goût sucré.
navet|rutabaga : Légume racine rond, à cuire comme la pomme de terre.
betterave : Racine rouge foncé au goût sucré, souvent vendue cuite.
radi : Petite racine croquante et piquante.
pomme de terre|pomme de terre nouvelle|pomme de terre rouge|pomme de terre a chair jaune|pomme de terre a chair ferme : Tubercule à cuire à l'eau, au four ou à la poêle.
pomme de terre farineuse : Pomme de terre qui se défait à la cuisson : idéale en purée, au four ou en frites (type Bintje).
pomme de terre rapee : Pommes de terre râpées prêtes à poêler, comme pour des röstis.
flocon de pomme de terre : Purée déshydratée, à mélanger à du liquide chaud.
puree de pomme de terre : Pommes de terre cuites et écrasées.
pomme duchesse : Petites croquettes de pommes de terre surgelées (tater tots).
patate douce : Tubercule à chair orange, sucré et fondant.
frite : Bâtonnets de pommes de terre frits.
tomate|tomate rouge : Fruit rouge et juteux, à choisir bien mûr.
tomate cerise : Toute petite tomate sucrée.
tomate allongee : Tomate ovale et charnue (type Roma), parfaite en sauce.
tomate verte : Tomate cueillie avant maturité, ferme et acide.
tomate en conserve*|tomate concassee : Tomates pelées en boîte, entières ou en dés.
tomate sechee : Tomates séchées au goût concentré, souvent conservées dans l'huile.
concentre de tomate : Pâte de tomate très réduite, en tube ou en petite boîte.
puree de tomate : Tomates cuites et mixées (type passata).
tomatillo : Petit fruit vert mexicain entouré d'une fine enveloppe, acidulé. À défaut : tomates vertes.
poivron|poivron vert|poivron rouge|poivron jaune|poivron orange : Légume croquant et creux. Le vert est plus amer, le rouge plus sucré.
poivron rouge grille : Poivrons pelés et fondants, vendus en bocal.
piment|piment vert|piment rouge : Petit fruit piquant. Retirez les graines pour adoucir.
piment vert doux* : Piments verts américains doux, en dés et en boîte. À défaut : poivron vert.
piment jalapeno|jalapeno|piment serrano|serrano : Petit piment vert mexicain au piquant moyen.
piment antillai|piment habanero : Piment très fort, à manipuler avec des gants.
piment poblano|piment anaheim|piment pepperoncini : Piment doux et charnu.
piment chipotle* : Jalapeño fumé et séché, souvent vendu en sauce adobo.
piment en poudre|poudre de chili : Mélange américain de piment doux, cumin et ail, celui du chili con carne.
piment ancho en poudre : Poudre de piment mexicain doux, au goût fruité.
flocon de piment : Piment rouge séché et concassé, à parsemer.
piment de la jamaique : Petite baie moulue au goût de cannelle, girofle et muscade (allspice). Ce n'est pas un piment.
courgette : Légume vert allongé à chair tendre, qui se mange avec la peau.
courge|courge jaune : Légume à chair tendre. La courge jaune se cuisine comme la courgette.
courge butternut : Courge beige en forme de poire, à chair orange et sucrée.
courge poivree : Petite courge verte et côtelée, au goût de noisette.
courge spaghetti : Courge dont la chair cuite se défait en filaments, comme des spaghetti.
potiron : Grosse courge à chair orange.
puree de potiron : Chair de potiron cuite et mixée, vendue en boîte ou faite maison.
concombre : Légume vert et très frais, à manger cru.
cornichon : Petit concombre conservé dans le vinaigre.
aubergine : Légume violet à chair fondante une fois cuite.
brocoli : Légume vert en petits bouquets.
chou fleur : Chou blanc en bouquets, à cuire ou à râper cru.
chou|chou rouge|chou blanc|chou vert|chou de milan : Légume à feuilles serrées, cru en salade ou cuit.
chou chinoi : Chou allongé aux feuilles tendres, pour les woks et les soupes.
chou kale|kale : Chou frisé vert foncé, à feuilles coriaces : retirez la grosse tige.
chou de bruxelle : Mini-choux verts, à cuire ou à rôtir.
pak choi : Petit chou chinois à côtes blanches et feuilles vertes.
salade de chou : Chou et carotte crus râpés, pour le coleslaw.
choucroute : Chou blanc fermenté dans le sel.
epinard|pousse d epinard : Feuilles vertes tendres, qui réduisent beaucoup à la cuisson.
blette : Légume à grosses côtes et à larges feuilles vertes, cuit comme l'épinard.
laitue|laitue romaine|laitue iceberg|salade melangee : Salade verte, à manger crue.
roquette : Petite salade verte au goût poivré.
fenouil : Bulbe blanc et croquant au goût d'anis.
asperge : Longue tige tendre de printemps. Cassez le bout dur.
haricot vert : Fines gousses vertes à manger entières.
petit poi : Petites graines rondes, vertes et sucrées.
petit poi et carotte : Mélange de légumes, souvent surgelé ou en boîte.
poi gourmand : Gousses plates et croquantes, qui se mangent entières.
mai|mai surgele|epi de mai : Grains jaunes et sucrés, en boîte, surgelés ou en épi.
mai a la creme : Grains de maïs dans une purée de maïs épaisse, en boîte.
popcorn : Maïs éclaté.
champignon : Champignons de Paris, blancs ou bruns.
champignon portobello|champignon cremini : Champignon de Paris brun, plus parfumé. Le portobello est la grande version.
champignon shiitake : Champignon japonais très parfumé, frais ou séché.
artichaut|coeur d artichaut : Partie tendre de l'artichaut, vendue en boîte ou surgelée.
avocat : Fruit vert à chair crémeuse. Mûr, il cède un peu sous le doigt.
gombo : Gousse verte qui épaissit les plats mijotés de Louisiane et d'Afrique.
jicama : Racine mexicaine blanche, croquante et juteuse. À défaut : radis blanc ou pomme.
chataigne d eau : Petit tubercule asiatique blanc et croquant, en boîte.
pousse de bambou : Jeunes tiges croquantes, en boîte, pour les plats asiatiques.
pousse de soja : Germes blancs et croquants, pour les woks et les salades.
legume|legume surgele : Mélange de légumes au choix.
olive|olive noire|olive verte|olive kalamata|olive farcie* : Petit fruit salé, vendu en bocal. Les Kalamata sont grecques, violettes et fruitées.
capre : Boutons de fleur au vinaigre, petits et acidulés.
haricot noir|haricot rouge|haricot blanc|haricot pinto|cornille|haricot de lima|haricot|haricot sec : Légume sec riche en protéines, en boîte ou à faire tremper.
haricot frit : Purée de haricots mexicaine toute prête (refried beans).
haricot a la tomate : Haricots blancs en sauce tomate sucrée, en boîte.
haricot au chili : Haricots en sauce tomate épicée, en boîte. À défaut : haricots rouges.
pois chiche|poi chiche : Légume sec rond et beige, la base du houmous.
poi casse : Pois secs coupés en deux, qui fondent en purée à la cuisson.
lentille : Petit légume sec, cuit en 20 à 30 minutes sans trempage.
lentille corail : Lentille orange qui cuit vite et fond en purée.
edamame : Jeunes fèves de soja vertes.
persil|persil frai|persil plat|persil seche : Herbe verte et fraîche, à ajouter en fin de cuisson.
coriandre fraiche|coriandre : Herbe très parfumée des cuisines asiatique et mexicaine.
coriandre moulue|graine de coriandre|coriandre en poudre|coriandre sechee : Coriandre séchée. Les graines ont un goût doux de citron, très différent des feuilles.
basilic|basilic frai|basilic seche|basilic thai : Herbe parfumée de la cuisine italienne. Le thaï a un goût d'anis.
origan : Herbe méditerranéenne, celle de la pizza.
marjolaine : Herbe proche de l'origan, en plus doux.
thym : Herbe de Provence à petites feuilles, pour les plats mijotés.
romarin : Herbe en aiguilles, très parfumée, pour les viandes et les pommes de terre.
sauge : Herbe aux feuilles veloutées, idéale avec le porc et le beurre.
aneth : Herbe fine au goût d'anis, pour le poisson et les concombres.
graine d aneth|graine de fenouil|graine d ani|ani etoile : Épice au goût d'anis.
estragon : Herbe au goût anisé, pour le poulet et les sauces.
sarriette : Herbe poivrée proche du thym.
menthe : Herbe très fraîche, pour les desserts, le thé et les salades.
laurier|laurier frai : Feuille à laisser infuser dans un plat mijoté, puis à retirer.
citronnelle : Longue tige au parfum de citron, base de la cuisine thaïe.
curry frai|feuille de curry : Petites feuilles indiennes parfumées, à faire revenir dans l'huile.
combava : Feuilles au parfum intense de citron, en cuisine thaïe. À défaut : zeste de citron vert.
herbe italienne|epice italienne : Mélange d'herbes séchées : origan, basilic, thym, romarin.
herbe de provence|herbe sechee|herbe fraiche|herbe : Mélange d'herbes aromatiques au choix.
cannelle|baton de cannelle : Écorce parfumée, en bâton ou moulue, pour desserts et plats épicés.
muscade|noix de muscade : Graine dure à râper, pour la purée, la béchamel et les gâteaux.
maci : Enveloppe de la noix de muscade, au goût proche mais plus fin.
clou de girofle : Bouton de fleur séché, très puissant. Retirez-le avant de servir.
gingembre|gingembre frai : Racine piquante et citronnée, à peler puis à râper.
gingembre moulu|gingembre en poudre : Gingembre séché en poudre, pour les gâteaux et les currys.
gingembre confit : Morceaux de gingembre cuits dans le sucre.
cumin|graine de cumin : Épice chaude des cuisines orientale, indienne et mexicaine.
graine de carvi : Petite graine au goût d'anis et de cumin, dans le pain de seigle et la choucroute.
curcuma : Poudre jaune vif au goût doux. Elle tache.
curry en poudre|curry : Mélange indien d'épices, à base de curcuma, de cumin et de coriandre.
garam masala : Mélange indien d'épices chaudes, à ajouter en fin de cuisson.
cardamome|capsule de cardamome : Petite gousse verte très parfumée, dans les currys et les desserts.
paprika|paprika fort : Poudre rouge de poivron doux séché.
paprika fume : Paprika au goût de feu de bois.
safran* : Épice rouge-orangé très parfumée et chère. Une pincée suffit.
graine de celeri : Petites graines au goût fort de céleri.
graine de moutarde : Petites graines piquantes, entières.
graine de fenugrec : Petites graines indiennes un peu amères, au goût d'érable.
graine de sesame : Petites graines au goût de noisette, meilleures grillées à sec.
graine de pavot : Minuscules graines noires, pour les pains et les gâteaux.
graine de lin : Petites graines brunes riches en oméga-3, à moudre.
graine de tournesol|graine de courge : Graines à croquer ou à parsemer sur salades et pains.
epice a taco|epice cajun|epice adobo : Mélange d'épices relevé, avec piment, ail et cumin ou origan.
epice pour volaille : Mélange d'herbes séchées : sauge, thym et marjolaine.
epice a tarte a la citrouille : Mélange de cannelle, gingembre, muscade et girofle.
epice old bay|epice pour fruit de mer : Mélange américain pour fruits de mer : céleri, paprika et poivre.
epice a steak|epice grecque|epice a marinade|epice mr dash|epice|assaisonnement : Mélange d'épices et d'herbes tout prêt.
melange d epice za atar|za atar : Mélange du Moyen-Orient : thym, sésame et sumac.
melange cinq epice : Mélange chinois : anis étoilé, girofle, cannelle, fenouil et poivre du Sichuan.
asafoetida : Résine indienne en poudre à l'odeur très forte, au goût d'ail une fois cuite.
exhausteur de gout : Glutamate : poudre blanche qui renforce le goût salé. Facultatif.
attendrisseur : Poudre qui ramollit les viandes dures avant cuisson. Facultatif.
vanille|extrait de vanille|gousse de vanille|arome vanille : Parfum de vanille, en gousse ou en flacon liquide.
extrait d amande|extrait d orange|extrait de citron|extrait de menthe|extrait d erable|extrait de rhum|extrait de noix de coco : Arôme liquide concentré, au rayon pâtisserie. Quelques gouttes suffisent.
colorant alimentaire : Colorant pour gâteaux et glaçages. Quelques gouttes suffisent.
cacao* : Poudre de cacao non sucrée, pour gâteaux et boissons.
pepite de chocolat* : Petits morceaux de chocolat qui se tiennent à la cuisson.
chocolat noir|chocolat|chocolat au lait*|chocolat blanc : Tablette de chocolat, à faire fondre ou à hacher.
caramel|coulis de caramel|pepite de caramel|eclat de caramel : Sucre cuit, en bonbons, en éclats ou en sauce.
guimauve : Bonbons mous et sucrés, à fondre ou à griller (type Chamallows).
confiture* : Fruits cuits avec du sucre, en pot.
gelee de raisin|gelee de groseille|marmelade* : Préparation de fruits sucrée à tartiner.
compote de pomme : Pommes cuites et écrasées. Remplace aussi une partie du beurre dans les gâteaux.
garniture a la cerise|garniture a la pomme|garniture a la myrtille|garniture a la citrouille : Fruits en sauce épaisse et sucrée, en boîte, prêts à garnir une tarte.
glace|glace vanille : Crème glacée.
flan vanille instantane|flan chocolat instantane|flan citron instantane|flan pistache instantane|flan caramel instantane|flan instantane : Poudre pour crème dessert, à mélanger à du lait froid (type Jell-O pudding).
preparation pour gateau* : Mélange en boîte pour gâteau : il reste à ajouter œufs, eau et huile.
preparation pour brownie|preparation pour muffin* : Mélange en boîte prêt à compléter avec œufs et liquide.
preparation pour farce : Dés de pain sec et herbes, pour farcir une volaille.
bisquick : Mélange américain de farine, levure et matière grasse, pour pancakes et biscuits.
noix|cerneau de noix : Fruit sec à coque, en cerneaux.
noix de pecan : Noix américaine allongée, plus douce que la noix classique.
noix de cajou : Fruit sec courbé, doux et crémeux.
noix de macadamia : Noix ronde, très riche et beurrée.
noix de coco : Chair blanche de la noix de coco, souvent vendue râpée et séchée.
noix de saint jacque|saint jacque : Partie blanche et tendre de la coquille Saint-Jacques. À saisir 1 à 2 minutes par face.
amande|amande effilee : Fruit sec à coque, entier, effilé ou en poudre.
pate d amande : Amandes moulues et sucre, en pâte à modeler.
cacahuete : Arachides, nature ou grillées.
pistache : Petit fruit sec vert.
noisette : Petit fruit sec rond, meilleur grillé.
pignon* : Petites graines de pin, dans le pesto. À griller à sec quelques minutes.
raisin sec : Grains de raisin séchés, à réhydrater si besoin.
raisin : Grappes de fruits sucrés, blancs ou noirs.
canneberge|cranberry : Petite baie rouge très acide (cranberry), fraîche, surgelée ou séchée.
cranberry sechee|canneberge sechee|cranberries sechee : Canneberges séchées et sucrées, comme des raisins secs acidulés.
abricot sec|fruit sec|pruneau|datte : Fruit séché, sucré et moelleux.
pomme|pomme rouge|pomme golden : Fruit croquant. Les Golden sont douces et fondent bien à la cuisson.
pomme granny smith|pomme acidulee|pomme a cuire : Pomme acide qui se tient à la cuisson, idéale pour les tartes.
poire : Fruit juteux et sucré.
banane : Fruit jaune et sucré. Bien mûre, elle est parfaite en gâteau.
fraise|framboise|mure|myrtille|fruit rouge : Petit fruit rouge ou bleu, frais ou surgelé.
cerise|cerise sechee : Petit fruit rouge à noyau.
cerise au marasquin : Cerises rouge vif confites dans un sirop, pour décorer.
peche|nectarine|abricot|prune : Fruit d'été à noyau, juteux.
anana|anana en conserve : Fruit tropical sucré et acidulé, frais ou en boîte.
mangue : Fruit tropical orange, sucré et parfumé.
papaye : Fruit tropical à chair orange et fondante.
kiwi : Petit fruit à chair verte et acidulée.
melon|pasteque : Gros fruit d'été très juteux.
rhubarbe : Tiges roses très acides, cuites avec du sucre. Ne mangez pas les feuilles.
fruit : Fruits au choix, selon la saison.
riz|riz cuit|riz blanc|riz a cuisson rapide : Riz blanc, à cuire dans environ 1,5 à 2 volumes d'eau.
riz complet : Riz avec son enveloppe, plus long à cuire (environ 40 minutes).
riz basmati|riz jasmin : Riz long et parfumé, qui reste bien détaché.
riz arborio : Riz italien rond, pour un risotto crémeux.
riz sauvage : Graines noires et longues au goût de noisette. Environ 45 minutes de cuisson.
riz souffle|cereale de riz : Céréales croustillantes de riz (type Rice Krispies).
corn flake|cereale cheerio|cereale : Céréales du petit-déjeuner.
granola : Flocons d'avoine et fruits secs grillés avec du miel ou du sirop.
pate|spaghetti|penne|coquillette|linguine|fettuccine|farfalle|rigatoni|ziti|rotini|cheveux d ange|coquille|petite coquille|vermicelle : Pâtes sèches italiennes. Une autre forme de taille proche convient.
orzo : Petites pâtes en forme de grain de riz (langues d'oiseau).
feuille de lasagne|lasagne|cannelloni|coquille geante : Grandes pâtes à garnir puis à cuire au four.
tortellini*|ravioli* : Petites pâtes farcies.
gnocchi : Petites boules de pâte à la pomme de terre, cuites en 2 minutes.
nouille aux oeuf|nouille : Pâtes longues ou en rubans, souvent aux œufs.
nouille de riz : Nouilles blanches sans gluten, à tremper dans l'eau chaude.
nouille ramen|nouille chinoise frite|nouille soba : Nouilles asiatiques, à cuisson très rapide.
feuille a ravioli chinoi : Fins carrés de pâte pour raviolis vapeur ou frits (wonton).
pain|pain de mie|pain blanc : Pain au choix. Un peu rassis, il est parfait pour les farces et le pain perdu.
pain complet|pain de seigle|pain au levain : Pain au goût plus marqué que le pain blanc.
baguette : Pain français long et croustillant.
pain burger|pain a hot dog|pain sandwich : Petit pain mou à garnir.
pain pita : Pain plat oriental, qui s'ouvre comme une poche.
muffin anglai : Petit pain rond et plat, à ouvrir et à toaster.
tortilla de ble : Galette souple de blé, pour wraps, burritos et fajitas.
tortilla de mai : Petite galette de maïs, pour tacos et enchiladas.
coquille a taco : Tortilla de maïs croustillante, pliée, prête à garnir.
chip de tortilla|chip de mai|chip : Chips croustillantes. Celles de tortilla accompagnent le guacamole.
crouton : Petits dés de pain grillés.
chapelure|chapelure a l italienne : Pain sec réduit en miettes, pour paner ou lier. « À l'italienne » : avec des herbes.
chapelure panko|panko : Chapelure japonaise en gros flocons, très croustillante.
cracker|biscuit sale : Petits biscuits salés et croustillants.
biscuit emiette : Biscuits réduits en miettes (type petit-beurre), pour un fond de cheesecake.
biscuit a la vanille|cookie oreo|bretzel : Biscuit du commerce, à croquer ou à émietter.
fond de tarte en biscuit : Fond de tarte prêt, en biscuits émiettés et beurre.
pate brisee|pate a tarte : Pâte à tarte classique, prête à dérouler ou maison.
pate feuilletee : Pâte à fines couches qui gonfle au four.
pate filo|pate phyllo : Feuilles de pâte très fines, à badigeonner de beurre.
pate a pizza|pate a pain : Pâte levée, prête à étaler.
pate a croissant : Pâte à croissants toute prête, en tube au rayon frais.
pate a biscuit sale : Pâte en tube pour petits pains américains moelleux (biscuits).
poulet|poulet cuit|poulet entier : Volaille à bien cuire à cœur.
blanc de poulet|escalope de poulet : Filet de poulet, maigre et rapide à cuire.
haut de cuisse*|cuisse de poulet|pilon de poulet|aile de poulet : Morceau de poulet plus moelleux que le blanc.
poulet hache|dinde hachee : Volaille passée au hachoir, plus maigre que le bœuf.
dinde : Volaille maigre, entière ou en escalopes.
canard : Volaille à chair rouge et goûteuse.
foie de volaille : Petits foies tendres, pour poêlées et terrines.
boeuf hache : Viande de bœuf passée au hachoir.
boeuf a braiser|roti de boeuf|poitrine de boeuf|plat de cote*|cote de boeuf : Morceau de bœuf qui devient tendre après une longue cuisson douce.
boeuf seche : Bœuf salé et séché, en fines tranches.
boeuf|steak|bavette|faux filet|entrecote|filet de boeuf : Viande de bœuf. Demandez conseil au boucher pour le morceau.
corned beef : Bœuf salé et cuit, souvent en boîte.
boulette de viande : Boulettes de viande hachée, prêtes à réchauffer.
veau : Viande tendre et claire de jeune bovin.
agneau|gigot d agneau|cotelette d agneau|souri d agneau|agneau hache : Viande de jeune mouton, au goût marqué.
chevreuil : Gibier à viande rouge et maigre.
porc|cote de porc|longe de porc|roti de porc|porc hache : Viande de porc, à bien cuire.
filet mignon* : Morceau de porc long, maigre et très tendre.
epaule de porc : Morceau de porc à cuire longtemps, idéal effiloché.
traver de porc : Côtes de porc à griller ou à cuire lentement (ribs).
bacon : Fines tranches de poitrine de porc fumée. À défaut : poitrine fumée ou lardons.
pancetta|lard sale : Poitrine de porc salée. À défaut : lardons.
jambon|jambon fume : Cuisse de porc salée ou fumée, déjà cuite.
jambon cru|jambon prosciutto|prosciutto : Jambon salé et séché, en fines tranches.
jarret de jambon : Bas de la patte de porc fumé, qui parfume soupes et haricots.
saucisse|saucisse a griller : Viande hachée et assaisonnée, dans un boyau.
saucisse italienne : Saucisse de porc au fenouil, douce ou piquante. À défaut : chair à saucisse et graines de fenouil.
saucisse fumee|saucisse andouille : Saucisse fumée déjà cuite. L'andouille de Louisiane est épicée, sans rapport avec l'andouille française.
saucisse de francfort : Fine saucisse fumée, celle des hot-dogs.
chorizo : Saucisson espagnol au paprika. La version mexicaine est fraîche et se cuit.
pepperoni|salami : Saucisson sec. Le pepperoni, un peu piquant, est celui des pizzas.
viande : Viande au choix.
crevette : Petit crustacé, cru (gris) ou déjà cuit (rose). Cuisson de 2 à 3 minutes.
crabe|chair de crabe : Chair blanche et sucrée de crabe, en boîte ou surgelée.
surimi : Bâtonnets de poisson au goût de crabe.
homard|langouste : Gros crustacé à chair fine.
palourde|moule|huitre : Coquillage, frais ou en boîte. Jetez ceux qui restent fermés après cuisson.
saumon : Poisson à chair rose et fondante.
saumon fume : Saumon salé et fumé, en fines tranches.
saumon en boite|thon en boite|thon albacore : Poisson cuit en conserve, prêt à l'emploi.
thon|steak de thon|steak d espadon : Poisson à chair ferme, à saisir rapidement.
cabillaud|aiglefin|fletan|tilapia|carrelet|vivaneau|mahi mahi|poisson chat|poisson blanc|poisson|hoplostete : Poisson à chair blanche et douce. Un autre poisson blanc convient.
anchoi|pate d anchoi : Petits poissons très salés, en filets ou en pâte.
algue nori : Feuilles d'algue séchée, pour les sushis et les makis.
soupe* : Soupe toute prête.
soupe de champignon condensee|soupe de poulet condensee|soupe de celeri condensee|soupe au cheddar condensee|soupe de pomme de terre condensee|soupe de tomate : Soupe épaisse en boîte (type Campbell's), utilisée comme sauce. À défaut : béchamel ou velouté épais.
soupe a l oignon : Soupe à l'oignon déshydratée en sachet, qui sert d'assaisonnement.
papier aluminium|papier parchemine|papier sulfurise|pique a brochette|brochette en|cure dent : Ustensile de cuisine, pas un aliment.
`;

// même normalisation des deux côtés : minuscules, sans accents ni pluriels, ponctuation en espaces
const key = s => (s || '').toLowerCase().replace(/œ/g, 'oe').normalize('NFD').replace(/[\u0300-\u036f]/g, '')
  .replace(/\([^)]*\)/g, ' ').replace(/[^a-z0-9]+/g, ' ').trim().split(' ').map(w => w.length > 2 ? w.replace(/[sx]$/, '') : w).join(' ');
// mots qui précèdent le vrai nom sans le changer
const LEAD = /^(?:(?:filet|tranche|morceau|feuille|branche|brin|botte|lamelle|gros|grosse|grand|petit|petite|segment|steak) (?:de |d )?|de |d |du )/;

let map = null;
function table() {
  if (map) return map;
  map = new Map();
  for (const line of TXT.trim().split('\n')) {
    const i = line.indexOf(' : ');
    for (const a of line.slice(0, i).split('|')) map.set(key(a), { any: a.endsWith('*'), txt: line.slice(i + 3) });
  }
  return map;
}
// nom le plus long d'abord : « crème de tartre » avant « crème »
function lookup(words) {
  for (let n = words.length; n; n--) {
    const e = table().get(words.slice(0, n).join(' '));
    if (!e) continue;
    const rest = words.slice(n).join(' ');
    return !e.any && /^(de|d|du|a|au|aux|en poudre)\b/.test(rest) ? '' : e.txt;
  }
  return '';
}
export function ingInfo(label) {
  for (let k = key(label), i = 0; k && i < 3; i++) {
    const t = lookup(k.split(' ')); if (t) return t;
    const next = k.replace(LEAD, ''); if (next === k) break; k = next;
  }
  return '';
}
