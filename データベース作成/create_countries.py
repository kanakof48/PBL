
import MySQLdb


con = MySQLdb.connect(
    host="localhost",
    user="root",
    passwd="412Scedar",
    db="souvenir")
cur = con.cursor()


cur.execute("""
            CREATE TABLE souvenir.countries
            (country_id INT NOT NULL AUTO_INCREMENT PRIMARY KEY,
             country_name VARCHAR(100) NOT NULL UNIQUE,
             iso3 VARCHAR(3) NOT NULL UNIQUE)
            """)


con.commit()
            
             
con.close()             