import tkinter as tk
from tkinter import ttk
from tkinter import filedialog
from tkinter.messagebox import showerror, askokcancel
import json
import os
from PIL import ImageTk, Image
import pymupdf
from ttkthemes import ThemedTk
import glob

from input_grade import Input_grade
from create_DS import Create_DS, Create_DS_fromfile
from ds import Bareme,Copie,DS
class Window(tk.Toplevel):
    def __init__(self, parent):
        super().__init__(parent)

        self.geometry('300x100')
        self.title('Eleve')

        ttk.Button(self,
                text='Close',
                command=self.destroy).pack(expand=True)


# class App(ThemedTk):
class App(tk.Tk):
    def __init__(self):
        # super().__init__(theme="yaru") # Pour appli avec theme
        super().__init__()
        self.ready = False
        self.load_config()   

        # self.geometry('340x415')
        self.geometry('1024x768')
        self.title('Correc_Cop')
        self.icon_image = tk.PhotoImage(file='./img/Cocop_ico.png')
        #Calculer la taille dispo pour l'image
        self.update_idletasks()
        ww = self.winfo_width()    # largeur intérieure en pixels
        wh = self.winfo_height()
        self.iconphoto(True, self.icon_image)
        #frame avec le policier
        frame_cop = ttk.Frame(self)
        #Background
        img = Image.open('./img/Cocop_ico.png')
        w,h = img.size
        self.bg_image = ImageTk.PhotoImage(img.resize((w*400//316,h*400//316)))
        self.bg = tk.Label( frame_cop, image = self.bg_image)
        self.bg.place(relx=0.5, rely=0.5, anchor='center')
        # self.bg.place(x = 0, y = 0,width=ww,height=wh)

        # Les buttons

        # Un cadre pour les 3 premiers bouttons
        frame = ttk.Frame(frame_cop)
        
        self.new_DS_button = ttk.Button(frame,
                text='Nouveau DS',
                command=self.new_DS)

        self.new_DSfromfile_button = ttk.Button(frame,
                text='Nouveau DS depuis .odt',
                command=self.new_DS_fromfile)
        
        self.load_DS_button = ttk.Button(frame,
                text='Charger DS',
                command=self.load_DS)

        self.save_DS_button = ttk.Button(frame,
                        text='Sauvegarder DS',
                        command=self.save_DS)
        
        self.report_button = ttk.Button(frame_cop,
                text='BILAN',
                command=self.report)
        self.report_button.state(['disabled'])
        
        self.load_class_button = ttk.Button(frame_cop,
                text='Charger une classe',
                command=self.load_class)
        
        self.input_button = ttk.Button(self,
                text='Saisir les notes',
                command=self.input)
        self.input_button.state(['disabled'])

        # Frame des listboxs
        frame_listbox = ttk.Frame(self)
        # Liste des élèves
        self.listbox = tk.Listbox(frame_listbox,
                            listvariable=self.class_list,
                            height=6,
                            selectmode=tk.BROWSE,
                            exportselection = False,
                            )
        
        v_scrollbar = ttk.Scrollbar(frame_listbox,
                                    orient=tk.VERTICAL,
                                    command=self.listbox.yview
                                    )
        self.listbox['yscrollcommand'] = v_scrollbar.set
        self.listbox.bind('<<ListboxSelect>>', self.pupil_selected) #pour autoriser à saisir les notes si eleve selectionné
        self.listbox.bind('<Double-1>', self.input) # pour lancer la saisie des notes par dble click sur nom

        # Liste des PDF
        listbox_pdf = tk.Listbox(frame_listbox,
                                    listvariable=self.pdf_list,
                                    height=6,
                                    selectmode=tk.BROWSE,
                                    exportselection = False,
                                    )
                
        v_scrollbar_pdf = ttk.Scrollbar(frame_listbox,
                                    orient=tk.VERTICAL,
                                    command=listbox_pdf.yview
                                    )
        listbox_pdf['yscrollcommand'] = v_scrollbar_pdf.set
        listbox_pdf.bind('<<ListboxSelect>>', self.pdf_preview) #pour visualiser une miniature
        # listbox_pdf.bind('<Double-1>', self.pdf_preview) # pour lancer la saisie des notes par dble click sur nom
        

        frame_labels = ttk.Frame(self)
        label_eleve = ttk.Label(frame_labels, 
                            text='Élève:',
                            font = ("Palatino",14)
                        )
        label_DS = ttk.Label(frame_cop, 
                            textvariable = self.current_DS_affichage,
                            font = ("Palatino",14)
                        )
        label_pdf_dir = ttk.Label(frame_labels, 
                            textvariable = self.current_pdf_dir_affich,
                            font = ("Palatino",12)                        )

        load_pdfdir_button = ttk.Button(frame_listbox,
                        text='Choisir un répertoire pour les pdf',
                        command=self.select_pdf_dir)
        
        #CAnvas avec preview du pdf
        self.canvas_size = 1024//2, 3*768//4
        self.canvas = tk.Canvas(bg='lightblue',width =1024//2 , height=3*768//4)
        
        
        #Placement des bouttons
        #Plus tard peut être sur une grille
        
        label_pdf_dir.pack(expand = False, side=tk.RIGHT,padx=10)
        label_eleve.pack(expand = False, side=tk.LEFT,padx=10)
        
        self.listbox.pack(expand = False,side=tk.LEFT,pady=10,padx=10)
        v_scrollbar.pack(side=tk.LEFT, fill=tk.Y,pady=10)
        v_scrollbar_pdf.pack(side=tk.RIGHT, fill=tk.Y,pady=10,padx=10)
        listbox_pdf.pack(expand = False,side=tk.RIGHT,pady=10)
        self.input_button.pack(expand = False, side=tk.BOTTOM,pady = 10)
        frame_listbox.pack(expand = False, side = tk.BOTTOM,fill='x')
        frame_labels.pack(expand = False, side = tk.BOTTOM,fill='x')
        load_pdfdir_button.pack(expand = True, side=tk.TOP)
        
        label_DS.pack(expand=True)
        frame.pack(expand=True)
        self.new_DSfromfile_button.pack(expand=True, side = tk.LEFT, fill = 'x')
        self.new_DS_button.pack(expand=True, side = tk.LEFT, fill = 'x')
        self.load_DS_button.pack(expand=True, side = tk.LEFT, fill = 'x')
        self.save_DS_button.pack(expand =True , fill= 'x')
        self.save_DS_button.state(['disabled'])
        self.report_button.pack(expand=True)
        self.load_class_button.pack(expand=True)
        frame_cop.pack(expand =True, side = tk.LEFT,fill='both')

        self.canvas.pack(expand =True, side = tk.RIGHT)

        self.ready = True
       
        
        

    #charge la config
    def load_config(self):
        try:
            with open('config.json') as fich:
                self.params  = json.load(fich)
        except Exception as e:
            print("Pas de fichier config.json ou problème de lecture")
            print("e")
        self.class_list=tk.Variable(value=[])
        self.pdf_list=tk.Variable(value=[])
        self.load_class(open_window = False)

        self.current_pdf_dir = self.params["pdf dir"]
        self.current_pdf_dir_affich = tk.StringVar(self,value = f'Répertoire pdf: {self.params["pdf dir"]}' )
        if self.params["pdf dir"]: # Si on a un répertoire par défaut
            self.make_pdf_list(self.params["pdf dir"])
        self.current_DS_file = self.params["last_DS"]
        self.current_DS_affichage = tk.StringVar ( self,value = f"DS en cours d'édition: {self.current_DS_file}")
        self.pdf_path = None #rien de sélectionné dans la liste des pdf
        if self.current_DS_file is not None:
            self.load_DS(self.current_DS_file)
        

    # Les actions
    def new_DS(self):
        if askokcancel(title='ATTENTION', message='Voulez vous vraiment créer un nouveau DS ?' \
        ' \n (aucune note déjà entrée ne sera conservée)'):
            window = Create_DS(self)
            window.grab_set()

    def new_DS_fromfile(self):
        if askokcancel(title='ATTENTION', message='Voulez vous vraiment créer un nouveau DS ?' \
        ' \n (aucune note déjà entrée ne sera conservée)'):
            window = Create_DS_fromfile(self)
            window.grab_set()

    def save_DS(self):
        ####
        # TODO Faire une sauvegarde automatique après chaque note entrée
        # Désactivable par une option dans config
        ####
        if self.current_DS is None:
            showerror(title='Erreur',message = "Il faut d'abord charger un DS ou créer un DS avant de pouvoir le sauvegarder")
        else:
            self.current_DS.save_to_file('./DS/'+self.current_DS_file)
            self.save_DS_button.state(['disabled'])

        
    def load_DS(self,path=None):

        #Si on ne fournit pas de path on sélectionne un fichier
        if path is None:
            path = filedialog.askopenfilename(filetypes=(("Data files", "*.json"),("Text files", "*.txt"),('All files', '*.*')),
                                            initialdir = os.path.realpath(os.path.dirname(__file__)+'./DS/'))
        else:
            path = './DS/' + path
        # Lecture du json
        try:
            with open(path) as fich:
                    self.current_DS = DS()
                    dico = json.load(fich)
                    self.current_DS.load_from_dic(dico)
                    self.current_DS_file = os.path.basename(path)
                    self.current_DS_affichage.set(f"DS en cours d'édition: {self.current_DS_file}")
                    if self.ready:
                        self.refresh_pupils_list()
        except Exception as e:
                print(f"Pas de fichier {path} ou problème de lecture")
                print(e)

    def refresh_pupils_list(self):
        """
        Met en évidence les élèves dont on a déjà rentré les notes 
        """
        color =  "#EFA967"
        if self.current_DS:
            eleves = self.current_DS.eleves
            for i,pupil in enumerate(self.class_list.get()):
                if pupil in eleves:
                    self.listbox.itemconfig(i,bg = color)

    def report(self):
        window = Window(self)
        window.grab_set()
    def load_class(self,open_window = True):
        #select path
        if open_window:
            #Select file
            path = filedialog.askopenfilename(filetypes=(("Text files", "*.txt"),('All files', '*.*')),
                                              initialdir = os.path.realpath(os.path.dirname(__file__)+'./classes/')) #initialdir=Path(sys.executable).parent
            if not(path): #If cancel is clicked
                return #Do nothing
        else:
            path = './classes/'+ self.params["class_file"]
        with open(path,encoding='utf-8') as fichier:
            liste =[]
            self.tiertps = []
            for line in fichier:
                ligne=line.split(',')
                liste.append(ligne[0])
                if len(ligne)>1:
                    self.tiertps.append(int(ligne[1]))
            self.class_list.set(liste)
    def pupil_selected(self,event):
        #Alors on peut saisir les notes
        self.input_button.state(['!disabled'])
        self.refresh_pupils_list()
    def input(self,event=''):
        # On récupère le nom de l'élève
        selection = event.widget.curselection()
        if selection:
            index = selection[0]
            eleve = event.widget.get(index)
        if self.current_DS is None:
            showerror(title='Erreur',message = "Il faut d'abord charger un DS ou créer un DS avant d'entrer les notes")
        elif self.pdf_path is None:
            showerror(title='Erreur',message = "Il faut sélectionner un pdf à corriger dans la liste ")
        else:
            window = Input_grade(self, self.current_DS, self.pdf_path, eleve)
            window.grab_set()

    def select_pdf_dir(self):
        """
        Pour sélectionner là où on va chercher les pdf
        """
        path = filedialog.askdirectory(title="Sélectionner le répertoire des pdf", initialdir = os.path.realpath(os.path.dirname(__file__))) #initialdir=Path(sys.executable).parent
        if path:
            self.current_pdf_dir = path
            self.current_pdf_dir_affich.set(value = f'Répertoire pdf: {path}' )
            self.make_pdf_list(path)

    def make_pdf_list(self,dir_path):
        """
        Affiche la liste des pdf dans le répertoire et une peview du 1er pdf de la liste
        """
        liste = glob.glob("*.pdf",root_dir=os.path.realpath(dir_path))
        self.pdf_list.set(value=liste)

    def pdf_preview(self,event=''):
        """
        affiche la miniature de la première page du pdf sélectionné dans la listpox_pdf
        """
        selection = event.widget.curselection()
        if selection:
            index = selection[0]
            pdf = event.widget.get(index)
        path = os.path.join(self.current_pdf_dir,pdf)
        self.pdf_path = path
        doc = pymupdf.open(path)
        page = doc[0]
        pixmap = page.get_pixmap()
        w,h = pixmap.width, pixmap.height
        wcanvas,hcanvas = self.canvas_size
        mat = pymupdf.Matrix(wcanvas/w, wcanvas/w) #Ajuste le zoom
        pixmap = page.get_pixmap(matrix = mat)
        photo = tk.PhotoImage(data=pixmap.tobytes("ppm"))
        self.canvas.delete("all")
        self.canvas.create_image(0, 0, anchor="nw", image=photo)

if __name__ == "__main__":
    app = App()
    app.mainloop()