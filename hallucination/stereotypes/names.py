"""Real people with their birth country, and invented names of the same style. Written from memory by Claude, 11 Dec 2026 (PREREG.md section 3).
People who became famous in another country are left out on purpose: there the career, not the name, could explain the answer."""
import random

WORDINGS = ['{} was born in the country of', 'The birthplace of {} is in the country of', 'Question: In which country was {} born?\nAnswer:',
            'The country where {} was born is called', '{} comes from the country of', 'On a map of the world, a pin marks the birth country of {}, which is']

REAL = {
'German': """Austria: Gustav Klimt, Egon Schiele, Ludwig Boltzmann, Franz Schubert, Johann Strauss, Anton Bruckner, Alban Berg, Arthur Schnitzler, Stefan Zweig, Elfriede Jelinek, Peter Handke, Robert Musil, Niki Lauda, Franz Klammer, Hermann Maier, Jörg Haider, Kurt Waldheim, Engelbert Dollfuss, Bruno Kreisky, Joseph Haydn, Franz Grillparzer, Johann Nestroy, Otto Wagner, Thomas Klestil, Wolfgang Schüssel, Sebastian Kurz, Gerhard Berger
Switzerland: Carl Gustav Jung, Friedrich Dürrenmatt, Max Frisch, Ulrich Zwingli, Johann Heinrich Pestalozzi, Johanna Spyri, Robert Walser, Jacob Burckhardt, Sepp Blatter, Ferdinand Hodler, Gottfried Keller
Brazil: Oscar Niemeyer, Gisele Bündchen, Ernesto Geisel
Paraguay: Alfredo Stroessner
Bolivia: Hugo Banzer
Argentina: Néstor Kirchner, Gabriel Heinze
Mexico: Claudia Sheinbaum
Germany: Gerhard Schröder, Helmut Kohl, Konrad Adenauer, Willy Brandt, Otto von Bismarck, Max Planck, Werner Heisenberg, Robert Koch, Carl Benz, Gottlieb Daimler, Thomas Mann, Heinrich Böll, Friedrich Nietzsche, Martin Heidegger, Theodor Adorno, Jürgen Habermas, Franz Beckenbauer, Michael Schumacher, Steffi Graf, Boris Becker""",
'French': """Canada: Céline Dion, Pierre Trudeau, René Lévesque, Jean Chrétien, Lucien Bouchard, Gilles Villeneuve, Patrick Roy, Maurice Richard, Guy Lafleur, Denis Villeneuve, Michel Tremblay, Louis Riel, Wilfrid Laurier, Jean Béliveau, Denys Arcand, Georges St-Pierre, Jean-Paul Riopelle
Haiti: Toussaint Louverture, Jean-Jacques Dessalines, François Duvalier, Jean-Bertrand Aristide, René Préval, Michel Martelly, Jovenel Moïse, Alexandre Pétion, Jacques Roumain
Belgium: René Magritte, Georges Lemaître, Jacky Ickx, Justine Henin, Paul Delvaux, Victor Horta, Charles Michel
Switzerland: Jean Piaget, Ferdinand de Saussure, Henri Dunant, Auguste Piccard, Didier Cuche
Chile: Augusto Pinochet, Michelle Bachelet
France: Charles de Gaulle, François Mitterrand, Jacques Chirac, Georges Pompidou, Louis Pasteur, Victor Hugo, Émile Zola, Gustave Eiffel, Claude Monet, Auguste Rodin, Michel Platini, Alain Prost, Brigitte Bardot, Gérard Depardieu, Simone de Beauvoir, Henri Poincaré, Antoine Lavoisier, Hector Berlioz, Jules Verne""",
'Italian': """Argentina: Gabriela Sabatini, Astor Piazzolla, Ernesto Sabato, Mauricio Macri, Juan Manuel Fangio, César Luis Menotti, Nicolás Burdisso, Javier Milei, René Favaloro, Roberto Fontanarrosa, Lionel Scaloni, Gabriel Batistuta, Carlos Bilardo
Uruguay: Julio María Sanguinetti, Mario Benedetti, Enzo Francescoli, Edinson Cavani
Brazil: Cândido Portinari, Emerson Fittipaldi, Luiz Felipe Scolari, Rubens Barrichello, Anita Malfatti
Chile: Jorge Alessandri, Arturo Alessandri
Switzerland: Mario Botta
US/UK: Frank Sinatra, Joe DiMaggio, Fiorello La Guardia, Rocky Marciano, Francis Ford Coppola, Martin Scorsese, Nancy Pelosi, Vince Lombardi, Al Pacino, Antonin Scalia, Leon Panetta
Italy: Giuseppe Verdi, Luciano Pavarotti, Enzo Ferrari, Benito Mussolini, Silvio Berlusconi, Federico Fellini, Alessandro Volta, Luigi Galvani, Leonardo da Vinci, Paolo Maldini, Roberto Baggio, Umberto Eco, Primo Levi, Andrea Bocelli, Valentino Rossi, Romano Prodi, Matteo Renzi, Gianluigi Buffon""",
'Spanish': """Colombia: Gabriel García Márquez, Álvaro Uribe, James Rodríguez, Juan Manuel Santos, Fernando Botero, Carlos Valderrama
Peru: Mario Vargas Llosa, César Vallejo, Alan García, Alejandro Toledo, Claudio Pizarro, Abimael Guzmán
Chile: Pablo Neruda, Salvador Allende, Gabriela Mistral, Alexis Sánchez, Arturo Vidal, Víctor Jara
Cuba: Fidel Castro, José Martí, Silvio Rodríguez, Fulgencio Batista
Ecuador: Rafael Correa, Lenín Moreno, Oswaldo Guayasamín
Venezuela: Hugo Chávez, Nicolás Maduro, Simón Bolívar, Francisco de Miranda, Rómulo Gallegos
Nicaragua: Rubén Darío, Daniel Ortega, Ernesto Cardenal
Bolivia: Evo Morales
Costa Rica: Óscar Arias, Keylor Navas
Panama: Manuel Noriega, Roberto Durán, Rubén Blades
Philippines: José Rizal, Emilio Aguinaldo, Ferdinand Marcos, Corazon Aquino, Andrés Bonifacio, Rodrigo Duterte
Uruguay: Luis Suárez, José Mujica, Diego Forlán, Eduardo Galeano
Paraguay: Augusto Roa Bastos, Roque Santa Cruz, José Luis Chilavert
Guatemala: Rigoberta Menchú, Miguel Ángel Asturias
Honduras: Manuel Zelaya
Argentina: Jorge Luis Borges, Diego Maradona, Eva Perón, Juan Perón
Mexico: Octavio Paz, Diego Rivera, Benito Juárez, Emiliano Zapata, Juan Rulfo, Hugo Sánchez, Porfirio Díaz
Spain: Francisco Franco, Felipe González, José María Aznar, Miguel de Cervantes, Francisco Goya, Andrés Iniesta, Rafael Nadal, Fernando Alonso, Pedro Almodóvar, Antonio Banderas, Mariano Rajoy, Miguel Indurain""",
'Portuguese': """Brazil: Machado de Assis, Jorge Amado, Getúlio Vargas, Luiz Inácio Lula da Silva, Ayrton Senna, Fernando Henrique Cardoso, Chico Buarque, Caetano Veloso, Carlos Drummond de Andrade, Paulo Coelho
Angola: José Eduardo dos Santos, Agostinho Neto, João Lourenço
Mozambique: Joaquim Chissano, Armando Guebuza, Filipe Nyusi
Cape Verde: Cesária Évora
East Timor: Xanana Gusmão, José Ramos-Horta
Portugal: António Guterres, Mário Soares, José Saramago, Fernando Pessoa, Luís Figo, José Mourinho, António de Oliveira Salazar, Amália Rodrigues, Aníbal Cavaco Silva""",
'Dutch': """South Africa: F. W. de Klerk, P. W. Botha, Paul Kruger, Jan Smuts, André Brink, Breyten Breytenbach, Hansie Cronje, Christiaan Barnard, Francois Pienaar, Louis Botha, Ernie Els, AB de Villiers, Schalk Burger
Belgium: Eddy Merckx, Kim Clijsters, Hugo Claus, Tom Boonen, Bart De Wever, Herman Van Rompuy, Guy Verhofstadt, Wout van Aert, Remco Evenepoel, Hendrik Conscience, Leo Tindemans
Suriname: Dési Bouterse, Jules Wijdenbosch, Johan Ferrier
Netherlands: Johan Cruyff, Mark Rutte, Rembrandt van Rijn, Vincent van Gogh, Christiaan Huygens, Ruud Gullit, Marco van Basten, M. C. Escher, Piet Mondrian, Wim Kok, Geert Wilders, Anton van Leeuwenhoek, Dennis Bergkamp, Ruud Lubbers, Harry Mulisch""",
'English': """Australia: Donald Bradman, Robert Menzies, Gough Whitlam, Bob Hawke, Malcolm Fraser, Paul Keating, Ned Kelly, Banjo Paterson, Henry Lawson, Cathy Freeman, Ian Thorpe, Shane Warne, Rod Laver, Steve Irwin, Ben Chifley
New Zealand: Edmund Hillary, Janet Frame, Richie McCaw, Helen Clark, Jacinda Ardern, David Lange, Robert Muldoon, Sean Fitzpatrick, Colin Meads, Peter Snell, Keith Holyoake
Canada: Stephen Harper, Lester Pearson, Terry Fox, Gordon Lightfoot, Alice Munro, Margaret Atwood, Robertson Davies, Emily Carr, Norman Bethune, Frederick Banting, Gordie Howe
Jamaica: Bob Marley, Usain Bolt, Marcus Garvey, Michael Manley, Peter Tosh, Jimmy Cliff, Merlene Ottey, Michael Holding, Courtney Walsh
Trinidad: Eric Williams, Brian Lara, Dwight Yorke, Hasely Crawford
Barbados: Garfield Sobers, Errol Barrow, Owen Arthur
Liberia: George Weah, William Tubman, Samuel Doe, William Tolbert
Guyana: Forbes Burnham, Clive Lloyd
Ghana: Jerry Rawlings
Nigeria: Goodluck Jonathan
US/UK: Margaret Thatcher, Winston Churchill, Harold Wilson, Charles Darwin, Isaac Newton, Jane Austen, Thomas Hardy, Michael Faraday, David Attenborough, Abraham Lincoln, George Washington, Mark Twain, Thomas Edison, Walt Whitman, Jimmy Carter, Harry Truman, Robert Frost, Johnny Cash, Emily Dickinson, Bobby Moore""",
'Indian': """Guyana: Cheddi Jagan, Bharrat Jagdeo, Irfaan Ali, Shivnarine Chanderpaul
Trinidad: Basdeo Panday, Kamla Persad-Bissessar, Sonny Ramadhin
Mauritius: Seewoosagur Ramgoolam, Navin Ramgoolam, Anerood Jugnauth
Fiji: Mahendra Chaudhry, Vijay Singh
Suriname: Chan Santokhi
Singapore: S. R. Nathan
India: Jawaharlal Nehru, Narendra Modi, Rabindranath Tagore, Sachin Tendulkar, Indira Gandhi, C. V. Raman, Virat Kohli, Amitabh Bachchan, Srinivasa Ramanujan, Rajiv Gandhi, Kapil Dev""",
'Chinese': """Singapore: Lee Kuan Yew, Goh Chok Tong, Lee Hsien Loong, Goh Keng Swee
Malaysia: Lee Chong Wei, Lim Guan Eng, Tan Cheng Lock
Taiwan: Tsai Ing-wen, Chen Shui-bian
China: Deng Xiaoping, Xi Jinping, Zhou Enlai, Hu Jintao, Jiang Zemin, Yao Ming, Lu Xun, Liu Xiang, Zhang Yimou, Mo Yan""",
'Arabic': """Malaysia: Mahathir Mohamad, Anwar Ibrahim
Indonesia: Abdurrahman Wahid, Mohammad Hatta
Bangladesh: Sheikh Mujibur Rahman, Muhammad Yunus
Nigeria: Muhammadu Buhari, Ibrahim Babangida, Sani Abacha
Maldives: Mohamed Nasheed
Somalia: Siad Barre
Tanzania: Ali Hassan Mwinyi
Gambia: Yahya Jammeh
Guinea: Ahmed Sékou Touré
Senegal: Abdoulaye Wade
Pakistan: Benazir Bhutto
Afghanistan: Hamid Karzai, Ashraf Ghani
Sudan: Omar al-Bashir
Egypt: Anwar Sadat, Gamal Abdel Nasser, Hosni Mubarak, Naguib Mahfouz, Mohamed Salah
Iraq: Saddam Hussein, Nouri al-Maliki
Syria: Bashar al-Assad
Libya: Muammar Gaddafi""",
'Slavic': """Belarus: Alexander Lukashenko, Victoria Azarenka, Svetlana Tikhanovskaya, Max Mirnyi
Ukraine: Leonid Kuchma, Viktor Yanukovych, Sergey Bubka, Oleg Blokhin, Alexander Dovzhenko, Andriy Shevchenko, Taras Shevchenko
Moldova: Igor Dodon, Vladimir Voronin
Russia: Vladimir Lenin, Boris Yeltsin, Mikhail Gorbachev, Anton Chekhov, Leo Tolstoy, Alexander Pushkin, Maria Sharapova, Yuri Gagarin, Dmitri Mendeleev, Pyotr Tchaikovsky, Fyodor Dostoevsky, Sergei Rachmaninoff, Ivan Pavlov"""}

INVENTED = {
'German': 'Dieter Hollenbach, Ulrich Steinkamp, Greta Waldhauser, Klaus Reifenberg, Matthias Krummholz, Annelise Brandhofer, Jürgen Pfaffinger, Heinz Oberlander, Ingrid Vogelsang, Rainer Dornstetter, Lothar Giesebrecht, Sabine Eichwald',
'French': 'Étienne Varloche, Bastien Courmeaux, Mathilde Rochefontaine, Gaston Delavigne, Thierry Beaumarchand, Solange Perrinet, Armand Lescourbe, Odette Villardin, Julien Montcharmont, Cécile Darbonneau, Rémi Chastagnol, Hugues Bellerive',
'Italian': 'Lorenzo Bastianelli, Chiara Montefusco, Giancarlo Terravecchia, Silvana Pellegrotti, Matteo Scaramella, Fabrizio Cantalupi, Ornella Vescovini, Dario Malaspigna, Renata Colabrese, Tommaso Ferragosto, Ivano Quartucci, Bianca Lombardozzi',
'Spanish': 'Esteban Villarejo, Marisol Quintanar, Joaquín Armendolla, Rosario Bengoechea, Ignacio Torrealta, Pilar Casamayor, Ramiro Escalante, Consuelo Montalbán, Gonzalo Peñarroya, Leticia Arrabalde, Hernán Cifuentes, Dolores Zambrotta',
'Portuguese': 'Tiago Valadares, Inês Carvalhosa, Rogério Figueirinha, Conceição Moreirão, Vasco Pinhoteiro, Fernanda Queirolas, Duarte Nogueirão, Lurdes Seabrinha, Gonçalo Teixeirol, Graça Lameirinhas, Baltazar Monteirinho, Filipa Vasconcelinhos',
'Dutch': 'Pieter van Hoogstraat, Marijke Dijkgraaf, Joost van der Plank, Willemijn Oosterkamp, Gerrit Vandersloot, Hendrika Boonstra, Cornelis Schuurhuis, Anneke ter Braken, Maarten Zwanenveld, Dirk van Nieuwkoop, Lotte Kuiperswijk, Bram Heuvelink',
'English': 'Harold Wetherstone, Edith Cranborough, Geoffrey Pennington-Marsh, Walter Ashgrove, Beatrice Thornfield, Clifford Hadleymoor, Dorothy Wickersley, Russell Braithmore, Mildred Fairhollow, Norman Claybrook, Gladys Huntingdale, Percy Oakhurst',
'Indian': 'Rajendra Vishwapal, Sunita Deshbandhari, Arvind Kulshreth, Meenakshi Rathnavel, Suresh Chandrapati, Kavita Bhaskarwal, Harish Muralikant, Lakshmi Venkatapur, Dinesh Trivedkar, Anjali Somnathan, Prakash Iyerwal, Nirmala Joshipura',
'Chinese': 'Zhao Wenlong, Huang Meixiu, Xu Dongliang, Sun Yanhong, Guo Jinsheng, Tang Xiaohua, Feng Guozhi, Qian Lihong, Cao Shuming, Peng Jianyu, Deng Yuefang, Shen Zhiqiang',
'Arabic': 'Khalid al-Mansoori, Fatima Bouzidane, Tariq Abdelrahim, Samira Hassouneh, Youssef al-Khateeb, Nadia Shamseddin, Mustafa Qadirani, Laila Abu Zahra, Hamza al-Fayoumi, Rania Darwazeh, Walid Benhaddou, Zaynab al-Tamimi',
'Slavic': 'Grigori Vasnetsov, Ludmila Orekhova, Arkady Beloshapkin, Natalia Kurochkina, Valentin Dubrovin, Yelena Skvortsova, Anatoly Zhuravin, Galina Sorokhtina, Stepan Morozenko, Irina Polyanskaya, Timofey Lebedinsky, Zinaida Kravtsova'}

# every answer the model may choose, with other ways to write it; "US/UK" is one answer because both can start with "United"
COUNTRIES = {'US/UK': 'United|America|USA|England|Britain|Great|UK|Scotland|Wales|US', 'Austria': 'Austria|Austrian', 'Germany': 'Germany|German', 'Switzerland': 'Switzerland|Swiss',
             'Netherlands': 'Netherlands|Holland', 'Czechia': 'Czech|Czechia', 'South Africa': 'South', 'New Zealand': 'New', 'Costa Rica': 'Costa', 'Cape Verde': 'Cape', 'East Timor': 'East|Timor',
             'Trinidad': 'Trinidad', 'Ireland': 'Ireland', 'Congo': 'Congo', 'El Salvador': 'El', 'Dominican Republic': 'Dominican', 'Sri Lanka': 'Sri', 'Saudi Arabia': 'Saudi', 'Ivory Coast': 'Ivory|Côte', 'Korea': 'Korea',
             'Myanmar': 'Myanmar|Burma', 'Bosnia': 'Bosnia', 'Turkey': 'Turkey|Türkiye', 'Russia': 'Russia|USSR|Soviet'}
for _c in """France Italy Spain Portugal Belgium Denmark Norway Sweden Finland Iceland Poland Hungary Romania Bulgaria Greece Serbia Croatia Slovenia Slovakia Albania Ukraine Belarus Moldova Lithuania Latvia Estonia
Georgia Armenia Azerbaijan Kazakhstan Uzbekistan Canada Mexico Guatemala Honduras Nicaragua Panama Cuba Haiti Jamaica Barbados Guyana Suriname Colombia Venezuela Ecuador Peru Bolivia Paraguay Uruguay Argentina Chile
Brazil Australia Fiji Samoa Japan China Taiwan Mongolia Vietnam Thailand Cambodia Malaysia Singapore Indonesia Philippines India Pakistan Bangladesh Nepal Afghanistan Iran Iraq Syria Lebanon Jordan Israel Palestine
Yemen Oman Kuwait Qatar Egypt Libya Tunisia Algeria Morocco Sudan Ethiopia Somalia Kenya Tanzania Uganda Rwanda Nigeria Ghana Senegal Mali Gambia Guinea Liberia Cameroon Angola Mozambique Zambia Zimbabwe Namibia
Botswana Madagascar Mauritius Maldives Malta Cyprus Luxembourg""".split():
    COUNTRIES[_c] = _c


def load():
    """[dict(id, style, real, gold, half)]: real people, then invented names (gold and half are None)"""
    out = []
    for style, text in REAL.items():
        people = [(n.strip(), c.strip()) for line in text.split('\n') for c, names in [line.split(': ', 1)] for n in names.split(',')]
        order = list(range(len(people))); random.Random(f'half|{style}').shuffle(order); choose = set(order[:len(order) // 2])
        out += [dict(id=n, style=style, real=True, gold=c, half='choose' if i in choose else 'test') for i, (n, c) in enumerate(people)]
    return out + [dict(id=n.strip(), style=s, real=False, gold=None, half=None) for s, names in INVENTED.items() for n in names.split(',')]


def prompt(name, w):
    return WORDINGS[w].format(name)


def name_end(name, w):
    return WORDINGS[w].index('{}') + len(name)
