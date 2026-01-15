
import MySQLdb


con = MySQLdb.connect(
    host="localhost",
    user="root",
    passwd="412Scedar",
    db="souvenir")
cur = con.cursor()


cur.execute("""
            INSERT INTO souvenir.genres (genre_name)
            VALUES('食品'), ('お菓子'), ('飲料・酒類'), ('雑貨・小物'), ('ファッション'), ('コスメ'), ('伝統工芸品'), ('その他')
            """)


con.commit()
            
             
con.close()             