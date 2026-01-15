
import MySQLdb


con = MySQLdb.connect(
    host="localhost",
    user="root",
    passwd="412Scedar",
    db="souvenir")
cur = con.cursor()


cur.execute("""
            CREATE TABLE souvenir.reviewlikes
            (user_id MEDIUMINT(9) NOT NULL,
             review_id MEDIUMINT(9) NOT NULL,
             created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
             PRIMARY KEY(user_id, review_id),
             FOREIGN KEY (user_id) REFERENCES users(user_id),
             FOREIGN KEY (review_id) REFERENCES reviews(review_id))
            """)


con.commit()
            
             
con.close()             