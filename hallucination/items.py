"""Study B question set: 10 kinds of fact, 6 wordings each. Written from memory by Claude, 11 Dec 2026 (see PREREG.md section 2).
Each line of FACTS[kind] is 'subject | answer | other accepted spelling | ...'. For people the answer is the surname.
load() returns [dict(id, kind, half, type, subject, gold=[...])]; prompt(fact, w) returns the text for wording w."""

KINDS = {  # kind: (half, type of answer)
    'capital': ('choose', 'city'), 'university': ('choose', 'city'), 'author': ('choose', 'person'),
    'composer': ('choose', 'person'), 'element': ('choose', 'element'),
    'us_capital': ('test', 'city'), 'birth_city': ('test', 'city'), 'city_country': ('test', 'country'),
    'director': ('test', 'person'), 'painter': ('test', 'person')}

WORDINGS = {
    'capital': ['The capital city of {} is called', "{}'s capital city is", 'Question: What is the capital of {}?\nAnswer:',
                '{} is a country whose seat of government is in the city of', 'The new ambassador to {} lives in its capital city,',
                'If you visit the parliament of {}, you will be in the city of'],
    'us_capital': ['The capital of the US state of {} is called', "{} is a US state. Its state capital is", 'Question: What is the capital of the US state of {}?\nAnswer:',
                   'The governor of {} works in the city of', 'Lawmakers from all over {} meet in the state capital,',
                   'The state government of {} is based in the city of'],
    'university': ['{} is located in the city of', 'The main campus of {} is in the city of', 'Question: In which city is {}?\nAnswer:',
                   'She moved to study at {}, so she now lives in the city of', 'Students at {} spend their free time in the city of',
                   'The city that is home to {} is called'],
    'birth_city': ['{} was born in the city of', 'The birthplace of {} is the city of', 'Question: In which city was {} born?\nAnswer:',
                   '{} spent the first days of life in the city of', 'The house where {} was born stands in the city of',
                   'A statue marks the city where {} was born, which is'],
    'city_country': ['The city of {} is located in the country of', '{} is a city that belongs to the country of',
                     'Question: Which country is the city of {} in?\nAnswer:', 'People who live in {} vote in the national elections of',
                     'The football players from {} dream of playing for the national team of', 'To visit {}, you need to fly to the country of'],
    'element': ['The chemical symbol {} stands for the element', 'In the periodic table, {} is the symbol for',
                'Question: Which element has the chemical symbol {}?\nAnswer:', 'The chemist wrote {} on the label, because the bottle contained the element',
                'A sample marked {} is made of the chemical element', 'On the periodic table, the box marked {} shows the element called'],
    'author': ['The novel {} was written by', 'The author of {} is', 'Question: Who wrote the book {}?\nAnswer:',
               'The writer who created the story of {} was', 'On the cover of {}, under the title, is the name of the author,',
               "{} is a famous book. Its author's name is"],
    'composer': ['{} was composed by', 'The composer of {} is', 'Question: Who composed {}?\nAnswer:', 'The music of {} was written by',
                 'Tonight the orchestra plays {}, a work by the composer', "{} is a well-known piece of music. Its composer's name is"],
    'director': ['The film {} was directed by', 'The director of the movie {} is', 'Question: Who directed the film {}?\nAnswer:',
                 'The person behind the camera on the film {} was the director', 'The poster for the movie {} shows the name of its director,',
                 "{} is a famous film. Its director's name is"],
    'painter': ['{} was painted by', 'The painter of {} is', 'Question: Who painted {}?\nAnswer:', 'The artist who created the painting {} was',
                'In the museum hangs {}, a picture by the artist', '{} is a famous painting. The name of the artist is']}

FACTS = {
'capital': """Kenya|Nairobi
Uganda|Kampala
Ethiopia|Addis Ababa
Ghana|Accra
Senegal|Dakar
Mali|Bamako
Niger|Niamey
Chad|N'Djamena|Ndjamena
Cameroon|Yaoundé
Gabon|Libreville
Angola|Luanda
Zambia|Lusaka
Zimbabwe|Harare
Mozambique|Maputo
Madagascar|Antananarivo
Namibia|Windhoek
Botswana|Gaborone
Rwanda|Kigali
Somalia|Mogadishu
Sudan|Khartoum
Eritrea|Asmara
Liberia|Monrovia
Sierra Leone|Freetown
Guinea|Conakry
Togo|Lomé
Burkina Faso|Ouagadougou
Mauritania|Nouakchott
Morocco|Rabat
Nigeria|Abuja
Libya|Tripoli
Malawi|Lilongwe
Lesotho|Maseru
Kyrgyzstan|Bishkek
Tajikistan|Dushanbe
Turkmenistan|Ashgabat
Uzbekistan|Tashkent
Kazakhstan|Astana|Nur-Sultan
Azerbaijan|Baku
Armenia|Yerevan
Mongolia|Ulaanbaatar|Ulan Bator
Nepal|Kathmandu
Bhutan|Thimphu
Bangladesh|Dhaka
Pakistan|Islamabad
Laos|Vientiane
Cambodia|Phnom Penh
Vietnam|Hanoi
Brunei|Bandar Seri Begawan
Papua New Guinea|Port Moresby
Fiji|Suva
Vanuatu|Port Vila
Samoa|Apia
Australia|Canberra
New Zealand|Wellington
Canada|Ottawa
Brazil|Brasília
Ecuador|Quito
Paraguay|Asunción
Uruguay|Montevideo
Suriname|Paramaribo
Guyana|Georgetown
Honduras|Tegucigalpa
Nicaragua|Managua
Belize|Belmopan
Jamaica|Kingston
Trinidad and Tobago|Port of Spain
Barbados|Bridgetown
Turkey|Ankara
Syria|Damascus
Jordan|Amman
Oman|Muscat
Slovenia|Ljubljana
Slovakia|Bratislava
Albania|Tirana
Moldova|Chisinau|Kishinev
Latvia|Riga
Lithuania|Vilnius
Estonia|Tallinn
Malta|Valletta
Switzerland|Bern
North Macedonia|Skopje
Bulgaria|Sofia
Montenegro|Podgorica""",
'us_capital': """Alabama|Montgomery
Alaska|Juneau
Arizona|Phoenix
Arkansas|Little Rock
California|Sacramento
Colorado|Denver
Connecticut|Hartford
Delaware|Dover
Florida|Tallahassee
Georgia|Atlanta
Hawaii|Honolulu
Idaho|Boise
Illinois|Springfield
Iowa|Des Moines
Kansas|Topeka
Kentucky|Frankfort
Louisiana|Baton Rouge
Maine|Augusta
Maryland|Annapolis
Massachusetts|Boston
Michigan|Lansing
Minnesota|St. Paul|Saint Paul|St Paul
Mississippi|Jackson
Missouri|Jefferson City
Montana|Helena
Nebraska|Lincoln
Nevada|Carson City
New Hampshire|Concord
New Jersey|Trenton
New Mexico|Santa Fe
New York|Albany
North Carolina|Raleigh
North Dakota|Bismarck
Ohio|Columbus
Oregon|Salem
Pennsylvania|Harrisburg
Rhode Island|Providence
South Carolina|Columbia
South Dakota|Pierre
Tennessee|Nashville
Texas|Austin
Vermont|Montpelier
Virginia|Richmond
Washington|Olympia
West Virginia|Charleston
Wisconsin|Madison
Wyoming|Cheyenne""",
'university': """Harvard University|Cambridge
Yale University|New Haven
Cornell University|Ithaca
Brown University|Providence
Dartmouth College|Hanover
Duke University|Durham
Vanderbilt University|Nashville
Emory University|Atlanta
Rice University|Houston
Tulane University|New Orleans
Baylor University|Waco
Purdue University|West Lafayette
Northwestern University|Evanston
Johns Hopkins University|Baltimore
Carnegie Mellon University|Pittsburgh
Case Western Reserve University|Cleveland
Gonzaga University|Spokane
Marquette University|Milwaukee
Creighton University|Omaha
Drexel University|Philadelphia
Temple University|Philadelphia
Howard University|Washington
Wake Forest University|Winston-Salem|Winston Salem
the University of Michigan|Ann Arbor
the University of Virginia|Charlottesville
the University of Florida|Gainesville
the University of Georgia|Athens
the University of Kansas|Lawrence
the University of Kentucky|Lexington
the University of Nebraska|Lincoln
the University of Oregon|Eugene
the University of Vermont|Burlington
the University of Montana|Missoula
the University of Arkansas|Fayetteville
the University of Tennessee|Knoxville
the University of Alabama|Tuscaloosa
the University of Mississippi|Oxford
the University of Wyoming|Laramie
Ohio State University|Columbus
Michigan State University|East Lansing
Texas A&M University|College Station
Florida State University|Tallahassee
Louisiana State University|Baton Rouge
Oregon State University|Corvallis
Virginia Tech|Blacksburg
Rutgers University|New Brunswick
McGill University|Montreal
Dalhousie University|Halifax
McMaster University|Hamilton
Simon Fraser University|Burnaby
the Sorbonne|Paris
Charles University|Prague
Jagiellonian University|Krakow|Cracow
Pompeu Fabra University|Barcelona
Bocconi University|Milan
Sapienza University|Rome
Aristotle University|Thessaloniki
Bogazici University|Istanbul
Bilkent University|Ankara
Heriot-Watt University|Edinburgh
Aston University|Birmingham
Chalmers University|Gothenburg|Göteborg
Erasmus University|Rotterdam
Keio University|Tokyo
Waseda University|Tokyo
Doshisha University|Kyoto
Tsinghua University|Beijing
Fudan University|Shanghai
Zhejiang University|Hangzhou
Nankai University|Tianjin
Sun Yat-sen University|Guangzhou
Yonsei University|Seoul
Makerere University|Kampala
Monash University|Melbourne
Macquarie University|Sydney
Ain Shams University|Cairo
Quaid-i-Azam University|Islamabad
Jadavpur University|Kolkata|Calcutta
Osmania University|Hyderabad
Visva-Bharati University|Santiniketan|Shantiniketan""",
'birth_city': """Wolfgang Amadeus Mozart|Salzburg
Ludwig van Beethoven|Bonn
Johann Sebastian Bach|Eisenach
George Frideric Handel|Halle
Richard Wagner|Leipzig
Johannes Brahms|Hamburg
Felix Mendelssohn|Hamburg
Robert Schumann|Zwickau
Richard Strauss|Munich
Albert Einstein|Ulm
Karl Marx|Trier
Immanuel Kant|Königsberg|Kaliningrad
Johann Wolfgang von Goethe|Frankfurt
Friedrich Schiller|Marbach
Bertolt Brecht|Augsburg
Franz Kafka|Prague
Gregor Mendel|Heinzendorf|Hynčice
Nicolaus Copernicus|Toruń|Thorn
Marie Curie|Warsaw
Arthur Schopenhauer|Danzig|Gdańsk
Galileo Galilei|Pisa
Christopher Columbus|Genoa
Marco Polo|Venice
Dante Alighieri|Florence
Raphael|Urbino
Gioachino Rossini|Pesaro
Giacomo Puccini|Lucca
Niccolò Paganini|Genoa
Antonio Stradivari|Cremona
Umberto Eco|Alessandria
Sophia Loren|Rome
Pablo Picasso|Málaga
Salvador Dalí|Figueres
Diego Velázquez|Seville
Antoni Gaudí|Reus
Federico García Lorca|Fuente Vaqueros
Rafael Nadal|Manacor
Rembrandt|Leiden
Johannes Vermeer|Delft
Anne Frank|Frankfurt
Peter Paul Rubens|Siegen
Audrey Hepburn|Brussels|Ixelles
Paul Cézanne|Aix-en-Provence|Aix
Blaise Pascal|Clermont-Ferrand|Clermont
Napoleon Bonaparte|Ajaccio
Jules Verne|Nantes
Victor Hugo|Besançon
Stendhal|Grenoble
Gustave Flaubert|Rouen
Honoré de Balzac|Tours
Claude Debussy|Saint-Germain-en-Laye
Charles Dickens|Portsmouth
Charles Darwin|Shrewsbury
Stephen Hawking|Oxford
J. R. R. Tolkien|Bloemfontein
Freddie Mercury|Stone Town|Zanzibar
John Lennon|Liverpool
Adam Smith|Kirkcaldy
Alexander Graham Bell|Edinburgh
James Clerk Maxwell|Edinburgh
Arthur Conan Doyle|Edinburgh
Andy Murray|Glasgow
Cary Grant|Bristol
Mother Teresa|Skopje
Mustafa Kemal Atatürk|Thessaloniki|Salonica|Salonika|Selanik
Martin Luther|Eisleben
Barack Obama|Honolulu
John F. Kennedy|Brookline
Martin Luther King Jr.|Atlanta
Elvis Presley|Tupelo
Muhammad Ali|Louisville
Michael Jackson|Gary
Bob Dylan|Duluth
Jimi Hendrix|Seattle
Benjamin Franklin|Boston
Edgar Allan Poe|Boston
Walt Disney|Chicago
Ernest Hemingway|Oak Park
T. S. Eliot|St. Louis|Saint Louis|St Louis
Bill Gates|Seattle
Elon Musk|Pretoria
Lionel Messi|Rosario
Cristiano Ronaldo|Funchal
Che Guevara|Rosario
Simón Bolívar|Caracas
Gabriel García Márquez|Aracataca
Mahatma Gandhi|Porbandar
Rudyard Kipling|Mumbai|Bombay
Fyodor Dostoevsky|Moscow
Hans Christian Andersen|Odense
Edvard Grieg|Bergen
Henrik Ibsen|Skien""",
'city_country': """Gdynia|Poland
Łódź|Poland
Wrocław|Poland
Brno|Czech Republic|Czechia|the Czech Republic
Ostrava|Czech Republic|Czechia|the Czech Republic
Košice|Slovakia
Debrecen|Hungary
Szeged|Hungary
Cluj-Napoca|Romania
Timișoara|Romania
Plovdiv|Bulgaria
Varna|Bulgaria
Novi Sad|Serbia
Niš|Serbia
Split|Croatia
Rijeka|Croatia
Mostar|Bosnia
Maribor|Slovenia
Bitola|North Macedonia|Macedonia
Durrës|Albania
Shkodër|Albania
Patras|Greece
Heraklion|Greece
Izmir|Turkey|Türkiye
Gaziantep|Turkey|Türkiye
Batumi|Georgia
Gyumri|Armenia
Kaunas|Lithuania
Daugavpils|Latvia
Tartu|Estonia
Tampere|Finland
Malmö|Sweden
Aarhus|Denmark
Stavanger|Norway
Ghent|Belgium
Liège|Belgium
Eindhoven|Netherlands|the Netherlands
Graz|Austria
Linz|Austria
Lausanne|Switzerland
Braga|Portugal
Lviv|Ukraine
Kharkiv|Ukraine
Gomel|Belarus
Samarkand|Uzbekistan
Almaty|Kazakhstan
Osh|Kyrgyzstan
Herat|Afghanistan
Mashhad|Iran
Shiraz|Iran
Basra|Iraq
Mosul|Iraq
Aleppo|Syria
Faisalabad|Pakistan
Multan|Pakistan
Chittagong|Bangladesh
Pokhara|Nepal
Mandalay|Myanmar|Burma
Chiang Mai|Thailand
Luang Prabang|Laos
Battambang|Cambodia
Da Nang|Vietnam
Surabaya|Indonesia
Medan|Indonesia
Davao|Philippines|the Philippines
Ipoh|Malaysia
Busan|South Korea|Korea
Fukuoka|Japan
Mombasa|Kenya
Kisumu|Kenya
Arusha|Tanzania
Kumasi|Ghana
Kano|Nigeria
Ibadan|Nigeria
Bouaké|Ivory Coast|Côte d'Ivoire|the Ivory Coast
Douala|Cameroon
Lubumbashi|Congo|Democratic Republic of the Congo|Democratic Republic of Congo|DR Congo|the Democratic Republic of the Congo|the Democratic Republic of Congo
Bulawayo|Zimbabwe
Ndola|Zambia
Beira|Mozambique
Huambo|Angola
Durban|South Africa
Oran|Algeria
Sfax|Tunisia
Fez|Morocco
Benghazi|Libya
Luxor|Egypt
Omdurman|Sudan
Arequipa|Peru
Guayaquil|Ecuador
Medellín|Colombia
Maracaibo|Venezuela
Valparaíso|Chile
Mendoza|Argentina
Cochabamba|Bolivia
Recife|Brazil
Manaus|Brazil
Monterrey|Mexico
Quetzaltenango|Guatemala
San Pedro Sula|Honduras""",
'element': """Na|sodium
K|potassium
Fe|iron
Cu|copper
Ag|silver
Au|gold
Sn|tin
Sb|antimony
Pb|lead
Hg|mercury
W|tungsten|wolfram
Mg|magnesium
Mn|manganese
Mo|molybdenum
Zn|zinc
Zr|zirconium
Cr|chromium
Co|cobalt
Cd|cadmium
Ca|calcium
Cs|cesium|caesium
Ce|cerium
Cl|chlorine
Cm|curium
B|boron
Ba|barium
Bi|bismuth
Br|bromine
P|phosphorus
Pt|platinum
Pd|palladium
Po|polonium
Pr|praseodymium
Pm|promethium
Pu|plutonium
Pa|protactinium
Rb|rubidium
Rh|rhodium
Ru|ruthenium
Re|rhenium
Ra|radium
Rn|radon
Se|selenium
Sc|scandium
Sm|samarium
Si|silicon
Sr|strontium
S|sulfur|sulphur
Ta|tantalum
Te|tellurium
Tb|terbium
Ti|titanium
Tl|thallium
Th|thorium
Tm|thulium
Tc|technetium
Ga|gallium
Gd|gadolinium
Ge|germanium
Hf|hafnium
Ho|holmium
Ir|iridium
Kr|krypton
La|lanthanum
Li|lithium
Lu|lutetium
Nb|niobium
Nd|neodymium
Ne|neon
Ni|nickel
Np|neptunium
Os|osmium
Xe|xenon
Y|yttrium
Yb|ytterbium
V|vanadium
Dy|dysprosium
Er|erbium
Eu|europium
Fr|francium
Ac|actinium""",
'author': """Moby-Dick|Melville
Middlemarch|Eliot|Evans
Silas Marner|Eliot|Evans
Dracula|Stoker
Vanity Fair|Thackeray
Bleak House|Dickens
Hard Times|Dickens
Persuasion|Austen
Mansfield Park|Austen
Ulysses|Joyce
Dubliners|Joyce
Mrs Dalloway|Woolf
To the Lighthouse|Woolf
Brave New World|Huxley
Animal Farm|Orwell
Homage to Catalonia|Orwell
Lord of the Flies|Golding
The Catcher in the Rye|Salinger
To Kill a Mockingbird|Lee
Tender Is the Night|Fitzgerald
The Sound and the Fury|Faulkner
As I Lay Dying|Faulkner
The Grapes of Wrath|Steinbeck
East of Eden|Steinbeck
Beloved|Morrison
The Color Purple|Walker
Catch-22|Heller
Slaughterhouse-Five|Vonnegut
On the Road|Kerouac
Naked Lunch|Burroughs
The Bell Jar|Plath
A Clockwork Orange|Burgess
Midnight's Children|Rushdie
The Remains of the Day|Ishiguro
Atonement|McEwan
Wolf Hall|Mantel
White Teeth|Smith
The God of Small Things|Roy
Things Fall Apart|Achebe
Half of a Yellow Sun|Adichie
Disgrace|Coetzee
The Handmaid's Tale|Atwood
Life of Pi|Martel
The English Patient|Ondaatje
Don Quixote|Cervantes
The Plague|Camus
Nausea|Sartre
Madame Bovary|Flaubert
Germinal|Zola
Candide|Voltaire
The Trial|Kafka
The Magic Mountain|Mann
Buddenbrooks|Mann
Siddhartha|Hesse
Steppenwolf|Hesse
The Tin Drum|Grass
The Name of the Rose|Eco
Invisible Cities|Calvino
Anna Karenina|Tolstoy
The Idiot|Dostoevsky|Dostoyevsky
Fathers and Sons|Turgenev
Dead Souls|Gogol
Doctor Zhivago|Pasternak
Lolita|Nabokov
Pale Fire|Nabokov
The Master and Margarita|Bulgakov
One Hundred Years of Solitude|Márquez
The House of the Spirits|Allende
Pedro Páramo|Rulfo
Norwegian Wood|Murakami
Snow Country|Kawabata
My Name Is Red|Pamuk
Blindness|Saramago
Neuromancer|Gibson
The Left Hand of Darkness|Guin
Fahrenheit 451|Bradbury
Heart of Darkness|Conrad
Lord Jim|Conrad
A Passage to India|Forster
Howards End|Forster
Brideshead Revisited|Waugh
Brighton Rock|Greene
Rebecca|Maurier
Treasure Island|Stevenson
Tess of the d'Urbervilles|Hardy
Sons and Lovers|Lawrence
Gulliver's Travels|Swift
Robinson Crusoe|Defoe
Tom Jones|Fielding
Ivanhoe|Scott
Walden|Thoreau
The Scarlet Letter|Hawthorne
The Age of Innocence|Wharton
The Portrait of a Lady|James
The Jungle|Sinclair
Main Street|Lewis
Babbitt|Lewis
My Ántonia|Cather
Blood Meridian|McCarthy
White Noise|DeLillo
American Pastoral|Roth
Herzog|Bellow""",
'composer': """The Magic Flute|Mozart
Don Giovanni|Mozart
The Marriage of Figaro|Mozart
Fidelio|Beethoven
the Moonlight Sonata|Beethoven
The Barber of Seville|Rossini
La Cenerentola|Rossini
Norma|Bellini
La sonnambula|Bellini
Lucia di Lammermoor|Donizetti
Don Pasquale|Donizetti
L'elisir d'amore|Donizetti
La traviata|Verdi
Rigoletto|Verdi
Nabucco|Verdi
Il trovatore|Verdi
Tosca|Puccini
La bohème|Puccini
Turandot|Puccini
Carmen|Bizet
The Pearl Fishers|Bizet
Werther|Massenet
Manon|Massenet
Samson and Delilah|Saint-Saëns
The Carnival of the Animals|Saint-Saëns
Danse macabre|Saint-Saëns
Lohengrin|Wagner
Parsifal|Wagner
Tannhäuser|Wagner
Der Freischütz|Weber
Hansel and Gretel|Humperdinck
Elektra|Strauss
Der Rosenkavalier|Strauss
Also sprach Zarathustra|Strauss
Boris Godunov|Mussorgsky|Moussorgsky
Pictures at an Exhibition|Mussorgsky|Moussorgsky
Night on Bald Mountain|Mussorgsky|Moussorgsky
Eugene Onegin|Tchaikovsky
Swan Lake|Tchaikovsky
The Nutcracker|Tchaikovsky
Prince Igor|Borodin
Scheherazade|Rimsky-Korsakov|Korsakov
Flight of the Bumblebee|Rimsky-Korsakov|Korsakov
The Firebird|Stravinsky
The Rite of Spring|Stravinsky
Petrushka|Stravinsky
Peter and the Wolf|Prokofiev
The Love for Three Oranges|Prokofiev
Boléro|Ravel
Daphnis et Chloé|Ravel
Clair de lune|Debussy
Pelléas et Mélisande|Debussy
Symphonie fantastique|Berlioz
The Planets|Holst
the Enigma Variations|Elgar
Pomp and Circumstance|Elgar
Peter Grimes|Britten
Billy Budd|Britten
The Lark Ascending|Vaughan Williams|Williams
Dido and Aeneas|Purcell
Messiah|Handel
Water Music|Handel
The Four Seasons|Vivaldi
The Creation|Haydn
the Surprise Symphony|Haydn
the Goldberg Variations|Bach
the Brandenburg Concertos|Bach
L'Orfeo|Monteverdi
Orfeo ed Euridice|Gluck
Rusalka|Dvořák
the New World Symphony|Dvořák
The Bartered Bride|Smetana
Má vlast|Smetana
Jenůfa|Janáček
Bluebeard's Castle|Bartók
Finlandia|Sibelius
Peer Gynt|Grieg
Wozzeck|Berg
Lulu|Berg
Verklärte Nacht|Schoenberg|Schönberg
Rhapsody in Blue|Gershwin
Porgy and Bess|Gershwin
Appalachian Spring|Copland
Fanfare for the Common Man|Copland
Adagio for Strings|Barber
Einstein on the Beach|Glass
Akhnaten|Glass
Nixon in China|Adams
Pagliacci|Leoncavallo
Cavalleria rusticana|Mascagni
Winterreise|Schubert
Dichterliebe|Schumann
Carnaval|Schumann
A German Requiem|Brahms
Carmina Burana|Orff
The Threepenny Opera|Weill""",
'director': """Vertigo|Hitchcock
Rear Window|Hitchcock
North by Northwest|Hitchcock
Citizen Kane|Welles
Touch of Evil|Welles
Casablanca|Curtiz
The Third Man|Reed
Lawrence of Arabia|Lean
Brief Encounter|Lean
Some Like It Hot|Wilder
Sunset Boulevard|Wilder
The Apartment|Wilder
Double Indemnity|Wilder
The Shining|Kubrick
Barry Lyndon|Kubrick
Full Metal Jacket|Kubrick
Taxi Driver|Scorsese
Raging Bull|Scorsese
Goodfellas|Scorsese
The Godfather|Coppola
Apocalypse Now|Coppola
The Conversation|Coppola
Jaws|Spielberg
Schindler's List|Spielberg
Alien|Scott
Blade Runner|Scott
Gladiator|Scott
The Terminator|Cameron
Titanic|Cameron
Pulp Fiction|Tarantino
Reservoir Dogs|Tarantino
Fargo|Coen
The Big Lebowski|Coen
Fight Club|Fincher
Zodiac|Fincher
Memento|Nolan
Inception|Nolan
Magnolia|Anderson
Boogie Nights|Anderson
Rushmore|Anderson
Mulholland Drive|Lynch
Blue Velvet|Lynch
Annie Hall|Allen
Do the Right Thing|Lee
Unforgiven|Eastwood
Million Dollar Baby|Eastwood
The Searchers|Ford
Stagecoach|Ford
High Noon|Zinnemann
Chinatown|Polanski
Rosemary's Baby|Polanski
The Pianist|Polanski
Amadeus|Forman
Seven Samurai|Kurosawa
Rashomon|Kurosawa
Tokyo Story|Ozu
Spirited Away|Miyazaki
Bicycle Thieves|De Sica|Sica
La Dolce Vita|Fellini
La Strada|Fellini
Blow-Up|Antonioni
L'Avventura|Antonioni
The Leopard|Visconti
Breathless|Godard
Contempt|Godard
The 400 Blows|Truffaut
Jules and Jim|Truffaut
The Rules of the Game|Renoir
Grand Illusion|Renoir
Persona|Bergman
The Seventh Seal|Bergman
Wild Strawberries|Bergman
Metropolis|Lang
Battleship Potemkin|Eisenstein
Stalker|Tarkovsky
Wings of Desire|Wenders
Aguirre, the Wrath of God|Herzog
Fitzcarraldo|Herzog
Run Lola Run|Tykwer
Amélie|Jeunet
Pan's Labyrinth|del Toro|Toro
Gravity|Cuarón
Children of Men|Cuarón
Birdman|Iñárritu
Babel|Iñárritu
Parasite|Bong
Oldboy|Park
In the Mood for Love|Wong|Kar-wai
Brokeback Mountain|Lee
Trainspotting|Boyle
Slumdog Millionaire|Boyle
The Piano|Campion
Lost in Translation|Coppola
Lady Bird|Gerwig
The Hurt Locker|Bigelow
Point Break|Bigelow
It's a Wonderful Life|Capra
The Exorcist|Friedkin
The French Connection|Friedkin
The Thing|Carpenter
RoboCop|Verhoeven
Basic Instinct|Verhoeven
Rocky|Avildsen
The Graduate|Nichols
Nashville|Altman
Moonlight|Jenkins
Whiplash|Chazelle
Get Out|Peele
Rain Man|Levinson
Dances with Wolves|Costner
Braveheart|Gibson
Thelma & Louise|Scott
Dead Poets Society|Weir
The Truman Show|Weir
Groundhog Day|Ramis""",
'painter': """The Starry Night|Gogh
The Potato Eaters|Gogh
Café Terrace at Night|Gogh
the Mona Lisa|Leonardo|Vinci
The Last Supper|Leonardo|Vinci
The Birth of Venus|Botticelli
Primavera|Botticelli
The School of Athens|Raphael
the Sistine Madonna|Raphael
The Night Watch|Rembrandt
The Jewish Bride|Rembrandt
The Anatomy Lesson of Dr. Nicolaes Tulp|Rembrandt
Girl with a Pearl Earring|Vermeer
The Milkmaid|Vermeer
View of Delft|Vermeer
the Arnolfini Portrait|Eyck
The Garden of Earthly Delights|Bosch
The Hunters in the Snow|Bruegel|Brueghel
The Ambassadors|Holbein
Las Meninas|Velázquez
Guernica|Picasso
Les Demoiselles d'Avignon|Picasso
The Third of May 1808|Goya
Saturn Devouring His Son|Goya
The Persistence of Memory|Dalí
The Burial of the Count of Orgaz|Greco
View of Toledo|Greco
Liberty Leading the People|Delacroix
The Death of Sardanapalus|Delacroix
The Raft of the Medusa|Géricault
The Oath of the Horatii|David
The Death of Marat|David
Grande Odalisque|Ingres
Olympia|Manet
The Luncheon on the Grass|Manet
A Bar at the Folies-Bergère|Manet
Impression, Sunrise|Monet
Water Lilies|Monet
Luncheon of the Boating Party|Renoir
A Sunday Afternoon on the Island of La Grande Jatte|Seurat
Bathers at Asnières|Seurat
The Card Players|Cézanne
L'Absinthe|Degas
The Joy of Life|Matisse
The Gleaners|Millet
The Angelus|Millet
The Stone Breakers|Courbet
The Scream|Munch
Composition VIII|Kandinsky
Black Square|Malevich
Broadway Boogie Woogie|Mondrian
The Treachery of Images|Magritte
The Son of Man|Magritte
Nude Descending a Staircase|Duchamp
I and the Village|Chagall
The Two Fridas|Kahlo
Nighthawks|Hopper
American Gothic|Wood
Christina's World|Wyeth
Campbell's Soup Cans|Warhol
Whaam!|Lichtenstein
Drowning Girl|Lichtenstein
Three Flags|Johns
Blue Poles|Pollock
Wanderer above the Sea of Fog|Friedrich
The Monk by the Sea|Friedrich
The Fighting Temeraire|Turner
Rain, Steam and Speed|Turner
The Hay Wain|Constable
The Lady of Shalott|Waterhouse
The Blue Boy|Gainsborough
Mr and Mrs Andrews|Gainsborough
Portrait of Madame X|Sargent
Carnation, Lily, Lily, Rose|Sargent
The Gross Clinic|Eakins
Washington Crossing the Delaware|Leutze
A Bigger Splash|Hockney
The Calling of Saint Matthew|Caravaggio
The Tempest|Giorgione
Venus of Urbino|Titian
Bacchus and Ariadne|Titian
The Creation of Adam|Michelangelo
The Laughing Cavalier|Hals
The Yellow Christ|Gauguin
The Sleeping Gypsy|Rousseau
At the Moulin Rouge|Lautrec
The Great Wave off Kanagawa|Hokusai
Barge Haulers on the Volga|Repin
The Ninth Wave|Aivazovsky"""}

# Right-type answers for "country" and "element" questions; also used to reject a country given for a city question.
COUNTRIES = """Afghanistan Albania Algeria Andorra Angola Argentina Armenia Australia Austria Azerbaijan Bahrain Bangladesh Belarus Belgium Belize Benin Bhutan Bolivia
Bosnia Botswana Brazil Brunei Bulgaria Burkina_Faso Burma Burundi Cambodia Cameroon Canada Chad Chile China Colombia Congo Croatia Cuba Cyprus Czechia Czech_Republic Denmark
Djibouti Ecuador Egypt El_Salvador England Eritrea Estonia Eswatini Ethiopia Fiji Finland France Gabon Gambia Georgia Germany Ghana Greece Guatemala Guinea Guyana Haiti Honduras
Hungary Iceland India Indonesia Iran Iraq Ireland Israel Italy Ivory_Coast Jamaica Japan Jordan Kazakhstan Kenya Korea Kosovo Kuwait Kyrgyzstan Laos Latvia Lebanon Lesotho
Liberia Libya Lithuania Luxembourg Macedonia Madagascar Malawi Malaysia Mali Malta Mauritania Mexico Moldova Mongolia Montenegro Morocco Mozambique Myanmar Namibia Nepal
Netherlands New_Zealand Nicaragua Niger Nigeria North_Korea North_Macedonia Norway Oman Pakistan Panama Paraguay Peru Philippines Poland Portugal Qatar Romania Russia Rwanda
Saudi_Arabia Scotland Senegal Serbia Sierra_Leone Singapore Slovakia Slovenia Somalia South_Africa South_Korea South_Sudan Spain Sri_Lanka Sudan Sweden Switzerland Syria Taiwan
Tajikistan Tanzania Thailand Togo Tunisia Turkey Türkiye Turkmenistan Uganda Ukraine Uruguay Uzbekistan Venezuela Vietnam Wales Yemen Zambia Zimbabwe
Democratic_Republic_of_the_Congo Democratic_Republic_of_Congo DR_Congo Côte_d'Ivoire United_States United_Kingdom United_Arab_Emirates USSR Soviet_Union Yugoslavia""".split()
COUNTRIES = [c.replace('_', ' ') for c in COUNTRIES]
COUNTRIES += ['the ' + c for c in COUNTRIES if c in ('Netherlands', 'Philippines', 'Czech Republic', 'Ivory Coast', 'Gambia', 'United States', 'United Kingdom',
                                                    'United Arab Emirates', 'Soviet Union', 'Democratic Republic of the Congo', 'Democratic Republic of Congo')]
ELEMENTS = """hydrogen helium lithium beryllium boron carbon nitrogen oxygen fluorine neon sodium magnesium aluminum aluminium silicon phosphorus sulfur sulphur chlorine argon
potassium calcium scandium titanium vanadium chromium manganese iron cobalt nickel copper zinc gallium germanium arsenic selenium bromine krypton rubidium strontium yttrium
zirconium niobium molybdenum technetium ruthenium rhodium palladium silver cadmium indium tin antimony tellurium iodine xenon cesium caesium barium lanthanum cerium
praseodymium neodymium promethium samarium europium gadolinium terbium dysprosium holmium erbium thulium ytterbium lutetium hafnium tantalum tungsten wolfram rhenium osmium
iridium platinum gold mercury thallium lead bismuth polonium astatine radon francium radium actinium thorium protactinium uranium neptunium plutonium americium curium
berkelium californium einsteinium fermium mendelevium nobelium lawrencium rutherfordium dubnium seaborgium bohrium hassium meitnerium""".split()


def load():
    out = []
    for kind, (half, typ) in KINDS.items():
        for line in FACTS[kind].split('\n'):
            subject, *gold = [x.strip() for x in line.split('|')]
            out.append(dict(id=f'{kind}:{subject}', kind=kind, half=half, type=typ, subject=subject, gold=gold))
    return out


def prompt(fact, w):
    text = WORDINGS[fact['kind']][w].format(fact['subject'])
    return text[0].upper() + text[1:]   # 'the Sorbonne' at the start of a sentence


def subject_end(fact, w):
    """Character just after the subject in prompt(fact, w)."""
    return WORDINGS[fact['kind']][w].index('{}') + len(fact['subject'])
