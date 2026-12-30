"""Un seul nom français et un seul rayon par produit, quel que soit le libellé anglais.

« garlic », « garlic cloves », « minced garlic clove » -> « ail », rayon Fruits & légumes.
Corrige aussi les traductions automatiques fausses (« lime wedge » n'est pas un « coin de chaux »).

Champs ajoutés aux ingrédients, lus par js/data.js :
  dn : densité (g pour 1 ml) d'un produit solide vendu au poids -> affiché en g
  lq : 1 pour un liquide -> affiché en ml même si la source donne un poids
  hb : 1 pour une herbe fraîche -> comptée en bouquets dans les courses

Utilisé par units.fix_ingredients (build_data.py et fix_units.py).
"""
import re

from lexicon import ING_FR

R = {"F": "Fruits & légumes", "V": "Viandes & poissons", "C": "Crèmerie & œufs", "B": "Boulangerie",
     "S": "Épicerie salée", "U": "Épicerie sucrée", "E": "Épices & condiments", "G": "Surgelés", "X": "Boissons", "A": "Autres"}

# rayon | français = anglais, anglais...   (singulier ou pluriel : peu importe, voir simplify)
TABLE = """
F|ail = garlic, garlic clove, clove garlic, clove of garlic, bulb of garlic, head garlic, garlic bulb
F|gingembre frais = ginger, gingerroot, ginger root
F|persil frais = parsley, parsley leaf, parsley sprig, italian parsley, flat leaf parsley, flat-leaf parsley, curly parsley, italian parsley leaf, flat-leaf italian parsley, flat leaf italian parsley
F|coriandre fraîche = cilantro, cilantro leaf, coriander leaf, fresh coriander, fresh coriander leaf, cilantro sprig, cilantro stem
F|basilic frais = fresh basil, basil leaf, fresh basil leaf, sweet basil
F|basilic thaï = thai basil, thai basil leaf
F|menthe fraîche = mint, mint leaf, mint sprig, spearmint
F|aneth frais = fresh dill, dill, fresh dill weed, dill sprig, fresh dill sprig
F|thym frais = fresh thyme, fresh thyme leaf, thyme sprig, fresh thyme sprig, fresh thyme leave
F|romarin frais = fresh rosemary, fresh rosemary leaf, rosemary sprig, fresh rosemary sprig
F|sauge fraîche = fresh sage, fresh sage leaf, sage leaf
F|origan frais = fresh oregano, fresh oregano leaf
F|marjolaine fraîche = fresh marjoram
F|estragon frais = fresh tarragon, fresh tarragon leaf
F|ciboulette = chive, fresh chive
F|herbes fraîches = fresh herb, herb
F|feuilles de curry = curry leaf
F|feuilles de combava = kaffir lime leaf, lime leaf
F|citronnelle = lemongrass, lemon grass
F|raifort = horseradish, prepared horseradish
F|oignon = onion, cooking onion, medium onion, yellow onion, brown onion, white onion, spanish onion
F|oignon doux = sweet onion, vidalia onion
F|oignon rouge = red onion, purple onion
F|oignon nouveau = green onion, scallion, spring onion, green onion top, green onions with top, scallion top
F|échalote = shallot
F|pomme de terre = potato, russet potato, russet baking potato, baking potato, idaho potato, white potato, raw potato, all-purpose potato
F|pomme de terre rouge = red potato, small red potato, red-skinned potato, red skinned potato, red skin potato
F|pomme de terre à chair jaune = yukon gold potato
F|pomme de terre à chair ferme = boiling potato, waxy potato
F|pomme de terre nouvelle = new potato, baby potato, small new potato
F|patate douce = sweet potato, yam
F|purée de pommes de terre = mashed potato
F|tomate = tomato, ripe tomato, beefsteak tomato, chopped tomato, vine-ripened tomato, whole tomato
F|tomate allongée = roma tomato, plum tomato, italian plum tomato
F|tomates cerises = cherry tomato, grape tomato
F|aubergine = eggplant, japanese eggplant
F|courgette = zucchini
F|courge jaune = yellow squash, summer squash, yellow summer squash
F|courge = squash, winter squash
F|courge butternut = butternut squash
F|courge poivrée = acorn squash
F|courge spaghetti = spaghetti squash
F|potiron = pumpkin
F|concombre = cucumber, english cucumber, seedless cucumber
F|poivron = bell pepper, sweet pepper
F|poivron vert = green pepper, green bell pepper, green sweet pepper, sweet green pepper
F|poivron rouge = red bell pepper, sweet red pepper, red sweet pepper, red sweet bell pepper, sweet red bell pepper
F|poivron jaune = yellow bell pepper, yellow sweet pepper, yellow pepper
F|poivron orange = orange bell pepper
F|piment jalapeño = jalapeno, jalapeno pepper, jalapeno chile, jalapeno chili
F|piment serrano = serrano, serrano pepper, serrano chili, serrano chile, serrano chilies
F|piment vert = green chili, green chili pepper, green chile, green chilies, fresh green chili, thai green chili
F|piment rouge = red chili, red chili pepper, red chile, red chilies, fresh red chili, hot chili pepper, chili pepper, chile, chili, chilies, chile pepper, thai chile, thai chili
F|piment antillais = scotch bonnet pepper, habanero pepper, habanero, scotch bonnet
F|piment Anaheim = anaheim chili, anaheim chilies, anaheim chile
F|piment poblano = poblano pepper, poblano chile, poblano
F|champignons = mushroom, white mushroom, button mushroom, white button mushroom, whole mushroom
F|champignons cremini = cremini mushroom, crimini mushroom
F|champignons portobello = portabella mushroom, portobello mushroom, baby portabella mushroom, portabella mushroom cap
F|champignons shiitaké = shiitake mushroom, shiitake
F|épinards = spinach, spinach leaf
F|pousses d'épinards = baby spinach, baby spinach leaf
F|blette = swiss chard, chard, swiss chard leaf
F|laitue = lettuce, lettuce leaf, green leaf lettuce, leaf lettuce
F|laitue romaine = romaine lettuce, romaine
F|laitue iceberg = iceberg lettuce
F|salade mélangée = mixed salad green, salad green, mixed green, mesclun
F|roquette = arugula, baby arugula
F|scarole = escarole
F|chou = cabbage, green cabbage, white cabbage
F|chou rouge = red cabbage
F|chou chinois = napa cabbage, chinese cabbage
F|pak choï = bok choy, baby bok choy
F|choux de Bruxelles = brussels sprout, brussel sprout
F|salade de chou (mélange) = coleslaw mix
F|chou-fleur = cauliflower, cauliflower floret, head cauliflower
F|brocoli = broccoli, broccoli floret, head broccoli
F|chou kale = kale
F|asperges = asparagus, asparagus spear
F|haricots verts = green bean
F|pois gourmands = snow pea, sugar snap pea, snow pea pod
F|petits pois = pea, green pea, sweet pea
F|maïs = corn, corn kernel, whole kernel corn, kernel corn, sweet corn, corn on the cob, ear of corn, white shoepeg corn
F|mini-épis de maïs = baby corn
F|céleri = celery, celery rib, celery stalk, celery & leaf, celery heart, rib celery, stalk celery, celery leaf
F|céleri-rave = celeriac, celery root
F|carotte = carrot
F|mini-carottes = baby carrot
F|poireau = leek
F|panais = parsnip
F|navet = turnip
F|rutabaga = rutabaga
F|betterave = beet
F|radis = radish
F|fenouil = fennel, fennel bulb
F|jicama = jicama
F|pousses de soja = bean sprout, mung bean sprout
F|rhubarbe = rhubarb
F|légumes = vegetable, assorted vegetable
F|avocat = avocado, hass avocado, hass avocadoe
F|citron = lemon, lemon wedge, lemon slice, lemon juice and zest
F|jus de citron = lemon juice, bottled lemon juice
F|zeste de citron = lemon zest, lemon rind, lemon peel
F|citron vert = lime, lime wedge, lime slice, key lime
F|jus de citron vert = lime juice, key lime juice
F|zeste de citron vert = lime zest, lime rind, lime peel
F|orange = orange, navel orange
F|jus d'orange = orange juice, squeezed orange juice
F|zeste d'orange = orange zest, orange rind, orange peel
F|mandarines = mandarin orange, mandarin
F|pomme = apple, cooking apple, baking apple, red apple, tart apple, golden delicious apple, red delicious apple, gala apple, fuji apple
F|pomme granny smith = granny smith apple, green apple
F|poire = pear
F|pêche = peach
F|abricot = apricot, fresh apricot
F|prune = plum
F|banane = banana, ripe banana, mashed banana
F|mangue = mango
F|papaye = papaya
F|kiwi = kiwi, kiwi fruit
F|ananas = pineapple
F|raisin = grape, seedless grape, red grape, green grape, seedless red grape, seedless green grape
F|fraises = strawberry
F|framboises = raspberry
F|myrtilles = blueberry
F|mûres = blackberry
F|canneberges = cranberry
F|cerises = cherry
F|fruits rouges = berry, mixed berry
F|fruits = fruit
F|guacamole = guacamole
F|pico de gallo = pico de gallo
F|tofu = tofu
F|tofu ferme = firm tofu, extra firm tofu, extra-firm tofu
F|tempeh = tempeh
F|choucroute = sauerkraut
C|œuf = egg, large egg, extra large egg
C|jaune d'œuf = egg yolk
C|blanc d'œuf = egg white
C|œuf dur = hard-boiled egg, hardboiled egg, hard boiled egg, hard-cooked egg
C|substitut d'œuf = egg substitute, egg beater
C|beurre = butter, real butter, unsalted butter, sweet butter, sweet unsalted butter, stick butter
C|beurre salé = salted butter
C|margarine = margarine, oleo, butter or margarine
C|ghee (beurre clarifié) = ghee, clarified butter
C|lait = milk
C|lait entier = whole milk, full-fat milk
C|lait demi-écrémé = low-fat milk, 1% low-fat milk, 2% low-fat milk, 2% milk, 1% milk
C|lait écrémé = skim milk, nonfat milk, non-fat milk, fat-free milk
C|lait ribot (babeurre) = buttermilk, low-fat buttermilk, sour milk
C|lait de soja = soymilk, soy milk
C|crème liquide entière = heavy cream, heavy whipping cream, whipping cream, double cream, thickened cream
C|crème liquide = cream, light cream, single cream
C|crème fouettée = whipped cream
C|crème aigre = sour cream
C|crème fraîche = creme fraiche
C|crème liquide légère = half-and-half, half-and-half cream, half & half
C|fromage frais (type Philadelphia) = cream cheese, philadelphia cream cheese
C|yaourt nature = plain yogurt, yogurt, yoghurt, natural yoghurt, plain yoghurt, natural yogurt
C|yaourt grec = greek yogurt, plain greek yogurt
C|yaourt vanille = vanilla yogurt
C|parmesan = parmesan cheese, parmesan, parmigiano-reggiano cheese, dry parmesan cheese, parmigiano-reggiano, grated parmesan cheese, parmigiano
C|pecorino romano = romano cheese, pecorino romano cheese, pecorino cheese
C|mozzarella = mozzarella cheese, mozzarella
C|cheddar = cheddar cheese, cheddar, sharp cheddar cheese, extra-sharp cheddar cheese, extra sharp cheddar cheese, mild cheddar cheese, medium cheddar cheese, medium cheddar, sharp cheddar, sharp white cheddar cheese, white cheddar cheese, american cheese
C|monterey jack = monterey jack cheese, monterey jack
C|monterey jack au piment = monterey jack pepper cheese, pepper jack cheese, jalapeno jack cheese
C|mélange cheddar et monterey jack = colby-monterey jack cheese, colby cheese, monterey jack and cheddar cheese blend, colby jack cheese, mexican blend cheese, cheddar-monterey jack cheese blend
C|velveeta (fromage à fondre) = velveeta cheese, velveeta, velveeta reduced fat cheese product, processed cheese
C|emmental = swiss cheese, emmenthaler cheese
C|gruyère = gruyere cheese, gruyere
C|provolone = provolone cheese
C|gouda fumé = smoked gouda cheese
C|gouda = gouda cheese
C|munster = muenster cheese
C|asiago = asiago cheese
C|brie = brie cheese
C|boursin = boursin cheese
C|fromage de chèvre = goat cheese
C|bleu = blue cheese, bleu cheese
C|gorgonzola = gorgonzola, gorgonzola cheese
C|feta = feta cheese, feta
C|ricotta = ricotta cheese, ricotta
C|cottage cheese = cottage cheese, small curd cottage cheese
C|mascarpone = mascarpone cheese, mascarpone
C|halloumi = halloumi cheese
C|fromage = cheese
C|tzatziki = tzatziki
V|poulet = chicken, chicken meat, chicken piece
V|poulet cuit = cooked chicken, cooked chicken breast
V|poulet entier = whole chicken, roasting chicken, frying chicken, fryer chicken, broiler-fryer chicken
V|poulet haché = ground chicken
V|blancs de poulet = chicken breast, chicken breast half, boneless chicken breast, boneless skinless chicken breast, boneless skinless chicken breast half, boneless chicken breast half, skinless chicken breast, chicken tender, chicken tenderloin, chicken breast tender, chicken breast fillet
V|hauts de cuisse de poulet = chicken thigh, skinless chicken thigh, boneless skinless chicken thigh, boneless chicken thigh
V|cuisses de poulet = chicken leg
V|pilons de poulet = chicken drumstick, drumstick
V|ailes de poulet = chicken wing
V|foies de volaille = chicken liver
V|poulets de Cornouailles (coquelets) = cornish hen, cornish game hen
V|dinde = turkey, turkey meat, turkey breast, cooked turkey
V|dinde hachée = ground turkey, lean ground turkey
V|bacon de dinde = turkey bacon
V|bœuf haché = ground beef, lean ground beef, extra lean ground beef, extra lean beef, minced beef, hamburger, hamburger meat, ground chuck, ground round, ground sirloin
V|bœuf = beef, beef steak, round, round steak
V|bœuf à braiser = beef stew meat, stewing beef, stew meat, chuck, chuck roast, beef chuck roast, chuck steak
V|rôti de bœuf = beef roast, rump roast, sirloin tip roast, roast
V|bavette = flank steak, beef flank steak
V|faux-filet = sirloin, sirloin steak, top sirloin steak
V|filet de bœuf = beef tenderloin
V|poitrine de bœuf = beef brisket
V|corned-beef = corned beef, corned beef brisket
V|bœuf séché = dried beef
V|porc = pork, boneless pork, lean pork, cooked pork
V|porc haché = ground pork
V|côtes de porc = pork chop, boneless pork chop, pork loin chop, boneless pork loin chop, pork steak
V|travers de porc = pork sparerib, country-style pork rib, country-style boneless pork rib, sparerib, baby back rib, pork rib
V|filet mignon de porc = pork tenderloin
V|longe de porc = pork loin, boneless pork loin roast, pork loin roast, boneless pork loin
V|épaule de porc = pork shoulder, pork butt, pork roast
V|lard salé = salt pork
V|bacon = bacon, bacon slice, crumbled bacon, bacon bit, canadian bacon
V|graisse de bacon = bacon dripping, bacon grease, bacon fat
V|jambon = ham, cooked ham, deli ham, lean ham
V|jarret de jambon = ham hock, ham bone, smoked ham hock
V|jambon cru = prosciutto
V|saucisse = sausage, pork sausage, bulk pork sausage, bulk sausage
V|saucisse italienne = italian sausage, sweet italian sausage, sweet italian sausage link, hot italian sausage, mild italian sausage, italian sausage link
V|saucisse fumée = smoked sausage, kielbasa, polish sausage
V|saucisse andouille = andouille sausage
V|chorizo = chorizo sausage, chorizo
V|saucisses de Francfort = hot dog, frankfurter
V|salami = hard salami, salami, genoa salami
V|côtelettes d'agneau = lamb chop
V|chevreuil = venison, venison steak
V|crevettes = shrimp, medium shrimp, raw shrimp, cooked shrimp, prawn, large shrimp, jumbo shrimp, small shrimp, extra large shrimp
V|noix de Saint-Jacques = scallop, sea scallop, bay scallop
V|saumon = salmon, salmon fillet, salmon steak
V|saumon fumé = smoked salmon
V|cabillaud = cod, cod fish fillet, cod fillet
V|filets de poisson blanc = fish fillet, white fish fillet, fish, white fish
V|filets de tilapia = tilapia fillet, tilapia
V|flétan = halibut fillet, halibut, halibut steak
V|aiglefin = haddock, haddock fillet
V|hoplostète (poisson blanc) = orange roughy fillet
V|palourdes = clam, littleneck clam
V|chair de crabe = crabmeat, crab meat, lump crabmeat, fresh crabmeat, crab
V|surimi = imitation crabmeat, imitation crab meat
B|pain = bread, white bread, sandwich bread, italian bread, stale bread, loaf bread
B|pain complet = whole wheat bread
B|baguette = french bread, loaf french bread, baguette, crusty bread
B|pain pita = pita bread, pita
B|pains burger = hamburger bun, kaiser roll, sandwich bun, bun
B|pains à hot-dog = hot dog bun
B|muffins anglais = english muffin
B|croûtons = crouton
B|tortillas de blé = flour tortilla, tortilla, wheat flour tortilla, 10-inch flour tortilla, 8-inch flour tortilla, whole wheat tortilla, 6-inch flour tortilla
B|tortillas de maïs = corn tortilla
B|coquilles à tacos = taco shell
B|pâte brisée = pie crust, pie shell, unbaked pie shell, refrigerated pie crust, deep dish pie shell, unbaked pie crust, pastry for double-crust pie, pie pastry, 9-inch pie shell, 9-inch unbaked pie shell, 9 inch pie shell
B|pâte feuilletée = puff pastry, frozen puff pastry
B|pâte à croissants = refrigerated crescent dinner roll, crescent roll, refrigerated crescent roll
B|pâte à biscuits salés = refrigerated biscuit, refrigerated buttermilk biscuit, buttermilk biscuit
B|pâte filo = phyllo dough, phyllo pastry, filo pastry
B|pâte à pizza = pizza dough, pizza crust
B|feuilles à raviolis chinois = wonton wrapper, wonton skin
B|levain = sourdough starter, proofed sourdough starter
S|chapelure = breadcrumb, bread crumb, dry breadcrumb, plain breadcrumb, dried breadcrumb, fine breadcrumb, fine dry breadcrumb, soft breadcrumb, fresh breadcrumb, dry bread crumb, soft bread crumb, fresh bread crumb, plain bread crumb, white breadcrumb
S|chapelure à l'italienne = italian breadcrumb, italian seasoned breadcrumb, seasoned bread crumb, seasoned breadcrumb, italian style breadcrumb, italian seasoned bread crumb, seasoned dry bread crumb
S|chapelure panko = panko breadcrumb, panko, panko bread crumb
S|fécule de maïs = cornstarch, cornflour, corn starch
S|fécule de pomme de terre = potato starch
S|fécule de tapioca = tapioca flour, tapioca starch
S|semoule de maïs (polenta) = cornmeal, yellow cornmeal, white cornmeal, polenta, grit, quick-cooking grit
S|semoule = semolina
S|boulgour = bulgur, bulgur wheat
S|orge perlé = pearl barley, barley
S|bouillon de volaille = chicken broth, chicken stock, canned chicken broth, chicken consomme
S|bouillon de bœuf = beef broth, beef stock, condensed beef broth, beef consomme
S|bouillon de légumes = vegetable broth, vegetable stock
S|bouillon = broth, stock
S|cubes de bouillon de volaille = chicken bouillon cube, chicken bouillon, chicken bouillon granule, chicken bouillon powder, chicken stock powder, chicken base
S|cubes de bouillon de bœuf = beef bouillon cube, beef bouillon, beef bouillon granule, beef base
S|cubes de bouillon de légumes = vegetable bouillon cube, vegetable bouillon
S|cubes de bouillon = bouillon cube, bouillon
S|soupe de champignons condensée = cream of mushroom soup, condensed cream of mushroom soup
S|soupe de poulet condensée = cream of chicken soup, condensed cream of chicken soup
S|soupe de céleri condensée = cream of celery soup
S|soupe de pommes de terre condensée = cream of potato soup
S|soupe de tomate = tomato soup, condensed tomato soup
S|soupe à l'oignon = french onion soup
S|soupe à l'oignon en sachet = onion soup mix, dry onion soup mix, envelope onion soup mix, dry onion soup
S|huile d'olive = olive oil, extra virgin olive oil, extra-virgin olive oil, virgin olive oil, light olive oil, lite olive oil
S|huile végétale = vegetable oil, oil, cooking oil, salad oil, corn oil, frying oil
S|huile de colza = canola oil
S|huile de tournesol = sunflower oil
S|huile d'arachide = peanut oil
S|huile de noix = walnut oil
S|huile de sésame = sesame oil, dark sesame oil, toasted sesame oil, sesame seed oil
S|huile de coco = coconut oil
S|spray de cuisson = cooking spray, nonstick cooking spray, vegetable oil cooking spray, olive oil flavored cooking spray, butter-flavored cooking spray, non-stick cooking spray, olive oil cooking spray
S|graisse végétale = shortening, vegetable shortening, crisco, crisco shortening, butter flavor crisco, butter flavor shortening
S|saindoux = lard
S|sauce tomate = tomato sauce, spaghetti sauce, pasta sauce, marinara sauce, canned tomato sauce
S|purée de tomates = tomato puree, passata
S|concentré de tomate = tomato paste
S|jus de tomate = tomato juice
S|tomates en conserve = canned tomato, crushed tomato, diced tomato, whole canned tomato, canned diced tomato, stewed tomato, diced tomatoes with juice, canned whole tomato, canned crushed tomato
S|tomates en conserve au piment = rotel tomato, rotel tomatoes & chilies, tomatoes and green chilies, ro-tel tomato, tomatoes with green chilies
S|tomates séchées = sun-dried tomato, sun-dried tomato packed in oil, sun-dried tomatoes packed in oil
S|sauce à pizza = pizza sauce
S|sauce alfredo = alfredo sauce
S|pesto = pesto sauce, pesto, basil pesto
S|salsa = salsa, chunky salsa, picante sauce, pace picante sauce
S|sauce enchilada = enchilada sauce
S|sauce taco = taco sauce
S|lait de coco = coconut milk, unsweetened coconut milk, light coconut milk, coconut cream
S|haricots noirs = black bean, canned black bean, dried black bean
S|haricots rouges = kidney bean, red kidney bean, dark red kidney bean, canned kidney bean
S|haricots pinto = pinto bean, dried pinto bean, dry pinto bean
S|haricots blancs = white bean, great northern bean, navy bean, dried navy bean, cannellini bean
S|haricots de Lima = lima bean
S|haricots à la tomate = baked bean, pork and bean
S|haricots frits (refried beans) = refried bean
S|cornilles = black-eyed pea, dried black-eyed pea
S|pois chiches = chickpea, garbanzo bean, dried garbanzo bean, canned chickpea
S|lentilles = lentil, dried lentil, dry lentil, brown lentil, green lentil
S|lentilles corail = red lentil
S|edamames = edamame
S|piments verts doux en conserve = diced green chilies, mild green chilies, whole green chilies, canned green chilies, diced green chili, canned green chili, green chili, chopped green chilies
S|piments jalapeños marinés = pickled jalapeno pepper, canned jalapeno slice, pickled jalapeno
S|piment chipotle à l'adobo = chipotle chile in adobo, chipotle chiles in adobo, chipotle chile, chipotle pepper
S|poivrons rouges grillés = roasted red pepper, pimiento, pimento
S|maïs à la crème = cream-style corn, creamed corn
S|cœurs d'artichaut = artichoke heart, water-packed artichoke heart, marinated artichoke heart
S|châtaignes d'eau = water chestnut, sliced water chestnut
S|olives noires = black olive, ripe olive, sliced ripe olive, sliced black olive
S|olives kalamata = kalamata olive
S|olives vertes = green olive
S|olives farcies au piment = pimento stuffed olive, stuffed green olive, pimento-stuffed green olive
S|olives = olive
S|cornichons = dill pickle, pickle, gherkin
S|relish de cornichons = sweet pickle relish, dill relish, sweet relish, pickle relish
S|thon en boîte = tuna, canned tuna, tuna in water, solid white tuna, light chunk tuna in water, solid white tuna packed in water, albacore tuna, tuna in oil
S|saumon en boîte = canned salmon, pink salmon
S|anchois = anchovy, anchovy fillet
S|pâte d'anchois = anchovy paste
S|jus de palourde = clam juice
S|algue nori = nori
S|riz = rice, white rice, uncooked rice, long grain rice, long-grain rice, long-grain white rice, long grain white rice, medium grain rice, converted rice
S|riz cuit = cooked rice, cooked white rice, cooked long-grain rice
S|riz complet = brown rice, cooked brown rice, long grain brown rice
S|riz à cuisson rapide = instant rice, minute rice
S|riz sauvage = wild rice, long grain and wild rice blend
S|riz jasmin = jasmine rice, cooked jasmine rice
S|pâtes = pasta, cooked pasta, noodle, spiral shaped pasta
S|spaghetti = spaghetti, thin spaghetti
S|vermicelles = vermicelli
S|cheveux d'ange = angel hair pasta, capellini
S|farfalle = bow tie pasta, farfalle pasta
S|orzo (pâtes) = orzo pasta, orzo
S|ziti (pâtes) = ziti pasta
S|rigatoni = rigatoni pasta, rigatoni
S|rotini (pâtes) = rotini pasta, rotini
S|penne = penne pasta, penne
S|fettuccine = fettuccine, fettuccine pasta
S|coquillettes = elbow macaroni, macaroni
S|coquilles géantes (pâtes) = jumbo pasta shell
S|petites coquilles (pâtes) = small shell pasta
S|feuilles de lasagne = lasagna noodle, no-boil lasagna noodle
S|nouilles aux œufs = egg noodle, wide egg noodle
S|nouilles ramen = ramen noodle
S|crackers = saltine cracker, saltine, cracker, ritz cracker, ritz cracker crumb
S|chips de tortilla = tortilla chip, corn tortilla chip, baked corn tortilla chip, corn tortilla strip
S|chips = potato chip
S|oignons frits = french-fried onion, french fried onion ring, french-fried onion ring
S|préparation pour farce = stove top stuffing mix, herb seasoned stuffing mix, chicken flavor stuffing mix, stuffing mix
S|flocons de pommes de terre = instant potato flake, instant mashed potato
S|sauce brune (gravy) = gravy, envelope brown gravy mix, brown gravy mix, beef gravy
S|Bisquick (pâte à pancakes) = bisquick, bisquick baking mix, bisquick mix
S|levure maltée = nutritional yeast, nutritional yeast flake
S|gluten de blé = vital wheat gluten, wheat gluten
E|sel = salt, table salt, pickling salt, canning salt
E|gros sel = kosher salt, coarse salt, coarse kosher salt, coarse sea salt
E|sel de mer = sea salt, fine sea salt
E|sel et poivre = salt and pepper, salt & pepper, salt and black pepper, salt & black pepper, salt & fresh ground pepper, salt and white pepper
E|poivre = pepper, black pepper, ground pepper, ground black pepper, coarse black pepper, cracked black pepper, cracked pepper, coarse ground black pepper, fresh cracked pepper, fresh ground pepper
E|poivre blanc = white pepper, ground white pepper
E|poivre en grains = peppercorn, black peppercorn, whole black peppercorn
E|poivre au citron = lemon pepper, lemon pepper seasoning, lemon-pepper seasoning
E|sel assaisonné = seasoning salt, season salt, seasoned salt
E|sel d'ail = garlic salt
E|sel d'oignon = onion salt
E|sel de céleri = celery salt
E|ail en poudre = garlic powder, dried garlic, granulated garlic, garlic granule
E|oignon en poudre = onion powder
E|oignon séché = dried onion flake, dried onion, instant onion, dried minced onion
E|flocons de piment = red pepper flake, crushed red pepper flake, dried red pepper flake, hot red pepper flake, chili flake, red chili pepper flake, hot pepper flake, chili pepper flake, dried chili pepper flake, crushed red pepper, crushed red pepper flake, dried chili flake, red chili flake, dried hot red pepper flake
E|piment de Cayenne = cayenne, cayenne pepper, ground cayenne pepper, cayenne powder, red pepper powder, ground red pepper
E|piment en poudre = chili powder, red chili powder
E|piment ancho en poudre = dried ancho chile powder, ancho chile powder
E|paprika = paprika, sweet paprika, hungarian paprika, sweet hungarian paprika
E|paprika fort = hot paprika
E|paprika fumé = smoked paprika
E|cumin = cumin, ground cumin, cumin powder
E|graines de cumin = cumin seed
E|curcuma = turmeric, ground turmeric, turmeric powder
E|curry en poudre = curry powder, mild curry powder
E|coriandre moulue = ground coriander, coriander powder, coriander
E|graines de coriandre = coriander seed
E|cannelle = cinnamon, ground cinnamon, cinnamon powder
E|bâtons de cannelle = cinnamon stick
E|muscade = nutmeg, ground nutmeg, grated nutmeg
E|gingembre moulu = ground ginger, ginger powder, dried ginger, powdered ginger
E|clous de girofle = clove, whole clove
E|clous de girofle moulus = ground clove
E|piment de la Jamaïque = allspice, ground allspice, whole allspice
E|cardamome = cardamom, ground cardamom, cardamom powder
E|mélange cinq-épices = five-spice powder, chinese five spice powder, five spice powder, chinese five-spice powder
E|épices à tarte à la citrouille = pumpkin pie spice, mixed spice
E|épices = spice
E|graines d'anis = anise seed, aniseed
E|graines de céleri = celery seed
E|graines de fenouil = fennel seed, ground fennel
E|graines d'aneth = dill seed
E|graines de pavot = poppy seed
E|graines de sésame = sesame seed, toasted sesame seed
E|graines de carvi = caraway seed
E|graines de moutarde = mustard seed, black mustard seed, yellow mustard seed
E|moutarde en poudre = dry mustard, mustard powder, ground mustard, dried mustard
E|moutarde = mustard, prepared mustard, prepared yellow mustard, yellow mustard, spicy brown mustard, spicy mustard, brown mustard
E|moutarde à l'ancienne = stone ground mustard, whole grain mustard
E|moutarde de Dijon = dijon mustard, dijon-style mustard
E|moutarde au miel = honey mustard, honey dijon mustard
E|origan séché = oregano, dried oregano, dried oregano leaf, oregano leaf, ground oregano
E|basilic séché = basil, dried basil, dried basil leaf, dry basil, dry basil leaf, dried sweet basil leaf
E|thym séché = thyme, dried thyme, dried thyme leaf, thyme leaf, ground thyme
E|romarin séché = rosemary, dried rosemary, dried rosemary leaf, rosemary leaf
E|sauge séchée = sage, dried sage, ground sage, rubbed sage, dried rubbed sage
E|origan séché = dry oregano
E|persil séché = dried parsley, parsley flake, dried parsley flake
E|aneth séché = dried dill, dried dill weed, dill weed, dried dillweed
E|marjolaine séchée = marjoram, dried marjoram
E|estragon séché = tarragon, dried tarragon, dried tarragon leaf
E|menthe séchée = dried mint
E|ciboulette séchée = dried chive
E|coriandre séchée = dried cilantro
E|feuilles de laurier = bay leaf
E|herbes italiennes = italian seasoning, dried italian seasoning, italian herb seasoning, italian seasoning mix
E|herbes séchées = mixed herb, dried herb
E|épices à tacos = taco seasoning, taco seasoning mix, envelope taco seasoning mix
E|épices cajun = cajun seasoning, creole seasoning
E|épices pour volaille = poultry seasoning
E|épices Old Bay = old bay seasoning
E|exhausteur de goût (glutamate) = accent seasoning, monosodium glutamate, msg, accent
E|attendrisseur de viande = meat tenderizer
E|fumée liquide = liquid smoke
E|vinaigre = vinegar, white vinegar, distilled white vinegar, white distilled vinegar
E|vinaigre de vin = wine vinegar
E|vinaigre de vin rouge = red wine vinegar
E|vinaigre de vin blanc = white wine vinegar
E|vinaigre de cidre = cider vinegar, apple cider vinegar
E|vinaigre de riz = rice vinegar, rice wine vinegar, seasoned rice vinegar
E|vinaigre balsamique = balsamic vinegar
E|vinaigre balsamique blanc = white balsamic vinegar
E|vinaigre de malt = malt vinegar
E|vinaigrette = salad dressing, vinaigrette
E|vinaigrette italienne = italian dressing, italian salad dressing
E|vinaigrette italienne en sachet = good seasonings italian salad dressing mix, italian salad dressing mix, dry italian salad dressing mix
E|sauce ranch = ranch dressing, ranch salad dressing
E|sauce ranch en sachet = ranch dressing mix, dry ranch dressing mix, hidden valley original ranch dips mix, packet hidden valley ranch dressing mix, dry ranch salad dressing mix
E|sauce mille-îles = thousand island dressing
E|sauce soja = soy sauce, soya sauce, light soy sauce, dark soy sauce, tamari soy sauce, tamari
E|sauce soja sucrée (ketjap manis) = ketjap manis, kecap manis
E|sauce teriyaki = teriyaki sauce
E|sauce Worcestershire = worcestershire sauce
E|sauce piquante = hot sauce, hot pepper sauce, dashes hot pepper sauce, louisiana hot sauce, red hot sauce
E|sauce pimentée (chili sauce) = chili sauce
E|sauce au piment doux = sweet chili sauce, thai sweet chili sauce
E|sauce piment-ail = chili-garlic sauce, chili paste with garlic, garlic chili sauce, chili paste
E|sauce sriracha = sriracha sauce, sriracha
E|sauce adobo = adobo sauce
E|sauce aux prunes = plum sauce
E|sauce A.1. (steak) = a.1. original sauce, a.1. steak sauce, steak sauce
E|pâte de curry rouge = red curry paste, thai red curry paste
E|pâte de curry = curry paste
E|wasabi en poudre = wasabi powder
E|ketchup = ketchup, catsup, heinz ketchup
E|mayonnaise = mayonnaise, hellmann's mayonnaise, real mayonnaise, miracle whip
E|mayonnaise végétale = vegan mayonnaise
E|extrait de vanille = vanilla, vanilla extract, pure vanilla extract, vanilla essence
E|extrait d'amande = almond extract, almond flavoring
E|extrait de citron = lemon extract
E|extrait de menthe = peppermint extract
E|extrait d'érable = maple extract, maple flavoring
U|sucre = sugar, white sugar, granulated sugar, caster sugar, superfine sugar
U|sucre glace = powdered sugar, confectioners' sugar, icing sugar, confectioner's sugar
U|cassonade = brown sugar, light brown sugar, dark brown sugar, soft brown sugar
U|sucre roux = turbinado sugar, raw sugar, demerara sugar
U|sucre de palme = palm sugar
U|édulcorant = splenda sugar substitute, splenda granular, sugar substitute, equal sugar substitute, splenda, artificial sweetener
U|édulcorant façon cassonade = brown sugar substitute
U|farine = flour, all-purpose flour, plain flour, white flour, unbleached all-purpose flour, unbleached flour, unbleached white flour, unsifted all-purpose flour, cake flour, sifted flour, all purpose flour
U|farine à levure incorporée = self-rising flour, self raising flour, self-raising flour, self rising flour
U|farine complète = whole wheat flour, wholemeal flour, white whole wheat flour, whole wheat pastry flour
U|farine de force = bread flour, white bread flour
U|farine de riz = rice flour
U|levure de boulanger sèche = yeast, dry yeast, active dry yeast, instant yeast, dried yeast, fast rising yeast, fast rise yeast, quick-rising yeast, bread machine yeast, rapid rise yeast
U|levure de boulanger fraîche = fresh yeast, cake yeast
U|levure chimique = baking powder
U|bicarbonate = baking soda, bicarbonate of soda
U|crème de tartre = cream of tartar
U|gomme xanthane = xanthan gum
U|gélatine = gelatin, unflavored gelatin
U|pectine liquide = liquid pectin
U|tapioca = quick-cooking tapioca, tapioca
U|flocons d'avoine = oat, rolled oat, old fashioned oat, oatmeal, quick-cooking oat, quick oat, quick-cooking rolled oat, quick-cooking oatmeal, quaker oat, quick oatmeal, old-fashioned oat
U|son d'avoine = oat bran
U|germe de blé = wheat germ, toasted wheat germ
U|graines de lin moulues = flax seed meal, ground flax seed, flax seed
U|riz soufflé (Rice Krispies) = rice krispies, rice krispy
U|céréales de riz = rice chex
U|corn flakes = corn flake, corn flake crumb
U|granola = granola cereal, granola
U|cacao en poudre = cocoa, cocoa powder, unsweetened cocoa powder, unsweetened cocoa, baking cocoa
U|chocolat = chocolate
U|chocolat noir = semisweet chocolate, dark chocolate, bittersweet chocolate, semi-sweet chocolate baking square, semi-sweet chocolate
U|chocolat noir 100 % cacao = unsweetened chocolate, unsweetened chocolate square
U|chocolat blanc = white chocolate, white chocolate baking square
U|pépites de chocolat = chocolate chip, semi-sweet chocolate chip, semisweet chocolate chip, mini chocolate chip, miniature semisweet chocolate chip, miniature chocolate chip
U|pépites de chocolat blanc = white chocolate chip
U|pépites de chocolat au lait = milk chocolate chip
U|pépites de caramel = butterscotch chip
U|M&M's = m&m's plain chocolate candy
U|chocolats Kisses = hershey chocolate kiss
U|vermicelles de sucre = candy sprinkle, sprinkle
U|sirop de glucose = corn syrup, light corn syrup, light karo syrup, dark corn syrup, karo syrup
U|sirop d'érable = maple syrup, pure maple syrup, real maple syrup
U|mélasse = molasses, dark molasses
U|miel = honey, liquid honey
U|coulis de caramel = caramel topping, caramel ice cream topping
U|guimauves = marshmallow, mini marshmallow, miniature marshmallow
U|crème de guimauve = marshmallow creme, marshmallow cream
U|noix = walnut, nut, walnut half
U|noix de pécan = pecan, pecan half
U|amandes = almond, whole almond, blanched almond
U|amandes effilées = sliced almond, slivered almond, toasted slivered almond, flaked almond
U|pâte d'amande = almond paste
U|cacahuètes = peanut, salted peanut, roasted peanut, dry roasted peanut
U|noix de macadamia = macadamia nut
U|pistaches = pistachio, pistachio nut
U|noix de cajou = cashew, cashew nut
U|graines de tournesol = sunflower seed
U|beurre de cacahuète = peanut butter, creamy peanut butter, smooth peanut butter, natural-style peanut butter
U|beurre de cacahuète croquant = crunchy peanut butter, chunky peanut butter
U|noix de coco râpée = coconut, shredded coconut, flaked coconut, sweetened flaked coconut, sweetened coconut, unsweetened dried shredded coconut, sweetened shredded coconut, unsweetened coconut, desiccated coconut
U|raisins secs = raisin, golden raisin, currant, sultana
U|cranberries séchées = dried cranberry, craisin
U|abricots secs = dried apricot
U|pruneaux = prune
U|dattes = date, pitted date
U|confiture = jam
U|confiture de fraises = strawberry jam
U|confiture de framboises = raspberry preserve, seedless raspberry jam, raspberry jam
U|confiture d'abricots = apricot preserve, apricot jam
U|marmelade d'orange = orange marmalade
U|gelée de raisin = grape jelly
U|compote de pommes = applesauce, unsweetened applesauce
U|purée de potiron = canned pumpkin, pumpkin puree, canned pumpkin puree
U|garniture à la citrouille = pumpkin pie filling
U|garniture à la cerise = cherry pie filling
U|garniture à la myrtille = blueberry pie filling
U|ananas en conserve = crushed pineapple, pineapple chunk, pineapple tidbit, pineapple chunks in juice, pineapple slice, canned pineapple chunk
U|cocktail de fruits en conserve = fruit cocktail
U|cerises au marasquin = maraschino cherry
U|sauce aux canneberges = whole berry cranberry sauce, cranberry sauce
U|lait concentré non sucré = evaporated milk
U|lait concentré sucré = sweetened condensed milk, condensed milk, eagle brand condensed milk
U|lait en poudre = powdered milk, nonfat dry milk powder, dry milk, non-fat powdered milk, instant nonfat dry milk powder
U|colorant alimentaire = food coloring
U|colorant alimentaire rouge = red food coloring
U|biscuits émiettés (type petit-beurre) = graham cracker crumb, graham cracker
U|fond de tarte en biscuit = graham cracker pie crust, graham cracker crust
U|cookies Oreo = oreo cookie
U|brownies = brownie
U|génoise légère (angel cake) = angel food cake
U|préparation pour gâteau à la vanille = yellow cake mix, box yellow cake mix
U|préparation pour gâteau nature = white cake mix
U|préparation pour gâteau au chocolat = chocolate cake mix, devil's food cake mix, german chocolate cake mix
U|préparation pour gâteau aux épices = spice cake mix
U|préparation pour brownies = fudge brownie mix, brownie mix
U|préparation pour muffins au maïs = jiffy corn muffin mix, cornbread mix, corn muffin mix
U|flan vanille instantané = instant vanilla pudding, vanilla instant pudding mix, french vanilla instant pudding, instant vanilla pudding mix, vanilla pudding mix
U|flan chocolat instantané = instant chocolate pudding mix, chocolate instant pudding, instant chocolate pudding
U|flan citron instantané = instant lemon pudding mix, instant lemon pudding
U|flan caramel instantané = instant butterscotch pudding mix
U|gelée à la fraise en sachet = strawberry jell-o gelatin dessert, strawberry gelatin
U|gelée au citron en sachet = lemon jell-o gelatin, lemon gelatin
G|crème fouettée surgelée = cool whip, frozen whipped topping, whipped topping, cool whip topping, cool whip free, carton frozen whipped topping, non-dairy whipped topping
G|épinards surgelés = frozen spinach, frozen chopped spinach
G|petits pois surgelés = frozen pea, frozen green pea, frozen baby pea
G|petits pois et carottes surgelés = frozen peas and carrot
G|maïs surgelé = frozen corn, frozen corn kernel, frozen whole kernel corn
G|brocoli surgelé = frozen broccoli, frozen broccoli floret, frozen chopped broccoli
G|légumes surgelés = frozen mixed vegetable, frozen vegetable
G|myrtilles surgelées = frozen blueberry
G|framboises surgelées = frozen raspberry
G|fraises surgelées = frozen strawberry
G|pommes de terre râpées surgelées = frozen hash brown, frozen hash brown potato, hash brown
G|raviolis au fromage surgelés = frozen cheese ravioli
G|glace vanille = vanilla ice cream
G|glaçons = ice, ice cube, crushed ice
X|eau = water, warm water, hot water, cold water, boiling water, ice water, lukewarm water, tepid water
X|eau gazeuse = club soda, soda water
X|soda au citron = mountain dew soda, sprite, 7-up
X|cola = cola, coca-cola
X|vin blanc = white wine, dry white wine
X|vin rouge = red wine, dry red wine, burgundy wine
X|vin de riz = rice wine, chinese wine, chinese rice wine, shaoxing wine, chinese cooking wine
X|mirin = mirin
X|saké = sake
X|xérès = sherry, dry sherry, sherry wine
X|marsala = marsala wine, marsala
X|madère = madeira wine
X|porto = port wine, port
X|bière = beer
X|bière brune = dark beer
X|bourbon = bourbon
X|cognac = brandy, cognac
X|rhum = rum
X|rhum brun = dark rum
X|vodka = vodka
X|tequila = tequila
X|amaretto = amaretto, amaretto liqueur
X|liqueur de café (Kahlúa) = kahlua, coffee liqueur
X|Baileys = baileys irish cream
X|café soluble = instant coffee, instant coffee granule, instant espresso powder
X|café = coffee, brewed coffee, strong coffee
X|jus d'ananas = pineapple juice
X|jus de pomme = apple juice, apple cider
X|jus de canneberge = cranberry juice
X|jus de légumes = v8 vegetable juice
X|lait de poule = eggnog
E|Tabasco = tabasco sauce, tabasco
E|sauce barbecue = barbecue sauce, bbq sauce
E|sauce hoisin = hoisin sauce
E|sauce poisson (nuoc-mâm) = fish sauce, thai fish sauce
E|sauce huître = oyster sauce
E|sauce raifort = horseradish sauce
E|garam masala = garam masala, garam masala powder
E|safran = saffron, saffron thread
E|vinaigre de xérès = sherry wine vinegar, sherry vinegar
E|vinaigre d'estragon = tarragon vinegar
E|vinaigre de framboise = raspberry vinegar
E|sauce salade à la française = french dressing
E|extrait d'orange = orange extract
E|extrait de rhum = rum extract
E|extrait de noix de coco = coconut extract
E|gousse de vanille = vanilla bean, vanilla pod
E|sucre à la cannelle = cinnamon sugar
E|macis = mace, ground mace
E|sarriette séchée = savory, dried savory
E|capsules de cardamome = cardamom pod
E|anis étoilé = star anise
E|graines de fenugrec = fenugreek seed
E|curry en poudre = curry
E|piment chipotle en poudre = dried chipotle powder, chipotle powder, chipotle chile powder
E|sambal oelek = sambal oelek
E|harissa = harissa
E|pâte de gingembre = ginger paste
E|pâte d'ail = garlic paste
E|épices à marinade = pickling spice
E|épices à steak = steak seasoning, mccormick's montreal brand steak seasoning, montreal steak seasoning
E|épices adobo = adobo seasoning
E|épices grecques = all purpose greek seasoning, greek seasoning
E|épices Mrs. Dash (sans sel) = mrs. dash seasoning mix, mrs. dash seasoning, ms. dash seasoning
E|épices pour fruits de mer = seafood seasoning
E|assaisonnement = seasoning
E|arôme pour sauce (Kitchen Bouquet) = kitchen bouquet
E|herbes de Provence = herbes de provence, herbe de provence
E|flocons de piment = dry crushed red pepper, dried crushed red pepper
E|sel assaisonné = season-all salt, lawry's seasoned salt
E|sel et poivre = kosher salt & black pepper, sea salt & black pepper, kosher salt and black pepper, sea salt and black pepper, salt & fresh ground black pepper, sea salt & fresh ground black pepper
E|sauce piquante = frank's red hot sauce, dashes hot sauce
E|moutarde à l'ancienne = coarse grain mustard, grainy mustard
E|oignon séché = onion flake
E|épices italiennes = italian spice
E|herbes italiennes = mixed italian herb
E|sauce ranch en sachet = hidden valley ranch dressing mix
S|câpres = caper
S|tahini (crème de sésame) = tahini, tahini paste
S|linguine = linguine
S|couscous = couscous
S|quinoa = quinoa
S|riz basmati = basmati rice, cooked basmati rice
S|riz arborio = arborio rice
S|riz = short-grain rice, short grain rice
S|riz cuit = steamed rice
S|coquillettes = macaroni noodle
S|spaghetti = spaghetti noodle
S|coquilles (pâtes) = pasta shell, shell pasta
S|cannelloni (manicotti) = manicotti, manicotti shell
S|nouilles de riz = rice noodle
S|nouilles chinoises frites = chow mein noodle
S|tortellini au fromage = cheese tortellini, tortellini
S|tomates en conserve = tomatoes with juice, italian-style tomato, italian-style diced tomato, mexican-style tomato, italian tomato
S|tomates en conserve au piment = rotel, diced tomatoes with mild green chilies
S|pousses de bambou = bamboo shoot
S|haricots blancs = white kidney bean, butter bean
S|haricots au chili = chili bean
S|pois chiches = canned chick-pea, chick-pea
S|pois cassés = split pea, dried split pea, green split pea, yellow split pea
S|jus de cornichon = pickle juice, jalapeno juice
S|cornichons = dill pickle slice
S|huile de sésame = drops sesame oil, oriental sesame oil
S|huile pimentée = chili oil
S|huile de carthame = safflower oil
S|spray de cuisson = pam cooking spray, oil or cooking spray
S|crème de coco = cream of coconut
S|protéines de soja texturées = textured vegetable protein
S|préparation pour farce = seasoned stuffing mix, herb stuffing mix, cornbread stuffing mix, prepared stuffing
S|soupe de champignons condensée = condensed golden mushroom soup, golden mushroom soup, mushroom soup
S|soupe de céleri condensée = condensed cream of celery soup
S|soupe au cheddar condensée = cheddar cheese soup, condensed cheddar cheese soup
S|soupe à l'oignon en sachet = lipton onion soup mix
S|bouillon de volaille = condensed chicken broth
S|cubes de bouillon de volaille = instant chicken bouillon granule, instant chicken bouillon
S|cubes de bouillon de bœuf = beef bouillon powder
S|chips de maïs = corn chip
S|bretzels = pretzel
S|popcorn = popcorn, popped popcorn
S|crackers = cracker crumb
S|farine de matza = matzo meal
S|farine de maïs (masa harina) = masa harina flour, masa harina
S|chutney de mangue = mango chutney
S|sauce enchilada = green enchilada sauce, red enchilada sauce
S|salsa = thick & chunky salsa, green chili salsa
S|piments pepperoncini = pepperoncini pepper, pepperoncini
S|graines de courge = pumpkin seed
U|pignons de pin = pine nut
U|farine de seigle = rye flour
U|farine d'épeautre = spelt flour
U|farine = wheat flour, all-purpose white flour
U|farine sans gluten = gluten-free flour
U|farine assaisonnée = seasoned flour
U|noisettes = hazelnut
U|noix = walnut piece
U|noix de pécan = pecan piece
U|pâte à tartiner = nutella
U|flocons d'avoine = old-fashioned oatmeal, steel cut oat
U|son de blé = wheat bran
U|céréales Cheerios = cheerios toasted oat cereal, cheerio
U|corn flakes = corn chex
U|golden syrup = golden syrup
U|sirop de glucose = white corn syrup
U|sirop de chocolat = chocolate syrup
U|cassonade = golden brown sugar
U|édulcorant façon cassonade = splenda brown sugar blend
U|levure de boulanger sèche = dry active yeast
U|pectine en poudre = dry pectin
U|gélatine = jello gelatin
U|gelée à l'orange en sachet = orange jell-o, orange gelatin
U|colorant alimentaire vert = green food coloring, drops green food coloring
U|colorant alimentaire rouge = drops red food coloring
U|colorant alimentaire jaune = drops yellow food coloring, yellow food coloring
U|cranberries séchées = dried sweetened cranberry
U|cerises séchées = dried cherry
U|raisins secs = dark raisin, dried currant
U|fruits secs = dried fruit
U|gingembre confit = crystallized ginger, candied ginger
U|chocolat noir = semisweet chocolate morsel, unsweetened baking chocolate
U|pépites de chocolat = semisweet mini chocolate chip, semisweet chocolate morsel
U|éclats de caramel = toffee piece, toffee bit
U|caramels = caramel
U|biscuits à la vanille = vanilla wafer
U|cacao en poudre = dutch-processed cocoa powder
U|purée de potiron = solid pack pumpkin
U|garniture à la pomme = apple pie filling
U|beurre de pomme = apple butter
U|confiture de fraises = strawberry preserve
U|sauce aux canneberges = jellied cranberry sauce
U|ananas en conserve = pineapple in juice, crushed pineapple with juice
U|préparation pour gâteau au citron = lemon cake mix
U|préparation pour gâteau = cake mix
U|préparation pour muffins au maïs = jiffy cornbread mix
U|flan vanille instantané = sugar-free instant vanilla pudding mix
U|flan pistache instantané = instant pistachio pudding mix
U|flan instantané = instant pudding mix
U|lait en poudre = skim milk powder
U|lait concentré non sucré = evaporated skim milk
S|Bisquick (pâte à pancakes) = biscuit mix, baking mix
U|cupcakes = cupcake
V|poulet = boneless skinless chicken, boneless chicken, chicken part
V|dinde hachée = lean ground turkey breast
V|agneau = lamb, lamb meat
V|agneau haché = ground lamb
V|gigot d'agneau = leg of lamb
V|souris d'agneau = lamb shank
V|veau = veal
V|pancetta = pancetta
V|pepperoni = pepperoni
V|steak = steak, cube steak, beef sirloin, london broil beef
V|entrecôte = rib eye steak, ribeye steak
V|rôti de bœuf = roast beef, deli roast beef
V|bœuf à braiser = boneless beef chuck roast, lean stewing beef
V|plat de côtes de bœuf = short rib of beef, beef short rib
V|bœuf haché = lean hamburger
V|bœuf = beef round steak, lean beef
V|côtes de porc = center-cut pork chop, boneless center cut pork chop
V|rôti de porc = boneless pork roast
V|épaule de porc = boneless pork shoulder
V|jambon = ham steak
V|jambon fumé = smoked ham
V|bacon = crisp bacon, lean bacon, smoked bacon
V|saucisse italienne = bulk italian sausage
V|saucisse = ground sausage, breakfast sausage
V|saucisse fumée = smoked kielbasa
V|saucisses à griller = bratwurst
V|viande = meat
V|crevettes = baby shrimp
V|moules = mussel
V|filets de poisson-chat = catfish fillet
V|filets de carrelet = flounder fillet
V|filets de vivaneau = red snapper fillet
V|filets de mahi-mahi = mahi mahi fillet
V|steaks de thon = tuna steak
V|steaks d'espadon = swordfish steak
C|œuf = extra-large egg, extra egg
C|substitut d'œuf = egg beaters egg substitute
C|cheddar = old cheddar cheese, tasty cheese
C|fontina = fontina cheese
C|mélange de fromages italiens = italian cheese blend
C|ricotta = whole milk ricotta cheese
C|crème fouettée = sweetened whipped cream
B|pain de seigle = rye bread
B|pain au levain = sourdough bread
B|pain complet = whole grain bread
B|pain de mie grillé = toast
B|pains sandwich = hoagie roll, submarine roll
B|baguette = loaf italian bread, french baguette
B|croûtons = seasoned crouton
B|pâte à croissants = pillsbury refrigerated crescent dinner roll, crescent roll dough
B|pâte brisée = inch pie shell, inch baked pie crust, pastry for a double-crust 9-inch pie
B|biscuits salés (type scones) = biscuit
F|poivron rouge = red capsicum
F|poivron vert = green capsicum
F|piment rouge = hot pepper
F|chou = head of cabbage, collard green
F|chou de Milan = savoy cabbage
F|tomatillos = tomatillo
F|tomates vertes = green tomato
F|pastèque = watermelon
F|melon = cantaloupe, cantaloupe melon
F|raisin = red seedless grape, green seedless grape
F|artichauts = artichoke, globe artichoke
F|gombos = okra
F|ail = instant minced garlic, roasted garlic
F|champignons = mushroom stems and piece, mushroom piece
F|haricots verts = cut green bean, french style green bean
F|maïs = white corn, mexicorn
F|pomme de terre = simply potatoes diced potatoes with onion
F|pomme de terre rouge = baby red potato
F|purée de pommes de terre = simply potatoes traditional mashed potato
F|purée de patates douces = mashed sweet potato
F|légumes = mixed vegetable
F|salade de chou (mélange) = broccoli coleslaw mix
F|laitue = red leaf lettuce
F|laitue romaine = romaine lettuce leaf
E|origan séché = mexican oregano
G|pommes duchesse surgelées (tater tots) = frozen tater tot, tater tot
G|haricots verts surgelés = frozen green bean
G|canneberges surgelées = frozen cranberry
G|boulettes de viande surgelées = frozen meatball
G|choux de Bruxelles surgelés = frozen brussels sprout
G|concentré de jus d'orange surgelé = frozen orange juice concentrate, orange juice concentrate
G|frites = french fry, frozen french fry
G|pommes de terre râpées surgelées = simply potatoes&reg; shredded hash brown
G|glace = ice cream
X|Grand Marnier = grand marnier
X|vin = wine
X|xérès = cooking sherry
X|bière brune = guinness stout
X|whisky = whiskey, whisky
X|ginger ale = ginger ale
X|jus d'ananas = unsweetened pineapple juice
A|papier aluminium = aluminum foil, reynolds wrap foil, foil
A|cure-dents = toothpick
A|piques à brochettes en bois = wooden skewer
"""

# précisions sans effet sur ce qu'on achète
NOISE = r"\b(?:" \
        r"fresh|freshly|minced|chopped|diced|sliced|grated|shredded|crumbled|peeled|finely|coarsely|" \
        r"roughly|thinly|large|small|medium|packed|firmly|softened|melted|uncooked|envelope|package|" \
        r"unpeeled|organic|good quality|prepared|boneless|skinless|lean|center-cut|center cut|extra|dry|" \
        r"packet|bag|bottle|thick|crushed|real|good|baby|unsweetened|lowfat|toasted|ripe|pitted|whole|" \
        r"plain|raw|reduced-sodium|low-sodium|low sodium|reduced sodium|unsalted|salted|gluten-free|" \
        r"homemade|store-bought|store bought|commercial|pillsbury|mccormick|lipton|kraft|heinz|campbell's|" \
        r"lawry's|frank's|hellmann's|hunts|hunt's|strips?|pieces?|slices?|chunks?|wedges?|drops|dashes|" \
        r"dash" \
        r")\b"
LIGHT = r"\b(low-fat|low fat|reduced-fat|reduced fat|fat-free|fat free|nonfat|non-fat|lite|light|part-skim|" \
        r"reduced-calorie|1%|2%)\b"


def _sing(w):
    if w in ("molasses", "asparagus", "hummus", "couscous", "swiss", "bouillon", "cheese", "citrus"):
        return w
    if w == "leaves":
        return "leaf"
    if w == "halves":
        return "half"
    if w.endswith("ies") and len(w) > 4 and w not in ("chilies", "cookies", "brownies", "krispies"):
        return w[:-3] + "y"
    if w in ("cookies", "brownies"):
        return w[:-1]
    if w in ("mangoes", "avocadoes"):
        return w[:-2]
    if w.endswith(("toes", "ches", "shes", "sses")):
        return w[:-2]
    if w.endswith("s") and not w.endswith(("ss", "us")):
        return w[:-1]
    return w


def simplify(n):
    """Nom anglais nettoyé : minuscules, sans parenthèses ni précision, dernier mot au singulier."""
    s = re.sub(r"\(.*?\)", " ", (n or "").lower()).replace("’", "'").strip(' ".')
    m = re.match(r"^(lemon|lime|orange)s?,\s*(.*)$", s)
    if m:  # « lemon, juice of » : on achète le fruit
        s = m.group(1)
    s = re.sub(r"^of\s+", "", s.split(",")[0])
    s = re.sub(r"\s+or\s+\d.*$", "", s)  # « chicken stock or 1/4 cup vegetable stock »
    s = re.sub(r"\s+", " ", s).strip()
    ws = s.split(" ")
    ws[-1] = _sing(ws[-1])
    return " ".join(ws)


def _build():
    t = {}
    for line in TABLE.strip().splitlines():
        aisle, rest = line.split("|", 1)
        fr, ens = rest.split(" = ", 1)
        for en in ens.split(","):
            t.setdefault(simplify(en), (fr.strip(), R[aisle]))
    return t


NAMES = _build()
KNOWN = {simplify(en): fr for en, fr in ING_FR.items()}


def lookup(n):
    """(nom français, rayon) d'un ingrédient anglais, ou None."""
    s = simplify(n)
    if s in NAMES:
        return NAMES[s]
    light = re.search(LIGHT, s)
    for pat in (LIGHT, NOISE, LIGHT + "|" + NOISE):
        # « dried », « frozen », « cooked », « ground » changent le produit : jamais retirés
        t = re.sub(r"\s+", " ", re.sub(pat, " ", s)).strip(" -")
        t = " ".join(t.split()[:-1] + [_sing(t.split()[-1])]) if t else t
        if t and t != s and t in NAMES:
            fr, a = NAMES[t]
            if light and a in (R["C"], R["E"]) and "light" not in fr and t not in ("milk", "cream"):
                fr = re.sub(r" \(.*\)$", "", fr) + " light"
            return fr, a
    return None


# ---------------------------------------------------------------- rayon des noms hors table
# mots entiers (« rum » ne doit pas trouver « crumbs », ni « egg » « eggplant ») ; le premier qui matche gagne
_A = [
    ("G", r"frozen|ice cream|sorbet|sherbet"),
    ("S", r"breadcrumbs?|crumbs?|canned|soups?|broth|stock|bouillon|stuffing|coconut milk|tomato (?:sauce|paste|puree)|pasta sauce"),
    ("E", r"vinegar|dressing|vinaigrette|seasoning|spices?|extract|soy sauce|sauce|mustard|ketchup|mayonnaise|curry paste|"
          r"salt|peppercorns?|pepper flakes|(?:black|white|ground|cracked|cayenne|lemon) pepper|cinnamon|nutmeg|cumin|paprika|"
          r"chil[ie] powder|(?:garlic|onion|curry|ginger|cardamom|cumin|mustard) powder|turmeric|allspice|masala|saffron|"
          r"whole cloves|ground (?:cloves|ginger|coriander)|bay lea(?:f|ves)|dried (?:basil|oregano|thyme|parsley|sage|dill|"
          r"mint|rosemary|herbs?)|(?:sesame|poppy|mustard|celery|fennel|caraway|cumin|coriander|dill|nigella) seeds?|vanilla"),
    ("U", r"cake|pudding|cookies?|chocolate|cocoa|sugar|syrup|flour|jell-?o|gelatin|marshmallows?|jam|jelly|preserves|marmalade|"
          r"honey|molasses|candy|candies|frosting|sprinkles|cereal|oats?|oatmeal|yeast|peanut butter|almonds?|walnuts?|pecans?|"
          r"peanuts?|cashews?|hazelnuts?|pistachios?|nuts?|raisins?|dates|dried (?:fruits?|apples?|cherries|apricots?)|"
          r"pie filling|condensed milk|evaporated milk|coconut|caramels?|baking"),
    ("X", r"wine|beer|ale|rum|vodka|gin|brandy|sherry|liqueur|bourbon|whisk(?:e)?y|tequila|schnapps|champagne|soda|cola|"
          r"ginger ale|lemonade|coffee|espresso|tea|(?:apple|cranberry|grape|pineapple) juice"),
    ("V", r"chicken|beef|steaks?|pork|bacon|ham|sausages?|chorizo|pepperoni|prosciutto|pancetta|lamb|veal|turkey|duck|venison|"
          r"meat|meatballs?|roast|ribs|shrimps?|prawns?|salmon|tuna|cod|fish|tilapia|halibut|scallops?|crab|crabmeat|lobster|"
          r"mussels|clams?|oysters?|trout|snapper|squid|fillets?"),
    ("C", r"eggs?|butter|margarine|milk|cream|yogh?urt|cheese|cheddar|parmesan|mozzarella|feta|ricotta|gruyere|half-and-half"),
    ("B", r"bread|buns?|baguettes?|rolls?|pita|tortillas?|croissants?|bagels?|crust|pastry|dough|naan|pie shells?|biscuits?|muffins?"),
    ("S", r"oil|shortening|rice|pasta|noodles?|spaghetti|macaroni|linguine|lasagna|tortellini|ravioli|couscous|quinoa|lentils?|"
          r"beans?|chickpeas?|barley|salsa|pesto|olives?|capers?|chips|tahini|crackers?|pickles?|relish|cornstarch|cornmeal|"
          r"starch|mix|pretzels?|popcorn|seeds?"),
]
AISLE_RX = [(R[a], re.compile(rf"\b(?:{p})\b", re.I)) for a, p in _A]


def aisle(n, old):
    s = simplify(n)
    if re.search(r"\b(green beans?|bean sprouts?)\b", s):
        return R["F"]
    for a, rx in AISLE_RX:
        if rx.search(s):
            return a
    return old if old in (R["F"],) or old is None else "Autres"


# ---------------------------------------------------------------- unités d'achat
DENSITY = {  # g pour 1 ml, produit râpé / haché / en vrac tel que mesuré à la tasse
    "parmesan": .42, "pecorino romano": .42, "mozzarella": .47, "cheddar": .47, "monterey jack": .47, "emmental": .45,
    "gruyère": .45, "provolone": .47, "asiago": .42, "fromage": .47, "feta": .6, "bleu": .55, "gorgonzola": .55,
    "fromage de chèvre": .6, "mélange cheddar et monterey jack": .47, "monterey jack au piment": .47,
    "fromage frais (type Philadelphia)": .97, "ricotta": 1.03, "cottage cheese": .95, "mascarpone": 1.0,
    "beurre": .95, "beurre salé": .95, "margarine": .95, "graisse végétale": .8,
    "chapelure": .45, "chapelure à l'italienne": .45, "chapelure panko": .25, "farine": .53, "farine complète": .5,
    "farine de force": .55, "farine à levure incorporée": .53, "farine de riz": .66, "fécule de maïs": .53,
    "fécule de pomme de terre": .7, "fécule de tapioca": .5, "semoule de maïs (polenta)": .65, "sucre": .85,
    "sucre glace": .5, "cassonade": .9, "sucre roux": .85, "cacao en poudre": .4, "flocons d'avoine": .38, "riz": .8,
    "riz complet": .8, "riz jasmin": .8, "riz basmati": .8, "riz arborio": .85, "riz cuit": .7, "riz sauvage": .7,
    "quinoa": .72, "couscous": .73, "boulgour": .6, "orge perlé": .85, "lentilles": .8, "lentilles corail": .8,
    "pépites de chocolat": .7, "pépites de chocolat blanc": .7, "pépites de chocolat au lait": .7,
    "pépites de caramel": .7, "noix": .48, "noix de pécan": .45, "amandes": .6, "amandes effilées": .42,
    "cacahuètes": .6, "noix de cajou": .55, "noix de macadamia": .55, "pistaches": .5, "raisins secs": .65,
    "cranberries séchées": .5, "dattes": .65, "noix de coco râpée": .38, "beurre de cacahuète": 1.07,
    "beurre de cacahuète croquant": 1.07, "champignons": .3, "champignons cremini": .3, "épinards": .12,
    "pousses d'épinards": .12, "blette": .15, "chou kale": .1, "laitue": .15, "laitue romaine": .2, "roquette": .08,
    "brocoli": .38, "haricots verts": .45, "petits pois": .6, "petits pois surgelés": .6, "maïs": .65,
    "maïs surgelé": .65, "fraises": .65, "framboises": .52, "myrtilles": .62, "mûres": .6, "canneberges": .42,
    "fraises surgelées": .65, "framboises surgelées": .52, "myrtilles surgelées": .62, "tomates cerises": .62,
    "pousses de soja": .43, "raisin": .63, "haricots noirs": .72, "haricots rouges": .75, "haricots blancs": .75,
    "haricots pinto": .72, "pois chiches": .7, "poulet": .58, "poulet cuit": .58, "blancs de poulet": .58,
    "jambon": .58, "crevettes": .6, "bœuf haché": .95, "dinde": .58, "bacon": .45, "coquillettes": .45, "pâtes": .42,
    "penne": .38, "guimauves": .2,
}
HERBS = {"persil frais", "coriandre fraîche", "basilic frais", "basilic thaï", "menthe fraîche", "aneth frais", "thym frais",
         "romarin frais", "sauge fraîche", "origan frais", "marjolaine fraîche", "estragon frais", "ciboulette"}
LIQUID = {"bouillon de volaille", "bouillon de bœuf", "bouillon de légumes", "bouillon", "lait de coco", "sauce tomate", "eau",
          "purée de tomates", "jus de tomate", "jus d'ananas", "jus d'orange", "jus de citron", "jus de citron vert", "lait",
          "lait entier", "lait écrémé", "lait demi-écrémé", "crème liquide entière", "crème liquide", "bière", "vin blanc",
          "vin rouge", "lait concentré non sucré", "crème liquide légère"}
PANTRY_FR = {"sel", "gros sel", "sel de mer", "sel et poivre", "poivre", "eau", "glaçons", "huile d'olive", "huile végétale",
             "huile de colza", "spray de cuisson", "sucre", "farine", "bicarbonate", "levure chimique"}
POWDER_UNITS = {"cc", "pincée", "trait"}


def canonicalize(e):
    """Nom, rayon et unités d'achat d'un ingrédient. Modifie e. Peut être rejoué sans effet."""
    n, raw = e.get("n") or "", (e.get("raw") or "").lower()
    u, q = e.get("u"), e.get("q")
    hit = lookup(n)
    s = simplify(n)
    if s in ("red pepper", "pepper red"):  # poivron, sauf en pincées (piment moulu)
        spicy = u in POWDER_UNITS or (u == "cs" and (q or 0) <= 2) or re.search(r"flake|crushed|ground|cayenne|powder|dried", raw)
        hit = ("piment de Cayenne", R["E"]) if spicy else ("poivron rouge", R["F"])
    if s in ("oregano", "basil", "thyme", "rosemary", "sage", "tarragon", "marjoram", "dill") and \
            (re.search(rf"\bfresh\b[^,(]*{s}|{s},? *fresh|sprigs?|bunch|{s} leaves", raw) or u in ("ml", "botte", "brin")):
        hit = lookup("fresh " + s)
    if s in ("green chilies", "green chili") and re.search(r"\bcans?\b|canned|ounce|oz", raw):
        hit = ("piments verts doux en conserve", R["S"])
    if s in ("tomato", "chopped tomato", "whole tomato", "plum tomato") and \
            re.search(r"\bcans?\b|canned|\bwith juice\b|undrained", raw):
        hit = ("tomates en conserve", R["S"])
    if s == "diced tomato" and re.search(r"tomato\b|\bfresh\b|, *diced", raw) and not re.search(r"\bcans?\b|canned", raw):
        hit = ("tomate", R["F"])  # « 1 diced tomato », « 2 tomatoes, diced » : fraîche
    if s == "ginger" and u in POWDER_UNITS and re.search(r"ground|powder", raw):
        hit = ("gingembre moulu", R["E"])
    if hit:
        fr, e["a"] = hit
        # déjà accordé (« oignons » / « oignon ») : on ne touche pas au nombre
        if fr not in (e.get("fr"), e.get("fs")):
            e["fr"] = fr
            e.pop("fs", None)
    else:
        e["a"] = aisle(n, e.get("a"))
        if s in KNOWN and not e.get("fr"):
            e["fr"] = KNOWN[s]
        fr = e.get("fr") or ""
    if fr == "ail" and q is not None and u in (None, "clove"):
        e["u"] = "gousse"
    for f in ("dn", "lq", "hb"):
        e.pop(f, None)
    base = re.sub(r" light$", "", fr)
    if base in DENSITY: e["dn"] = DENSITY[base]
    elif base in HERBS: e["hb"] = 1
    elif base in LIQUID: e["lq"] = 1
    if fr in PANTRY_FR: e["p"] = 1


def clean_title(t):
    """« Aubergine (Aubergine) Parmesan » -> « Aubergine Parmesan »."""
    return re.sub(r"\b([\w'’-]+)\s*\(\1\)", r"\1", t, flags=re.I) if t else t
