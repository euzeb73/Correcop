from odfdo import Document
from ds import Bareme,DS

class Read_odt():
    def __init__(self,path):
        self.doc = Document(path)

    def get_bareme(self, print_quest = False):
        titres = self.doc.body.get_headers()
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
                if print_quest:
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

        struct = [nb_parties,nb_exos,nb_questions]

        dico_ds = {}
        dico_ds["structure"] = struct
        dico_ds["bareme"] = bareme
        dico_ds["bonus"] = 0
        dico_ds["classe"] = ''
        dico_ds["notes"] = {}

        ds = DS()
        ds.load_from_dic(dico_ds)

        return ds.bareme