
import MySQLdb


con = MySQLdb.connect(
    host="localhost",
    user="root",
    passwd="412Scedar",
    db="souvenir")
cur = con.cursor()


cur.execute("""
            CREATE TABLE souvenir.souvenirs
            (souvenir_id MEDIUMINT(9) NOT NULL AUTO_INCREMENT PRIMARY KEY,
             name VARCHAR(200) NOT NULL,
             user_id MEDIUMINT(9) NOT NULL,
             country_id INT NOT NULL,
             region_id INT DEFAULT NULL,
             genre_id INT,
             shop_name VARCHAR(100),
             price DECIMAL(15, 2),
             currency_code CHAR(3) DEFAULT 'JPY',
             description TEXT,
             image_url VARCHAR(255),
             average_rating DECIMAL(3,2) DEFAULT NULL,
             review_count INT DEFAULT 0,
             created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
             updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
             FOREIGN KEY (user_id) REFERENCES users(user_id),
             FOREIGN KEY (country_id) REFERENCES countries(country_id),
             FOREIGN KEY (region_id) REFERENCES regions(region_id),
             FOREIGN KEY (genre_id) REFERENCES genres(genre_id))
            """)


con.commit()
            
             
con.close()             