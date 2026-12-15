import random #directions aleatoires + max energie des papillons
import sys 
import pygame
import math #pour les calculs de direction et d'angle


#lignes 105-108, 127-131, 136-142, 174, 356 ont ete faits par ia




# Initialisation de Pygame
pygame.init()

# Dimensions de la fenêtre
LARGEUR = 950
HAUTEUR = 750
ECRAN = pygame.display.set_mode((LARGEUR, HAUTEUR))
pygame.display.set_caption("Simulateur de Vie : Évolution des Papillons")

# Couleurs de l'interface
BLANC = (245, 245, 245)
NOIR = (30, 30, 30)
GRIS_CLAIR = (220, 220, 220)
GRIS_FONCE = (70, 70, 70)
VERT = (46, 204, 113)
ROUGE = (231, 76, 60)
BLEU_ACCENT = (52, 152, 219)
FOND_CARTE = (255, 255, 255)

# Police d'écriture
POLICE_TITRE = pygame.font.SysFont("Arial", 28, bold=True)
POLICE_TEXTE = pygame.font.SysFont("Arial", 16)
POLICE_PETIT = pygame.font.SysFont("Arial", 14)


class Maillon:
    def __init__(self, papillon):
        self.papillon = papillon
        self.suivant = None


class ListeChainee:
    def __init__(self):
        self.tete = None
        self._taille = 0

    def ajouter(self, papillon):
        nouveau = Maillon(papillon)
        nouveau.suivant = self.tete
        self.tete = nouveau
        self._taille += 1

    def supprimer_morts(self):
        while self.tete and not self.tete.papillon.is_alive():
            self.tete = self.tete.suivant
            self._taille -= 1

        courant = self.tete
        while courant and courant.suivant:
            if not courant.suivant.papillon.is_alive():
                courant.suivant = courant.suivant.suivant
                self._taille -= 1
            else:
                courant = courant.suivant

    def taille(self):
        return self._taille

    def est_vide(self):
        return self.tete is None

#historique
class Pile:
    def __init__(self):
        self.elements = []

    def empiler(self, element):
        self.elements.append(element)

    def depiler(self):
        if not self.est_vide():
            return self.elements.pop()
        return None

    def est_vide(self):
        return len(self.elements) == 0

    def taille(self):
        return len(self.elements)


#class de papillon

class Papillon:
    def __init__(self, x, y, color_name, energy):
        self.x = x
        self.y = y
        self.color_name = color_name
        self.color_rgb = self._resolve_color(color_name)
        self.energy = energy  
        self.speed = 2.5
        self.size = 6
        
        #Direction initiale aléatoire pour un vrai vol fluide
        angle = random.uniform(0, 2 * math.pi)
        self.vx = math.cos(angle) * self.speed
        self.vy = math.sin(angle) * self.speed

    def _resolve_color(self, name):
        predefined = {
            "blue": (52, 152, 219),
            "red": (231, 76, 60),
            "black": (40, 40, 40),
            "green": (46, 204, 113),
            "yellow": (241, 196, 15),
            "purple": (155, 89, 182),
            "orange": (230, 126, 34)
        }
        return predefined.get(name, (120, 120, 120))

    def move(self, width, height, climat, consomer_energie=True):
        #Légère variation aléatoire de la direction
        self.vx += random.uniform(-0.4, 0.4)
        self.vy += random.uniform(-0.4, 0.4)
        
        #Vitesse maximale
        v = (self.vx**2 + self.vy**2)**0.5
        if v > self.speed:
            self.vx = (self.vx / v) * self.speed
            self.vy = (self.vy / v) * self.speed

        self.x += self.vx
        self.y += self.vy

        # Rebond sur les bords de l'écran
        if self.x <= self.size or self.x >= width - self.size:
            self.vx *= -1
            self.x = max(self.size, min(width - self.size, self.x))
        if self.y <= self.size or self.y >= height - self.size:
            self.vy *= -1
            self.y = max(self.size, min(height - self.size, self.y))

        # condition
        regles_adaptation = {
            "Tempéré": ["green", "blue", "yellow"],
            "Aride": ["red", "orange", "yellow"],
            "Sombre / Forêt dense": ["black", "green", "purple"],
            "Prairies fleuries": ["yellow", "green", "orange"],
            "Montagne neigeuse": ["blue", "black", "purple"],
            "Jungle tropicale": ["green", "purple", "red"]
        }

        # Récupère la liste des couleurs avantagées pour le climat actuel (par défaut aucune si non trouvé)
        couleurs_favorisees = regles_adaptation.get(climat, [])

        # Attribution du coût d'énergie selon l'adaptation
        if self.color_name in couleurs_favorisees:
            cout_energie = 0.25  #Avantage (survit longtemps)
        else:
            cout_energie = 0.4  #Malus (se fatigue plus vite)

        if consomer_energie:
            self.energy -= cout_energie

    def is_alive(self):
        return self.energy > 0

    def draw(self, surface):
        #le corps de papillon
        pygame.draw.circle(surface, self.color_rgb, (int(self.x), int(self.y)), self.size)


    # Decor faite à la main puis amélioré par l'ia
def dessiner_decor_biome(surface, decor_elements, type_decor):
    for elem in decor_elements:
        x, y, t = elem["x"], elem["y"], elem["taille"]
        
        if type_decor == "iceberg":
            # Ombre et reflet montagnes
            points_ombre = [(x + 4, y - t + 4), (x - t // 1.4 + 4, y + t // 2 + 4), (x + t // 1.4 + 4, y + t // 2 + 4)]
            points = [(x, y - t), (x - t // 1.4, y + t // 2), (x + t // 1.4, y + t // 2)]
            pygame.draw.polygon(surface, (210, 225, 240), points_ombre)
            pygame.draw.polygon(surface, (245, 250, 255), points)
            pygame.draw.polygon(surface, (170, 200, 230), points, 2)
            pygame.draw.line(surface, (255, 255, 255), (x, y - t), (x - t // 5, y - t // 3), 3)

        elif type_decor == "dune":
            # Dunes de sable 
            pygame.draw.ellipse(surface, (200, 175, 135), (x - 2, y + 2, t * 2, t))
            pygame.draw.ellipse(surface, (235, 210, 170), (x, y, t * 2, t))
            pygame.draw.arc(surface, (180, 150, 110), (x, y, t * 2, t), 0, 3.14, 3)

        elif type_decor == "arbre":
            # Forêt
            pygame.draw.rect(surface, (30, 20, 15), (x - 4, y, 8, t * 1.6))
            pygame.draw.circle(surface, (10, 20, 15), (x, y - 5), t + 2)
            pygame.draw.circle(surface, (20, 45, 30), (x, y - 8), t)
            pygame.draw.circle(surface, (35, 70, 45), (x - t // 3, y - t // 3), t // 1.5)

        elif type_decor == "fleur":
            # Prairies fleuries
            fx_col = elem["extra"]
            pygame.draw.line(surface, (100, 160, 80), (x, y + t // 3), (x - 3, y - t // 3), 2)
            for angle_fleur in range(0, 360, 90):
                rad = math.radians(angle_fleur)
                px = x + int(math.cos(rad) * (t // 4))
                py = y + int(math.sin(rad) * (t // 4))
                pygame.draw.circle(surface, fx_col, (px, py), t // 4)
            pygame.draw.circle(surface, (255, 240, 100), (x, y), t // 5)
            pygame.draw.circle(surface, (255, 255, 255), (x, y), t // 8)

        elif type_decor == "feuille":
            # Jungle tropicale 
            pygame.draw.ellipse(surface, (15, 55, 35), (x + 3, y + 3, t * 1.6, t))
            pygame.draw.ellipse(surface, (30, 105, 60), (x, y, t * 1.5, t))
            pygame.draw.line(surface, (55, 145, 90), (x + 3, y + t // 2), (x + t * 1.4, y + t // 2), 2)

        elif type_decor == "buisson":
            # Buissons 
            pygame.draw.circle(surface, (110, 160, 110), (x, y + 4), t // 2)
            pygame.draw.circle(surface, (140, 200, 140), (x, y), t // 2)
            pygame.draw.circle(surface, (165, 225, 165), (x + t // 4, y - 3), t // 3)


#MENU DE CONFIGURATION

def executer_menu():
    # Interface Menu
    couleurs_dict = {
        "blue": "Bleu",
        "red": "Rouge",
        "black": "Noir",
        "green": "Vert",
        "yellow": "Jaune",
        "purple": "Violet",
        "orange": "Orange"
    }
    cles_couleurs = list(couleurs_dict.keys())
    
    quantites_str = {c: "1" for c in cles_couleurs}
    index_couleur_actif = 0
    
    climats = [
        "Tempéré", 
        "Aride", 
        "Sombre / Forêt dense", 
        "Prairies fleuries", 
        "Montagne neigeuse", 
        "Jungle tropicale"
    ]
    index_climat = 0

    #Descriptions des règles pour chaque biome
    descriptions_biomes = {
        "Tempéré": "Vert, Bleu et Jaune survivent le mieux.",
        "Aride": "Rouge, Orange et Jaune avantagent la survie.",
        "Sombre / Forêt dense": "Noir, Vert et Violet sont les plus adaptés.",
        "Prairies fleuries": "Jaune, Vert et Orange avantagent la survie.",
        "Montagne neigeuse": "Bleu, Noir et Violet survivent le mieux.",
        "Jungle tropicale": "Vert, Violet et Rouge sont les plus adaptés."
    }

    horloge = pygame.time.Clock()
    continuer = True
    while continuer:
        ECRAN.fill(GRIS_CLAIR)
        
        #En-tête du menu
        titre = POLICE_TITRE.render("SIMULATEUR DE VIE : ÉVOLUTION DES PAPILLONS", True, NOIR)
        ECRAN.blit(titre, (LARGEUR // 2 - titre.get_width() // 2, 20))
        
        inst = POLICE_TEXTE.render("Cliquez ou utilisez HAUT/BAS | Tapez un nombre | 'C' ou clic pour le climat", True, GRIS_FONCE)
        ECRAN.blit(inst, (LARGEUR // 2 - inst.get_width() // 2, 55))

        #Cadre interactif pour les populations
        y_pos = 95
        rects_papillons = []
        for i, cle in enumerate(cles_couleurs):
            est_actif = (i == index_couleur_actif)
            couleur_fond_ligne = (210, 235, 255) if est_actif else FOND_CARTE
            
            rect_ligne = pygame.Rect(50, y_pos, LARGEUR - 100, 30)
            rects_papillons.append(rect_ligne)
            
            pygame.draw.rect(ECRAN, couleur_fond_ligne, rect_ligne, border_radius=6)
            pygame.draw.rect(ECRAN, BLEU_ACCENT, rect_ligne, 2, border_radius=6)

            nom_fr = couleurs_dict[cle]
            valeur_actuelle = quantites_str[cle] if quantites_str[cle] != "" else "0"
            texte_ligne = f"• Nombre de papillons [{nom_fr}] : {valeur_actuelle}"
            
            couleur_texte = BLEU_ACCENT if est_actif else NOIR
            img_ligne = POLICE_TEXTE.render(texte_ligne, True, couleur_texte)
            ECRAN.blit(img_ligne, (70, y_pos + 5))
            y_pos += 36

        #Section Climat
        y_pos += 5
        rect_climat = pygame.Rect(50, y_pos, LARGEUR - 100, 42)
        pygame.draw.rect(ECRAN, FOND_CARTE, rect_climat, border_radius=6)
        pygame.draw.rect(ECRAN, (41, 128, 185), rect_climat, 2, border_radius=6)
        
        climat_actuel = climats[index_climat]
        climat_actif_texte = f"Climat choisi : {climat_actuel} (Cliquez ici ou appuyez sur 'C' pour changer)"
        img_climat = POLICE_TEXTE.render(climat_actif_texte, True, (41, 128, 185))
        ECRAN.blit(img_climat, (70, y_pos + 10))

        #Section règles d'adaptation dynamiques selon le biome sélectionné
        y_pos += 55
        regles_titre = POLICE_TEXTE.render("Règle d'adaptation pour le biome sélectionné :", True, NOIR)
        ECRAN.blit(regles_titre, (50, y_pos))
        
        texte_regle_biome = f"• {climat_actuel} : {descriptions_biomes.get(climat_actuel, '')}"
        r_img = POLICE_PETIT.render(texte_regle_biome, True, GRIS_FONCE)
        ECRAN.blit(r_img, (70, y_pos + 28))

        #Instruction 
        y_pos += 75
        txt_lancer_info = POLICE_TEXTE.render("Appuyez sur ESPACE ou ENTRÉE pour lancer la simulation", True, VERT)
        ECRAN.blit(txt_lancer_info, (LARGEUR // 2 - txt_lancer_info.get_width() // 2, y_pos))

        pygame.display.flip()
        horloge.tick(60)

        #Gestion des événements
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
                
            elif event.type == pygame.MOUSEBUTTONDOWN:
                souris_x, souris_y = event.pos
                
                for i, rect in enumerate(rects_papillons):
                    if rect.collidepoint(souris_x, souris_y):
                        index_couleur_actif = i
                
                if rect_climat.collidepoint(souris_x, souris_y):
                    index_climat = (index_climat + 1) % len(climats)

            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    pygame.quit()
                    sys.exit()
                elif event.key == pygame.K_SPACE or event.key == pygame.K_RETURN:
                    quantites_finales = {c: int(val) if val.isdigit() and int(val) >= 0 else 0 for c, val in quantites_str.items()}
                    return quantites_finales, climats[index_climat]
                elif event.key == pygame.K_UP:
                    index_couleur_actif = (index_couleur_actif - 1) % len(cles_couleurs)
                elif event.key == pygame.K_DOWN:
                    index_couleur_actif = (index_couleur_actif + 1) % len(cles_couleurs)
                elif event.key == pygame.K_BACKSPACE:
                    cle_courante = cles_couleurs[index_couleur_actif]
                    quantites_str[cle_courante] = quantites_str[cle_courante][:-1]
                #modifé par l'ia pour eviter de quitter la page quand on clique sur une autre clé
                elif event.key == pygame.K_c:
                    index_climat = (index_climat + 1) % len(climats)
                else:
                    nom_touche = pygame.key.name(event.key)
                    if nom_touche.isdigit():
                        cle_courante = cles_couleurs[index_couleur_actif]
                        if quantites_str[cle_courante] == "10":
                            quantites_str[cle_courante] = nom_touche
                        elif len(quantites_str[cle_courante]) < 4:
                            quantites_str[cle_courante] += nom_touche


#BOUCLE PRINCIPALE DE SIMULATION

def afficher_ecran_fin(climat, config_initiale, gagnant):
    couleurs_fr = {
        "blue": "Bleu", "red": "Rouge", "black": "Noir", 
        "green": "Vert", "yellow": "Jaune", "purple": "Violet", "orange": "Orange"
    }
    horloge = pygame.time.Clock()
    
    while True:
        ECRAN.fill(GRIS_CLAIR)

        titre = POLICE_TITRE.render("FIN DE LA SIMULATION - RÉSULTATS", True, ROUGE)
        ECRAN.blit(titre, (LARGEUR // 2 - titre.get_width() // 2, 70))

        y = 140
        txt_climat = POLICE_TEXTE.render(f"Climat sélectionné : {climat}", True, NOIR)
        ECRAN.blit(txt_climat, (100, y))

        y += 40
        txt_pop = POLICE_TEXTE.render("Population de départ configurée :", True, NOIR)
        ECRAN.blit(txt_pop, (100, y))

        y += 28
        for couleur, qte in config_initiale.items():
            if qte > 0:
                nom_fr = couleurs_fr.get(couleur, couleur)
                ligne = POLICE_TEXTE.render(f" - {nom_fr} : {qte} papillons", True, GRIS_FONCE)
                ECRAN.blit(ligne, (120, y))
                y += 24

        y += 25
        gagnant_fr = couleurs_fr.get(gagnant, gagnant)
        txt_gagnant = POLICE_TITRE.render(f"Espèce dominante : {gagnant_fr}", True, VERT)
        ECRAN.blit(txt_gagnant, (100, y))

        y += 110
        txt_instruction = POLICE_TEXTE.render("67676767676767", True, GRIS_FONCE)
        ECRAN.blit(txt_instruction, (LARGEUR // 2 - txt_instruction.get_width() // 2, y))

        pygame.display.flip()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    return executer_menu()
                
        horloge.tick(30)

def lancer_simulation(config_population, climat):
    seed_val = sum(hash(couleur) * quantite for couleur, quantite in config_population.items())
    random.seed()

    #couleurs de fond
    config_biomes = {"Tempéré": {"fond": (235, 247, 235), "type": "buisson"},
        "Aride": {"fond": (250, 240, 215), "type": "dune"},
        "Sombre / Forêt dense": {"fond": (25, 38, 30), "type": "arbre"},
        "Prairies fleuries": {"fond": (245, 252, 225), "type": "fleur"},
        "Montagne neigeuse": {"fond": (230, 242, 252), "type": "iceberg"},
        "Jungle tropicale": {"fond": (30, 95, 60), "type": "feuille"}
    }
    
    biome_info = config_biomes.get(climat, {"fond": (240, 240, 240), "type": "buisson"})
    couleur_fond = biome_info["fond"]
    type_decor = biome_info["type"]

    #liste de décor aléatoire pour le biome choisi
    decor_elements = []
    for _ in range(30):
        dx = random.randint(30, LARGEUR - 30)
        dy = random.randint(40, HAUTEUR - 130)
        taille = random.randint(15, 40)
        
        # Pour les prairies fleuries, on stocke aussi des couleurs de fleurs aléatoires
        couleur_fleur = random.choice([(255, 100, 150), (255, 220, 50), (200, 100, 255), (255, 255, 255)]) if type_decor == "fleur" else None
        
        decor_elements.append({"x": dx, "y": dy, "taille": taille, "extra": couleur_fleur})

    historique_pile = Pile()
    historique_pile.empiler(f"Simulation initialisée avec le climat {climat}")

    population = ListeChainee()
    largeur_zone = LARGEUR
    hauteur_zone = HAUTEUR - 90
#Creation d'un papillon
    for couleur, quantite in config_population.items():
        for _ in range(quantite):
            x = random.randint(50, largeur_zone - 50)
            y = random.randint(50, hauteur_zone - 50)
            p = Papillon(x, y, couleur, energy=random.randint(200, 300))
            population.ajouter(p)

    horloge = pygame.time.Clock()
    en_cours = True

    while en_cours:
        #Application du fond coloré du biome
        ECRAN.fill(couleur_fond)

        #Dessin du décor en arrière-plan selon le biome
        for elem in decor_elements:
            x, y, t = elem["x"], elem["y"], elem["taille"]
            dessiner_decor_biome(ECRAN, decor_elements, type_decor)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            elif event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                return

        #Affichage et déplacement des papillons par-dessus le décor
        courant = population.tete
        while courant is not None:
            p = courant.papillon
            p.move(largeur_zone, hauteur_zone, climat)
            p.draw(ECRAN)
            courant = courant.suivant

        population.supprimer_morts()

        #Conditions de fin
        if population.taille() == 0:
            for _ in range(240):
                for event in pygame.event.get():
                    if event.type == pygame.QUIT:
                        pygame.quit()
                        sys.exit()
                    elif event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                        return
                
                pygame.display.flip()
                horloge.tick(60)

            afficher_ecran_fin(climat, config_population, "Aucune (Extinction totale)")

        couleurs_restantes = set()  #couleur qui reste dans la population
        c = population.tete
        while c is not None:
            couleurs_restantes.add(c.papillon.color_name)
            c = c.suivant

        if len(couleurs_restantes) == 1 and population.taille() > 0 : #determiner le gagnant
            dernier_gagnant = list(couleurs_restantes)[0]
            
            for _ in range(240):    #4 seconds de pause(60tick=1s)
                for event in pygame.event.get():
                    if event.type == pygame.QUIT:
                        pygame.quit()
                        sys.exit()
                    elif event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                        return
                
                ECRAN.fill(couleur_fond)
                dessiner_decor_biome(ECRAN, decor_elements, type_decor) 
 
                courant = population.tete
                while courant is not None:
                    p = courant.papillon
                    p.move(largeur_zone, hauteur_zone, climat, consomer_energie=False)
                    p.draw(ECRAN)
                    courant = courant.suivant
                population.supprimer_morts()

                pygame.display.flip()
                horloge.tick(60)

            afficher_ecran_fin(climat, config_population, dernier_gagnant)  #resultats

        pygame.display.flip()
        horloge.tick(60)    #60 fps

#MENU

if __name__ == "__main__":
    while True:
        config, climat_choisi = executer_menu()
        lancer_simulation(config, climat_choisi)