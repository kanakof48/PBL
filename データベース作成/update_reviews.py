
import MySQLdb


def connect():
    con = MySQLdb.connect(
        host="localhost",
        user="root",
        passwd="412Scedar",
        db="souvenir",
        use_unicode=True,
        charset="utf8")
    return con


con = connect()


cur = con.cursor()



cur.execute("""
            UPDATE souvenirs s
            SET 
            s.average_rating = (SELECT AVG(r.rating) FROM reviews r WHERE r.souvenir_id = s.souvenir_id),
            s.review_count = (SELECT COUNT(*) FROM reviews r WHERE r.souvenir_id = s.souvenir_id);
            """)


for row in cur:
    print(row)

con.commit()
            
             
con.close()             