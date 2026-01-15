
import MySQLdb


con = MySQLdb.connect(
    host="localhost",
    user="root",
    passwd="412Scedar",
    db="souvenir")
cur = con.cursor()


cur.execute("""
            CREATE TABLE souvenir.favorites
            (user_id MEDIUMINT(9) NOT NULL,
             souvenir_id MEDIUMINT(9) NOT NULL,
             created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
             PRIMARY KEY(user_id, souvenir_id),
             FOREIGN KEY (user_id) REFERENCES users(user_id),
             FOREIGN KEY (souvenir_id) REFERENCES souvenirs(souvenir_id))
            """)


con.commit()
            
             
con.close()             