
import MySQLdb


con = MySQLdb.connect(
    host="localhost",
    user="root",
    passwd="412Scedar",
    db="souvenir")
cur = con.cursor()


cur.execute("""
            CREATE TABLE souvenir.regions
            (region_id INT NOT NULL AUTO_INCREMENT PRIMARY KEY,
             country_id INT NOT NULL,
             region_name VARCHAR(100) NOT NULL,
             state_code VARCHAR(10),
             FOREIGN KEY (country_id) REFERENCES countries(country_id),
             UNIQUE (country_id, region_name))
            """)


con.commit()
            
             
con.close()             