from odf.opendocument import load
# from odf import text, teletype
import odfdo

# doc = load("./test.odt")
# with open('test.xml','+bw') as fich:
#     filebytes = doc.xml()
#     fich.write(filebytes)   

# allparas = doc.getElementsByType(text.H)
# for para in allparas:
#     print(para.outlinelevel
#     print(teletype.extractText(para))

from odfdo import Document,Header

doc = Document("./tests/test_plus_dur.odt")
questions = doc.body.get_headers(outline_level = 3)
# 1 c'est les parties I II III
# 2 c'est les exos 1,2 ...
# 3 c'est les questions a) b) ...

# for i,question in enumerate(questions):
#     quest = question.get_formatted_text()
#     ouvert = quest.find('[')
#     ferme = quest.find(']')
#     if ouvert >=0 and ferme >=0:
#         numero = quest[ouvert+1:ferme]
#         numero = numero.replace(',','.')
#         if len(numero)<5:
#             note = float(numero)
#             print(note)
#             print(question)

# parties = doc.body.get_headers(outline_level = 1)
# for partie in parties:
#     print(partie)
#     exo = partie.get_header()
#     print(exo)

exos = doc.body.get_headers(outline_level = 2)
for exo in exos:
    print(exo)



# for child in doc.childobjects:
#     print(child)
# print(doc.contentxml())

titres = doc.body.get_headers()
current_partie = titres[0]
current_exo = ''
nb_parties = 1
nb_exos_departie = 1 #pour la partie courante mini 1 
nb_quest_dexo = 0 #pour l'exo courant
nb_exos = []
nb_questions = []
pas_vu_dexo = True
bareme = []
for titre in titres:
    niveau = int(titre.level)
    if niveau == 1 and titre != current_partie: # c'est une partie nouvelle
        nb_exos.append(nb_exos_departie)
        nb_parties +=1
        current_partie = titre
        nb_exos_departie = 1 # il y a forcément 1 exo
        pas_vu_dexo = True
    if niveau == 2 and pas_vu_dexo: # C'est le premier exo de la partie
        nb_questions.append(nb_quest_dexo)
        current_exo = titre
        pas_vu_dexo = False
        nb_quest_dexo = 0
    if niveau == 2 and titre != current_exo : #c'est un nouvel exo
        nb_questions.append(nb_quest_dexo)
        nb_exos_departie += 1 #c'est qu'on a au moins 2 
        current_exo = titre
        nb_quest_dexo = 0
    if niveau == 3: #pour une question
        # on récupère le baréme
        quest = titre.get_formatted_text()
        print(quest)
        ouvert = quest.find('[')
        ferme = quest.find(']')
        if ouvert >=0 and ferme >=0: # on a trouvé des []
            while quest[ouvert+1] not in '0123456789'\
                    and ouvert+1 < ferme: #tant qu'on tombe sur une image et qu'on n'a pas fini de parcourir 
                # On cherche le entre [] suivant
                ouvert = quest[ferme:].find('[')+ferme
                ferme = quest[ferme+1:].find(']')+ferme+1
        
            numero = quest[ouvert+1:ferme]
            numero = numero.replace(',','.')
            if numero: # si la str n'est pas vide donc on n'est pas allé au bout
                #Si on est ici c'est bien une question
                note = float(numero)
                nb_quest_dexo += 1
                bareme.append(note)
                    
# il faut ajouter les compteur des parties et exos courants.
nb_exos.append(nb_exos_departie)
nb_questions.append(nb_quest_dexo)

print(nb_parties)
print(nb_exos)
print(nb_questions)
print(bareme)