
import MySQLdb


con = MySQLdb.connect(
    host="localhost",
    user="root",
    passwd="412Scedar",
    db="souvenir")
cur = con.cursor()


cur.execute("""
            CREATE TABLE souvenir.reviews
            (review_id MEDIUMINT(9) NOT NULL AUTO_INCREMENT PRIMARY KEY,
             created_by MEDIUMINT(9) NOT NULL,
             souvenir_id MEDIUMINT(9) NOT NULL,
             purchase_location VARCHAR(100),
             purchase_date DATE,
             rating INT CHECK (rating BETWEEN 1 AND 5),
             title VARCHAR(50),
             comment TEXT,
             price DECIMAL(15, 2),
             currency_code CHAR(3) DEFAULT 'JPY',
             image_url VARCHAR(255),
             like_count INT DEFAULT 0,
             created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
             UNIQUE (created_by, souvenir_id),
             FOREIGN KEY (created_by) REFERENCES users(user_id),
             FOREIGN KEY (souvenir_id) REFERENCES souvenirs(souvenir_id))
            """)


con.commit()
            
             
con.close()             