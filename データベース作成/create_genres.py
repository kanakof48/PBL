
import MySQLdb


con = MySQLdb.connect(
    host="localhost",
    user="root",
    passwd="412Scedar",
    db="souvenir")
cur = con.cursor()


cur.execute("""
            CREATE TABLE souvenir.genres
            (genre_id INT NOT NULL AUTO_INCREMENT PRIMARY KEY,
             genre_name VARCHAR(50) NOT NULL UNIQUE)
            """)


con.commit()
            
             
con.close()             