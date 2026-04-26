import sqlite3, random, os

DB = "sociallytics.db"

DDL = """
CREATE TABLE IF NOT EXISTS D_Annee      (IdAnnee INTEGER PRIMARY KEY, Annee INTEGER);
CREATE TABLE IF NOT EXISTS D_Trimestre  (IdTrimestre INTEGER PRIMARY KEY, Trimestre INTEGER, IdAnnee INTEGER);
CREATE TABLE IF NOT EXISTS D_Mois       (IdMois INTEGER PRIMARY KEY, Mois INTEGER, NomMois TEXT, IdTrimestre INTEGER);
CREATE TABLE IF NOT EXISTS D_Temps      (IdTemps INTEGER PRIMARY KEY, Jour TEXT, IdMois INTEGER);
CREATE TABLE IF NOT EXISTS D_Region     (IdRegion INTEGER PRIMARY KEY, NomRegion TEXT);
CREATE TABLE IF NOT EXISTS D_Profil     (IdProfil INTEGER PRIMARY KEY, NomProfil TEXT);
CREATE TABLE IF NOT EXISTS D_Membre     (IdMembre INTEGER PRIMARY KEY, IdProfil INTEGER, IdRegion INTEGER);
CREATE TABLE IF NOT EXISTS D_Annonceur  (IdAnnonceur INTEGER PRIMARY KEY, NomAnnonceur TEXT);
CREATE TABLE IF NOT EXISTS D_Publicite  (IdPub INTEGER PRIMARY KEY, NomPub TEXT, IdAnnonceur INTEGER);
CREATE TABLE IF NOT EXISTS D_Categorie  (IdCategorie INTEGER PRIMARY KEY, NomCategorie TEXT);
CREATE TABLE IF NOT EXISTS D_Createur   (IdCreateur INTEGER PRIMARY KEY, NomCreateur TEXT, IdCategorie INTEGER);
CREATE TABLE IF NOT EXISTS D_Contenu    (IdContenu INTEGER PRIMARY KEY, IdCreateur INTEGER);
CREATE TABLE IF NOT EXISTS D_TypeAction (IdTypeAction INTEGER PRIMARY KEY, TypeAction TEXT);
CREATE TABLE IF NOT EXISTS F_Interaction(
    IdMembre    INTEGER, IdPub INTEGER, IdContenu INTEGER,
    IdTemps     INTEGER, IdTypeAction INTEGER,
    DureeVisionnage INTEGER, Revenu REAL,
    PRIMARY KEY(IdMembre,IdPub,IdContenu,IdTemps,IdTypeAction)
);
"""

def seed(con):
    cur = con.cursor()
    mois_noms = ['Jan','Fév','Mar','Avr','Mai','Jun','Jul','Aoû','Sep','Oct','Nov','Déc']
    regions   = ['Nord','Sud','Est','Ouest']
    profils   = ['Gamer','Creator','Casual']
    annonceurs= ['NikePlay','Redbull','Samsung','LOréal','Spotify']
    cats      = ['Gaming','Lives','Challenges']
    creators  = [('@ZephyrGaming',1),('@NightStreamX',2),('@VortexChallenge',3),
                 ('@PixelNova',1),('@LumiLive',2),('@DriftKing99',1),
                 ('@TrendBreaker',3),('@CoralStream',2),('@ProGamer_Alpha',1),('@SunriseChallenges',3)]
    pubs      = [('NikePlay_A',1),('NikePlay_B',1),('Redbull_A',2),
                 ('Samsung_A',3),('LOrealX',4),('SpotifyPR',5)]
    actions   = ['cliquer','skip','reagir']

    cur.executemany("INSERT OR IGNORE INTO D_Annee VALUES(?,?)",    [(1,2024),(2,2023)])
    cur.executemany("INSERT OR IGNORE INTO D_Trimestre VALUES(?,?,?)",
        [(1,1,1),(2,2,1),(3,3,1),(4,4,1),(5,1,2),(6,2,2),(7,3,2),(8,4,2)])
    tri_map = {1:1,2:1,3:1,4:2,5:2,6:2,7:3,8:3,9:3,10:4,11:4,12:4}
    mid = 1
    for annee_id, annee in [(1,2024),(2,2023)]:
        for m in range(1,13):
            t_id = (annee_id-1)*4 + tri_map[m]
            cur.execute("INSERT OR IGNORE INTO D_Mois VALUES(?,?,?,?)",(mid,m,mois_noms[m-1],t_id))
            mid += 1
    tid = 1
    for mid_ in range(1,25):
        annee_id = 1 if mid_ <= 12 else 2
        m = ((mid_-1)%12)+1
        day = random.randint(1,28)
        cur.execute("INSERT OR IGNORE INTO D_Temps VALUES(?,?,?)",(tid,f"2024-{m:02d}-{day:02d}",mid_))
        tid += 1

    for i,r in enumerate(regions,1):
        cur.execute("INSERT OR IGNORE INTO D_Region VALUES(?,?)",(i,r))
    for i,p in enumerate(profils,1):
        cur.execute("INSERT OR IGNORE INTO D_Profil VALUES(?,?)",(i,p))
    for mid2 in range(1,31):
        cur.execute("INSERT OR IGNORE INTO D_Membre VALUES(?,?,?)",
            (mid2, (mid2%3)+1, (mid2%4)+1))
    for i,a in enumerate(annonceurs,1):
        cur.execute("INSERT OR IGNORE INTO D_Annonceur VALUES(?,?)",(i,a))
    for i,(nm,ann) in enumerate(pubs,1):
        cur.execute("INSERT OR IGNORE INTO D_Publicite VALUES(?,?,?)",(i,nm,ann))
    for i,c in enumerate(cats,1):
        cur.execute("INSERT OR IGNORE INTO D_Categorie VALUES(?,?)",(i,c))
    for i,(nm,cat) in enumerate(creators,1):
        cur.execute("INSERT OR IGNORE INTO D_Createur VALUES(?,?,?)",(i,nm,cat))
    for i in range(1,11):
        cur.execute("INSERT OR IGNORE INTO D_Contenu VALUES(?,?)",(i,i))
    for i,a in enumerate(actions,1):
        cur.execute("INSERT OR IGNORE INTO D_TypeAction VALUES(?,?)",(i,a))

    random.seed(42)
    rows = []
    for membre in range(1,31):
        for pub in range(1,7):
            for contenu in range(1,11):
                for temps in range(1,25):
                    for action in range(1,4):
                        if random.random() > 0.85:
                            duree  = random.randint(5,180)
                            revenu = round(random.uniform(50,2000),2) if action==1 else round(random.uniform(0,200),2)
                            rows.append((membre,pub,contenu,temps,action,duree,revenu))
    cur.executemany("INSERT OR IGNORE INTO F_Interaction VALUES(?,?,?,?,?,?,?)", rows)
    con.commit()

def get_con():
    exists = os.path.exists(DB)
    con = sqlite3.connect(DB)
    if not exists:
        con.executescript(DDL)
        seed(con)
    return con
