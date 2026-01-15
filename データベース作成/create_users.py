
import MySQLdb


con = MySQLdb.connect(
    host="localhost",
    user="root",
    passwd="412Scedar",
    db="souvenir")
cur = con.cursor()


cur.execute("""
            CREATE TABLE souvenir.users
            (user_id MEDIUMINT(9) NOT NULL AUTO_INCREMENT PRIMARY KEY,
             username VARCHAR(50) NOT NULL,
             email VARCHAR(200) NOT NULL UNIQUE,
             passwd VARCHAR(255) NOT NULL,
             country_id INT,
             region_id INT,
             age INT,
             gender VARCHAR(10),
             created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
             updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
             FOREIGN KEY (country_id) REFERENCES countries(country_id),
             FOREIGN KEY (region_id) REFERENCES regions(region_id))
            """)


con.commit()
            
             
con.close()             