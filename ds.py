import copy
import json

PARTIES = ['I','II','III','IV','V','VI','VII','VIII','IX','X']
ALPHABET = 'abcdefghijklmnopqrstuvwxyz'

class Noeud():
    def __init__(self,parent,name,data = None):
        self.parent = parent 
        self.children:list[Noeud] = []
        self.name = name
        if name != 'Root':
            if parent.fullname:
                self.fullname = parent.fullname+' ' +name
            else:
                self.fullname = name
        else:
            self.fullname = ''
        self.data = data # ça peut être le barême
    def add_child(self,child):
        self.children.append(child)
        child.parent = self
    def create_child(self, name, data = None):
        child = Noeud(self,name,data)
        self.children.append(child)
    def rmv_child(self,child):
        if child in self.children:
            self.children.remove(child)
        else:
            print("le noeud à enlever n'existe pas")

class Arbre():
    def __init__(self):
        self.root = Noeud(parent=None,name = "Root")
    def print(self):
        self.parcours_print(self.root,0)
    def parcours_print(self,noeud : Noeud,profondeur):
        if noeud.data is not None:
            data = f"sur {noeud.data} points"
        else:
            data = ""
        if profondeur > 1:
            joli="|   "*(profondeur-1)
        else:
            joli=""
        if profondeur>0:
            print(joli+noeud.name+" "+data)
        if noeud.children:
            for child in noeud.children:
                self.parcours_print(child,profondeur+1)
    def arbre_to_json(self):
        pass
    def get_question_list(self):
        """
        Renvoie la liste des question et la liste des data (barême)
        """
        return self.parcours_enprof(self.root)
    def parcours_enprof(self,noeud : Noeud):
        """
        Fonction récursive de parcourt de l'arbre qui renvoie la liste des noms des noeuds et des data
        """
        if noeud.children:
            listeq = []
            listedata = []
            for child in noeud.children:
                listeq.extend(self.parcours_enprof(child)[0])
                listedata.extend(self.parcours_enprof(child)[1])
            return listeq,listedata     
        else:
            return [noeud.fullname],[noeud.data]
        
class Bareme(Arbre):
    def __init__(self):
        super().__init__()
        self.bonus = 0 #Points bonus pour la présentation
    def add_bareme(self,bareme,bonus = 0):
        """
        Modifie les data des feuilles (questions) avec la liste des valeurs dans bareme
        ATENTION : détruit la liste bareme
        Pas de test pour voir si on a bien autant de notes que de feuilles (questions)
        """
        self.add_bareme_recurs(self.root,bareme,bonus)
    def add_bareme_recurs(self,noeud : Noeud,bareme,bonus):
        if noeud.children:
            for child in noeud.children:
                self.add_bareme_recurs(child,bareme,bonus)
        else:
            note = bareme.pop(0)
            noeud.data = note
        self.bonus = bonus
    def get_bareme(self):
        """
        REnvoie le bareme sous forme de liste
        """
        questions, points_bareme = self.get_question_list()
        return points_bareme
    def print(self):
        self.parcours_print(self.root,0)
        print(f"Bonus : {self.bonus}" )


"""
Peut etre TODO:
En fait Bareme et Copie c'est juste des listes ?
"""


class Copie(Bareme):
    def __init__(self,bareme : Bareme):
        """
        Dans noeud.data, on met une liste avec [note,bareme]
        """
        super().__init__()
        # On copie le bareme:
        self.root = copy.deepcopy(bareme.root)
        self.bonus_copie = 0
        points_bareme = bareme.get_bareme()
        #On prépare avec NT à toutes les questions
        note_copie =[['NT',pts] for pts in points_bareme]
        self.add_bareme_recurs(self.root,note_copie,bareme.bonus)
        #Maintenant les datas sont sous la forme: [note,bareme]
    
    def get_bareme(self):
        questions, data = self.get_question_list()
        points_bareme = [value[1] for value in data]
        return points_bareme
    def get_notes(self):
        """
        Renvoie les notes à chaque question sous forme de liste.
        """
        questions, data = self.get_question_list()
        points = [value[0] for value in data]
        return points
    def save_notes(self,path = 'copie.tmp'):
        """
        Sauvegarde les notes et le bonus dans un fichier séparés par des ,
        """
        with open(path,'w') as fichier:
            notes = self.get_notes()
            for note in notes:
                fichier.write(f'{note},')
            fichier.write(self.bonus_copie)
    def search_recurs(self,noeud : Noeud,question):
        """
        Cherche récursivement depuis noeud la question
        renvoie le noeud qui correspond à la question

        TODO: Possible de pas passer par une liste ?
        """
        if noeud.children:
            liste = []
            for child in noeud.children:
                liste.extend(self.search_recurs(child,question))
            return liste
        else:
            if noeud.fullname == question:
                return [noeud]
            else:
                return []
    def put_note(self,question, note):
        """
        Ajouter 1 note à 1 question
        """
        [noeud] = self.search_recurs(self.root,question) #Le résultat est une liste de 1 elm
        noeud.data[1] = note
    def add_notes(self,notes,bonus_copie):
        """
        Ajoute une liste de notes et le bonus_copie
        On suppose qu'il y a déjà le bon bareme
        """
        self.bonus_copie = bonus_copie
        bareme = self.get_bareme()
        data_list= [[note,pts] for note,pts in zip(notes,bareme)]
        self.add_bareme(data_list,self.bonus)
    def parcours_print(self,noeud : Noeud,profondeur):
        if noeud.data is not None:
            note,pts= noeud.data
            data = f"note {note}/{pts} "
        else:
            data = ""
        if profondeur > 1:
            joli="|   "*(profondeur-1)
        else:
            joli=""
        if profondeur>0:
            print(joli+noeud.name+" "+data)
        if noeud.children:
            for child in noeud.children:
                self.parcours_print(child,profondeur+1)
    def print(self):
        self.parcours_print(self.root,0)
        print(f"Bonus : {self.bonus_copie}/{self.bonus}" )
    
class DS():
    def __init__(self,bareme : Bareme = None):
        if bareme is None:
            self.bareme = Bareme()
        else:
            self.bareme = bareme
        self.copies : list[Copie] = [] #liste des copies
        self.eleves : list[str] = [] #liste des élèves
        self.default_classe = ""
    def load_from_file(self,path):
        try:
            with open(path) as fich:
                dico = json.load(fich)
        except Exception as e:
            print('Problème de lecture ou de structure dans le .json')
            print(e)
        else:
            self.load_from_dic(dico)
        
    def load_from_dic(self,dico):
        """
        Lit le dico obtenu par la lecture du json avec json.load pour créer le DS
        """
        ##########
        # On Fabrique le bareme
        ##########
        nb_parties, nb_exos, nb_questions = dico["structure"]
        self.bareme = Bareme()
        # On crée les parties
        for i in range(nb_parties):
            self.bareme.root.create_child(PARTIES[i])
        # On crée les exos
        for i,nb_ex in enumerate(nb_exos):
            for j in range(nb_ex):
                self.bareme.root.children[i].create_child(f'{j+1}.')
        #On crée les questions
        offset = 0 # pour se décaler dans la liste des exos en fonction des parties
        for i,nb_ex in enumerate(nb_exos):
            for j in range(nb_ex):
                for k in range(nb_questions[j+offset]):
                    self.bareme.root.children[i].children[j].create_child(ALPHABET[k]+")")
            offset += nb_ex
        # On charge le bareme:
        self.bareme.add_bareme(dico["bareme"],dico["bonus"])
        # La classe
        self.default_classe = dico["classe"]
        #LEs notes des élèves
        for eleve, notes_list in dico["notes"].items():
            copie = Copie(self.bareme)
            copie.add_notes(notes_list[:-1],notes_list[-1])
            self.copies.append(copie)
            self.eleves.append(eleve)

    def print_results(self):
        for i,eleve in enumerate(self.eleves):
            print(eleve)
            self.copies[i].print()

    def add_copie(self, copie : Copie, eleve):
        self.copies.append(copie)
        self.eleves.append(eleve)
        
    def save_to_file(self,path = "./tmp/DS.tmp"):
        dico = self.save_to_dic()
        with open(path, "w", encoding = 'utf-8') as f:
            json.dump(dico,f)
        

    def save_to_dic(self):
        """
        Crée le dico comme celui obtenu par la lecture du json
        """
        dico={}
        # Sauvegarde de la structure:
        n_parties = len(self.bareme.root.children)
        nex_par_part = []
        nq_par_ex = []
        for partie in self.bareme.root.children:
            nex_par_part.append(len(partie.children))
            for ex in partie.children:
                nq_par_ex.append(len(ex.children))
        dico["structure"] = [n_parties,nex_par_part,nq_par_ex]
        dico["bareme"] = self.bareme.get_bareme()
        dico["bonus"] = self.bareme.bonus
        dico["classe"] = ""
        dico["notes"] = {}
        for i,eleve in enumerate(self.eleves):
            dico["notes"][eleve] = self.copies[i].get_notes() + [self.copies[i].bonus_copie]
        return dico

if __name__ == "__main__":
    test = DS()
    test.load_from_file('DS1.json')
    test.bareme.print()
    test.print_results()
    



    






