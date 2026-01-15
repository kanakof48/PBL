
import MySQLdb


con = MySQLdb.connect(
    host="localhost",
    user="root",
    passwd="412Scedar",
    db="souvenir")
cur = con.cursor()


cur.execute("""
            CREATE TABLE souvenir.plans
            (plan_id MEDIUMINT(9) NOT NULL AUTO_INCREMENT PRIMARY KEY,
             user_id MEDIUMINT(9) NOT NULL,
             country_id INT NOT NULL,
             region_id INT,
             plan_date DATE NOT NULL,
             memo VARCHAR(200),
             created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
             FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE,
             FOREIGN KEY (country_id) REFERENCES countries(country_id),
             FOREIGN KEY (region_id) REFERENCES regions(region_id))
            """)


con.commit()
            
             
con.close()             