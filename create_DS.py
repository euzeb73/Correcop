import tkinter as tk
from tkinter import ttk
from tkinter import filedialog
import os
from ds import Bareme, Copie, DS
from read_odt import Read_odt
from tkinter.messagebox import askokcancel
import glob

"""
TODO (Plus tard): importer parties et alphabet du fichier config.json
"""

PARTIES = ['I','II','III','IV','V','VI','VII','VIII','IX','X']
ALPHABET = 'abcdefghijklmnopqrstuvwxyz'

class Create_DS_fromfile(tk.Toplevel):

    def __init__(self, parent):
        super().__init__(parent)
        self.path = None
        self.parent = parent
        self.geometry('900x300')
        self.title('Nouveau DS')
        self.set_config()

    def set_config(self):
        cadre = ttk.Frame(self)
        ttk.Label(cadre,text='Nom du DS (sans le .json):').pack(expand=True,pady=5,side=tk.LEFT)
        self.DS_name =ttk.Entry(cadre)#,textvariable=nom)
        self.DS_name.insert(0,'NomduDS')
        self.DS_name.pack(expand=True,pady=5, padx= 5)
        cadre.pack(pady= 10)

        boutton_choix = ttk.Button(self, text='Choisir un Fichier de correction .odt',
                        command=self.chose_file )

        boutton_choix.pack(expand=True,pady=5)

        self.fichier_selc_label = ttk.Label(self)
        self.fichier_selc_label.config(text = 'Aucun fichier choisi pour le moment')
        self.fichier_selc_label.pack(expand=True,pady=5)

        self.validate_DS_button = ttk.Button(self,
                text='Valider et passer au barême',
                command=self.enter_bareme, )
        self.validate_DS_button.state(['disabled'])
        self.validate_DS_button.pack(expand=True,pady=5,side=tk.BOTTOM)

    def chose_file(self):
        """
        pour choisir le .odt et lancer l'import du bareme
        """
        self.path = filedialog.askopenfilename(filetypes=(("Document openoffice", "*.odt"),('All files', '*.*')),
                                                      initialdir = os.path.realpath(os.path.dirname(__file__)+'')) #initialdir=Path(sys.executable).parent
        if (self.path): #Si on valide un fichier
            self.fichier_selc_label.config(text = self.path) #On affiche
            self.validate_DS_button.state(['!disabled']) # On peut passer au bareme
            
    def create_bareme(self):
        odt = Read_odt(self.path)
        return odt.get_bareme()
    
    def enter_bareme(self):
        arbre_bareme = self.create_bareme()
        if glob.glob(f'{self.DS_name.get()}.json',root_dir='./DS/'): # si on a déjà un fichier du même nom
            if askokcancel(title='ATTENTION', message=f'Il y a déjà un fichier {self.DS_name.get()}.json ' \
                    +" \n  Voulez-vous l'écraser ?"):
                window = Enter_Bareme(self,arbre_bareme)
                window.grab_set()
        else:
            window = Enter_Bareme(self,arbre_bareme)
            window.grab_set()

class Create_DS(Create_DS_fromfile):

    def __init__(self, parent):
        super().__init__(parent)
        # self.parent = parent
        # self.geometry('900x300')
        # self.title('Nouveau DS')
        # self.set_config()
    def set_config(self):
        cadre = ttk.Frame(self)
        ttk.Label(cadre,text='Nom du DS (sans le .json):').pack(expand=True,pady=5,side=tk.LEFT)
        # nom = tk.StringVar()
        self.DS_name =ttk.Entry(cadre)#,textvariable=nom)
        # nom.set('NomduDS')
        self.DS_name.insert(0,'NomduDS')
        self.DS_name.pack(expand=True,pady=5, padx= 5)
        cadre.pack(pady= 10)
        self.validate_DS_button = ttk.Button(self,
                text='Valider et passer au barême',
                command=self.enter_bareme)
        self.validate_DS_button.pack(expand=True,pady=5,side=tk.BOTTOM)
        # self.cancel = ttk.Button(self,
        #         text='Annuler et recommencer',
        #         command=self.init_parties)
        # self.cancel.pack(expand=True,pady=5,side=tk.BOTTOM)
        
        #Le nb de parties
        frame = tk.Frame(self)
        label = tk.Label(frame,text='Nombre de parties  ',font=("Palatino",14))
        self.n_parties = tk.StringVar(value = 1)
        self.choose_nparties = ttk.Spinbox(frame,from_=1,to=10,
                                           textvariable = self.n_parties,
                                           wrap = True,
                                           command = self.init_parties)
        label.pack(side=tk.LEFT)
        self.choose_nparties.pack(expand=True)
        frame.pack()

        self.spinbox_parties_list=[]
        self.spinbox_exos_list=[]
        self.label_parties_list=[]
        self.label_exos_list=[]

        self.cadre_parties=tk.Frame(self)
        titre = ttk.Label(self.cadre_parties,text="Nombre d'exos par partie ",font=("Palatino",14))
        titre.pack(pady=5,side=tk.TOP)

        self.cadre_exos=tk.Frame(self)
        titre = ttk.Label(self.cadre_exos,text="Nombre de questions par exo ",font=("Palatino",14))
        titre.pack(pady=5)
        
        sep = ttk.Separator(self, orient=tk.HORIZONTAL)
        sep.pack(side=tk.TOP, fill=tk.X, pady=5)
        self.cadre_parties.pack()
        sep = ttk.Separator(self, orient=tk.HORIZONTAL)
        sep.pack(side=tk.TOP, fill=tk.X, pady=5)
        self.cadre_exos.pack()
        self.init_parties()
        
    def init_parties(self):
        """
        Initialise et prépare pour entrer le nb de parties, exos, questions
        """
        ######
        #TODO: Faire un test pour conserver d'éventuelles valeurs existantes
        # avant de détruire tout
        #
        # Voire Tout réécrire en ajoutant sans rien détruire. Détruire si spinbox down
        # Avec spinbox pour parties et exos par parties en blocant la possibilité de rentrer un truc
        # Et des entry pour le nb de questions par exo.
        ######
        
        
        for i,spinbox in enumerate(self.spinbox_parties_list):
            spinbox.destroy()
            self.label_parties_list[i].destroy()
        self.spinbox_parties_list = []
        self.label_parties_list=[]
      
        for i in range(int(self.n_parties.get())):
            self.spinbox_parties_list.append(ttk.Spinbox(self.cadre_parties,from_=1,to=10, # textvariable = val,
                                           wrap = True,
                                           width = 3,
                                           command = self.init_exos))
            self.label_parties_list.append(ttk.Label(self.cadre_parties,text=PARTIES[i]+' ',font=("Palatino",14)))
            self.spinbox_parties_list[-1].set(1)
        for i,spinbox in enumerate(self.spinbox_parties_list):
            self.label_parties_list[i].pack(side=tk.LEFT,fill = None,padx=5)#,side=tk.LEFT
            spinbox.pack(side=tk.LEFT,fill = None,padx=1)#side=tk.BOTTOM
        self.cadre_parties.pack()
        self.init_exos()

    def init_exos(self):
        """
        Initialise et prépare pour rentrer le nb d'exos et de questions (apppelé par init_parties)
        """
        for i,spinbox in enumerate(self.spinbox_exos_list):
            spinbox.destroy()
            self.label_exos_list[i].destroy()
        self.spinbox_exos_list = []
        self.label_exos_list=[]
        for num_partie,spinbox in enumerate(self.spinbox_parties_list):
            for j in range(int(spinbox.get())):
                val = tk.StringVar(value=1)
                self.label_exos_list.append(ttk.Label(self.cadre_exos,text=PARTIES[num_partie]+  f' {j+1})',font=("Palatino",14)))
                self.spinbox_exos_list.append(ttk.Spinbox(self.cadre_exos,from_=1,to=len(ALPHABET),
                                           textvariable = val,
                                           width = 3,
                                           wrap = True))
        for i,spinbox in enumerate(self.spinbox_exos_list):
            self.label_exos_list[i].pack(side=tk.LEFT,fill = None,padx=5)
            spinbox.pack(side=tk.LEFT,fill = None,padx=1)
        for spins in self.spinbox_exos_list:
            spins.set(1)
        self.spinbox_exos_list[0].focus()

    def create_bareme(self):
        """ Crée l'arbre/bareme de DS d'après les valeurs rentrées pour l'instant sans valeurs de bareme"""
        arbre = Bareme()
        #Mise à jour du nb d'exos avec les valeurs des spinboxs
        nb_exos =[]
        for i,spinbox_val in enumerate(self.spinbox_parties_list):
            nb_exos.append(int(spinbox_val.get()))
        for i in range(int(self.n_parties.get())):
            arbre.root.create_child(PARTIES[i])
        for i in range(len(nb_exos)): #liste du nb d'exos par partie
            partie = arbre.root.children[i]
            for j in range(nb_exos[i]): #nb d'exos de la partie i
                partie.create_child(f"{j+1}.")
        offset = 0 # pour se décaler dans la liste des exos en fonction des parties
        for i in range(len(nb_exos)): #liste du nb d'exos par partie
            partie = arbre.root.children[i]
            nb_exo_partie = nb_exos[i]
            for j in range(nb_exo_partie):
                exo = partie.children[j]
                nb_questions = int(self.spinbox_exos_list[j+offset].get())
                for k in range(nb_questions):
                    exo.create_child(ALPHABET[k]+")")
            offset += nb_exo_partie
        # arbre.print() #test
        return arbre

class Enter_Bareme(tk.Toplevel):
    def __init__(self, parent : Create_DS, arbre : Bareme):
        super().__init__(parent)
        self.parent = parent
        self.bareme = arbre
        self.geometry('1200x400')
        self.title('Barême')
       
        questions, bareme = self.bareme.parcours_enprof(self.bareme.root) # pour l'instant bareme est probablement rempli de None

        N_notes = len(bareme)
        N_col = 20 # Nb de colonnes avant retour à la ligne
        
        # Grille : les colonnes s'alignent proprement
        for i in range(N_col):
            self.columnconfigure(i, weight=1)

        labels,self.entries = [],[]
        for i in range(N_notes):
            # Ligne 1 : en-têtes (non modifiables)
            lbl = ttk.Label(self, text=questions[i], anchor="center",
                            relief="groove", padding=5)
            lbl.grid(row=2*(i//N_col), column=i%N_col, sticky="nsew", padx=2, pady=2)
            # Ligne 2 : valeurs modifiables
            var = tk.StringVar(value=bareme[i])
            var.trace_add('write',self.redo_the_sum)
            # Si valeur change
            entry = ttk.Entry(self, textvariable=var, justify="center")
            entry.grid(row=2*(i//N_col)+1, column=i%N_col, sticky="nsew", padx=2, pady=2)
            labels.append(lbl)
            self.entries.append((entry, var))
        self.entries[0][0].focus()
        # Bonus
        ttk.Label(self, text="BONUS",
                   justify="center",
                   font = ("Palatino",14),
                   relief="groove").grid(row=2*((N_notes-1)//(N_col))+2, column=0, columnspan=2, pady=5)
        self.bonus = tk.StringVar(value="0")
        self.bonus.trace_add('write',self.redo_the_sum)
        entry = ttk.Entry(self, textvariable=self.bonus, justify="center")
        entry.grid(row=2*(i//N_col)+3, column=0,columnspan=2, sticky="nsew", padx=2, pady=2)

        # Total
        self.tot = tk.StringVar(value="0")
        self.tot.set(0)
        col = min(N_col-2, N_notes-2) # quand il y a moins de 20 notes
        ttk.Label(self, text="TOTAL", justify="center",
                  font = ("Palatino",14),
                  relief="groove").grid(row=2*((N_notes-1)//(N_col))+2, column=col, columnspan=2, pady=5)
        ttk.Entry(self, textvariable=self.tot, justify="center",state="readonly").grid(row=2*((N_notes-1)//(N_col))+3, column=col, columnspan=2, sticky="ew", pady=5)

        #Bouton validation
        self.validate_button = ttk.Button(self, text="Valider le barême",
                command=self.validate)
        self.validate_button.grid(row=2*((N_notes-1)//(N_col))+5, column=0, columnspan=N_col, sticky="ew", pady=5)
        self.validate_button.state(['disabled'])
        
        self.redo_the_sum()

    def validate(self) -> list:
        liste = []
        for _, var in self.entries:
            if var.get() != '':
                try:
                    liste.append(float(var.get()))
                except: ValueError
        if self.bonus.get() != '':
            try:
                bonus = float(self.bonus.get())
            except ValueError:
                bonus =0
        self.bareme.add_bareme(liste,bonus)
        # Changement du ds dans l'app
        ds = DS(self.bareme)
        app = self.parent.parent
        app.current_DS = ds
        app.current_DS_file = self.parent.DS_name.get() + '.json'
        app.current_DS_affichage.set(f"DS en cours d'édition: {app.current_DS_file}")
        # Autorisation de sauvegarder le DS
        app.save_DS_button.state(['!disabled'])
        # Fermeture des fenêtres
        self.parent.destroy()
        self.destroy()
        # self.bareme.print() #test
        
    def redo_the_sum(self,*args):
        sum = 0 
        for _,var in self.entries: 
            try:
                sum+= float(var.get())
            except: ValueError
        if self.bonus.get() != '':
            try:
                sum+=float(self.bonus.get())
            except: ValueError

        self.tot.set(sum)
        if self.bareme_is_OK():
            self.validate_button.state(['!disabled'])



    def bareme_is_OK(self):
        """
        Test si le barême est OK (des nombres partout)
        A appeler on change des entry ou autre.
        TODO
        """
        return True
    





if __name__ == "__main__":
    arbre_test = Bareme()
    arbre_test.root.create_child("I")
    arbre_test.root.create_child("II")
    arbre_test.root.children[0].create_child("1.")
    arbre_test.root.children[0].create_child("2.")
    arbre_test.root.children[0].create_child("3.")
    arbre_test.root.children[0].children[0].create_child("a)",0.5)
    arbre_test.root.children[0].children[0].create_child("b)",2)
    arbre_test.root.children[0].children[1].create_child("a)",1)
    arbre_test.root.children[0].children[1].create_child("b)",3)
    arbre_test.root.children[0].children[2].create_child("a)",1)
    arbre_test.root.children[1].create_child("1.")
    arbre_test.root.children[1].create_child("2.")
    arbre_test.root.children[1].create_child("3.", 1)
    arbre_test.root.children[1].children[0].create_child("a)",0.5)
    arbre_test.root.children[1].children[1].create_child("a)",2)
    arbre_test.print()
    bareme=[1,2,3,4,5,6,7,8]
    arbre_test.add_bareme(bareme)
    print(arbre_test.get_question_list())
    arbre_test.print()
    copie = Copie(arbre_test)
    notes = [0,1,2,3,4,5,6,7]
    copie.add_notes(notes,2)
    copie.put_note('II 1. a)',1000)
    copie.print()
