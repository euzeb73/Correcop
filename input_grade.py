import tkinter as tk
from tkinter import ttk
import ttkwidgets
import glob
from PIL import Image, ImageTk
from gif import Gif
from ds import Bareme,Copie,DS
from pdfintk import PdfViewer

class Input_grade(tk.Toplevel):
    def __init__(self, parent,ds:DS):
        super().__init__(parent)
        self.copie = Copie(ds.bareme)
        #intitulés des questions, notes et bareme
        self.questions , _= self.copie.get_question_list()
        self.notes = self.copie.get_notes()
        self.bareme = ds.bareme.get_bareme()
        #On ajoute le bonus
        self.questions.append('BONUS')
        self.notes.append('NT')
        self.bareme.append(ds.bareme.bonus)

        largeur_ecran = self.winfo_screenwidth()
        hauteur_ecran = self.winfo_screenheight()
        # Fenêtre = moitié de l'écran, ancrée en haut à gauche (0, 0)
        self.geometry(f"{largeur_ecran // 2}x{hauteur_ecran}+0+0")
        # Fenêtre = tout l'écran, ancrée en haut à gauche (0, 0)
        self.geometry(f"{largeur_ecran}x{hauteur_ecran}+0+0")
        # self.resizable(False, False)
        
        self.title('Saisie des notes')

        #Hauteur en pix des gif
        size = round(3.5*hauteur_ecran/8) #350 pix pour un 800

        #L'image de fond vide pour remplacer les gifs
        im = Image.open('vide.png')
        w,h = im.size
        self.empty_img = ImageTk.PhotoImage(im.convert("RGBA").resize((round(size/h*w),size)))

        #Les gifs
        self.load_gifs(size)
        self.animation = None
        self.nb_times_gif_played = 3
        # Le label qui contiendra le gif
        self.img_label = ttk.Label(self)
        self.img_label.config(image= self.empty_img, anchor= 'center')
        
        #Clavier
        self.bind('<Key>',self.key_handler)

        # Les buttons

        # Un cadre pour les 2 premiers bouttons
        frame = ttk.Frame(self)
        
        self.nextq_button = ttk.Button(frame,
                text='Question suivante',
                command=self.nextq)
        
        self.prevq_button = ttk.Button(frame,
                text='Question précédente',
                command=self.prevq)
        
        self.prevq_button.pack(side= tk.LEFT,expand=True)
        self.nextq_button.pack(side= tk.LEFT,expand=True)

        # Un cadre pour numéro de la question et notes obtenues
        self.frame_notes = ttk.Frame(self)
        self.current_question_i = 0
        self.N_col = 11 #Doit être impair...
        N_col=self.N_col
        self.refresh_notes()

        #Le Slider de notes
        style = ttk.Style(self)        
        style.configure("my.Horizontal.TScale" ,sliderlength = 100)
        self.grade_button = ttkwidgets.TickScale(self,from_ =0, to=100,resolution=12.5,
                                                  tickinterval=12.5,style="my.Horizontal.TScale",
                                                  command = self.when_note_changed)
        self.grade_button.set(50)
        # print(self.grade_button.__getattribute__('_resolution'))
        # print(self.grade_button.get())

        # Un cadre pour les bouttons commentaires
        frame2 = ttk.Frame(self)
        
        self.jpp = ttk.Button(frame2,
                text='Jpp',
                command=lambda :self.animate_gif('jpp'))
        
        self.non = ttk.Button(frame2,
                text='NON !',
                command=lambda :self.animate_gif('non'))
        
        self.oui = ttk.Button(frame2,
                text='OUI !',
                command=lambda :self.animate_gif('oui'))
        
        self.jpp.pack(side= tk.LEFT,expand=True)
        self.non.pack(side= tk.LEFT,expand=True)
        self.oui.pack(side= tk.LEFT,expand=True)


        # LA grille
       
        fin = ttk.Button(self,
                text='Fin de la saisie',
                command=self.end)
        frame.grid(column=0, row=0 ,sticky="nsew", padx=2, pady=40,columnspan=N_col)
        # frame_notes.grid(column=0, row=1 ,sticky="nsew", padx=2, pady=2)
        #Pour le slider
        half_width = N_col // 4
        self.grade_button.grid(column=N_col//2-half_width, row=3 ,sticky="nsew", padx=2, pady=10,columnspan=2*half_width+1)
        
        self.img_label.grid(column=0, row=4 ,sticky="nsew", padx=2, pady=2,columnspan=N_col)
        frame2.grid(column=0, row=5 ,sticky="nsew", padx=2, pady=2,columnspan=N_col)
        fin.grid(column=0, row=6 ,sticky="nsew", padx=2, pady=40,columnspan=N_col)

        #Test
        # test_frame = ttk.Frame(self)
        test_frame = PdfViewer(self,"C:\Info\Correcop\exemple.pdf")
        # test = ttk.Button(test_frame,text='TEST')
        # test.pack(expand=True)
        for i in range(2*N_col+1):
            self.columnconfigure(i, weight=1)
        test_frame.grid(column=N_col,row=0,rowspan=10,columnspan=N_col+1,sticky="nsew")

    def refresh_notes(self):
        """
        Mets à jour les questions et les notes.
        """
        N_col=self.N_col
        start = self.current_question_i-(N_col-1)//2 #Pas grave si c'est négatif
        stop = (self.current_question_i+(N_col-1)//2)
        if stop < len(self.questions):
            to_show=list(range(start,stop+1))
        else:
            to_show = list(range(start,len(self.questions))) #Jusqu'au bout de la liste
            to_add = stop - len(self.questions) + 1 #on ajoute les questions du début
            to_show += list(range(to_add))
        notes = []
        for i in to_show:
            if self.notes[i] == 'NT':
                notes.append(self.notes[i])
            else:
                notes.append(f'{round(self.notes[i],2)}/{self.bareme[i]}')
        questions = [f'{self.questions[i]}' for i in to_show]
                
        for i in range(N_col):
            self.frame_notes.columnconfigure(i, weight=1)
            quest = ttk.Label(self, text=questions[i], anchor="center",
                            relief="groove", padding=5)
            quest.grid(row=1, column=i, sticky="nsew", padx=2, pady=2)
            pts = ttk.Label(self, text=notes[i], anchor="center",
                            relief="groove", padding=5)
            pts.grid(row=2, column=i, sticky="nsew", padx=2, pady=2)
            if i == N_col //2: # Pour celle du milieu:
                quest.configure(background='light cyan',borderwidth=3, relief="raised")
                pts.configure(background='light cyan',borderwidth=3, relief="raised")

    def when_note_changed(self,event):
        """
        Qaund on bouge le slider, on recalcule la note et on met à jour la valeur de la note
        """
        pts = self.bareme[self.current_question_i]
        percent = float(self.grade_button.get())
        self.notes[self.current_question_i] = percent*pts/100 
        self.refresh_notes()   
    
    # def adjust_grade_button(self,min,max,step):
    #     self.grade_button.__setattr__('_start',min)

    def load_gifs(self,size=220):
        self.gifs_dic ={}
        list = glob.glob('./gifs/*.gif')
        for file in list:
            self.gifs_dic[file[7:-4]]=Gif(file,size)
        print(self.gifs_dic)
        self.current_gif = self.empty_img

    def animate_gif(self,gif_name):
        if self.current_gif == gif_name:
            gif = self.gifs_dic[gif_name]
            if gif.nb_played < self.nb_times_gif_played:
                self.img_label.config(image= gif.current_frame)
                gif.next_frame()
                self.animation = self.after(75,self.animate_gif,gif_name)
            else:
                self.after_cancel(self.animation)
                gif.reset()
                self.img_label.config(image= self.empty_img)
        else:
            if self.animation is not None:
                self.after_cancel(self.animation)
            self.current_gif = gif_name
            self.animate_gif(gif_name)

    def non_traite(self):
        """
        Mets la question courante en NT et passe à la suivante
        """
        self.notes[self.current_question_i] = 'NT'
        self.nextq()
    def next10q(self):
        for i in range(10):
            self.nextq()
    def prev10q(self):
        for i in range(10):
            self.prevq()
    def nextq(self):
        if self.current_question_i < len(self.questions)-1 :
            self.current_question_i+=1
        else:
            self.current_question_i = 0
        self.refresh_notes()
    def prevq(self):
        if self.current_question_i > 0:
            self.current_question_i-=1
        else:
            self.current_question_i = len(self.questions)-1
        self.refresh_notes()
    def key_handler(self,event):
        if event.keysym == 'Right':
            self.nextq()
        if event.keysym == 'Left':
            self.prevq()
        if event.keysym == 'Next': #Page up
            self.next10q()
        if event.keysym == 'Prior': #PAge Down TODO: passer à SHIFT left et right mais pas géré nativement en tkinter apparement
            self.prev10q()
        if event.keysym == 'n' or event.keysym == 'N' :
            self.animate_gif('non')
        if event.keysym == 'o' or event.keysym == 'O' :
            self.animate_gif('oui')
        if event.keysym == 'j' or event.keysym == 'J' :
            self.animate_gif('jpp')
        if event.keysym == 'm':
            self.non_traite()
    def end(self):
        self.destroy()