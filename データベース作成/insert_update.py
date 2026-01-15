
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


cur.execute("""ALTER TABLE reviews 
            ADD COLUMN updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP;""")


con.commit()
            
             
con.close()             