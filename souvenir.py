from flask import Flask, request, redirect, render_template, session, jsonify
from werkzeug.security import generate_password_hash as gph
from werkzeug.security import check_password_hash as cph
from werkzeug.utils import secure_filename
from datetime import timedelta, datetime
import MySQLdb
import html
import secrets
import os

def connect():
    con = MySQLdb.connect(
        host="localhost",
        user="root",
        passwd="412Scedar",
        db="souvenir",
        use_unicode=True,
        charset="utf8mb4")
    return con

app = Flask(__name__)
app.secret_key = secrets.token_urlsafe(16)
app.permanent_session_lifetime = timedelta(minutes=60)

UPLOAD_FOLDER = './static/images/'
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

def escape_list(data_list):
    return [{k: (html.escape(v) if isinstance(v, str) else v) for k, v in d.items()} for d in data_list]

def escape_dict(d):
    if not d: return d
    return {k: (html.escape(v) if isinstance(v, str) else v) for k, v in d.items()}

@app.route("/")
def root_page():
    return redirect("home")

@app.route("/home")
def home():
    if "username" in session:
        user_name = html.escape(session["username"])
    else:
        user_name = None
    con = connect()
    cur = con.cursor(MySQLdb.cursors.DictCursor)

    cur.execute("SELECT * FROM regions WHERE country_id = 107")
    all_regions = escape_list(cur.fetchall())
    EN_TO_JP = {
        'Hokkaidō Prefecture': '北海道', 'Aomori Prefecture': '青森', 'Iwate Prefecture': '岩手', 'Miyagi Prefecture': '宮城', 'Akita Prefecture': '秋田', 'Yamagata Prefecture': '山形', 'Fukushima Prefecture': '福島',
        'Ibaraki Prefecture': '茨城', 'Tochigi Prefecture': '栃木', 'Gunma Prefecture': '群馬', 'Saitama Prefecture': '埼玉', 'Chiba Prefecture': '千葉', 'Tokyo': '東京', 'Kanagawa Prefecture': '神奈川',
        'Niigata Prefecture': '新潟', 'Toyama Prefecture': '富山', 'Ishikawa Prefecture': '石川', 'Fukui Prefecture': '福井', 'Yamanashi Prefecture': '山梨', 'Nagano Prefecture': '長野', 'Gifu Prefecture': '岐阜', 'Shizuoka Prefecture': '静岡', 'Aichi Prefecture': '愛知',
        'Mie Prefecture': '三重', 'Shiga Prefecture': '滋賀', 'Kyōto Prefecture': '京都', 'Ōsaka Prefecture': '大阪', 'Hyōgo Prefecture': '兵庫', 'Nara Prefecture': '奈良', 'Wakayama Prefecture': '和歌山',
        'Tottori Prefecture': '鳥取', 'Shimane Prefecture': '島根', 'Okayama Prefecture': '岡山', 'Hiroshima Prefecture': '広島', 'Yamaguchi Prefecture': '山口',
        'Tokushima Prefecture': '徳島', 'Kagawa Prefecture': '香川', 'Ehime Prefecture': '愛媛', 'Kochi Prefecture': '高知',
        'Fukuoka Prefecture': '福岡', 'Saga Prefecture': '佐賀', 'Nagasaki Prefecture': '長崎', 'Kumamoto Prefecture': '熊本', 'Ōita Prefecture': '大分', 'Miyazaki Prefecture': '宮崎', 'Kagoshima Prefecture': '鹿児島', 'Okinawa Prefecture': '沖縄'
    }
    for r in all_regions:
        r['name_jp'] = html.escape(EN_TO_JP.get(r['region_name'], r['region_name']))
    regions_by_area = {
        "北海道": [r for r in all_regions if r['region_name'] in ['Hokkaidō Prefecture']],
        "東北":   [r for r in all_regions if r['region_name'] in ['Aomori Prefecture', 'Iwate Prefecture', 'Akita Prefecture', 'Miyagi Prefecture', 'Yamagata Prefecture', 'Fukushima Prefecture']],
        "関東":   [r for r in all_regions if r['region_name'] in ['Tokyo', 'Kanagawa Prefecture', 'Chiba Prefecture', 'Saitama Prefecture', 'Ibaraki Prefecture', 'Tochigi Prefecture', 'Gunma Prefecture']],
        "中部":   [r for r in all_regions if r['region_name'] in ['Niigata Prefecture', 'Toyama Prefecture', 'Ishikawa Prefecture', 'Fukui Prefecture', 'Yamanashi Prefecture', 'Nagano Prefecture', 'Gifu Prefecture', 'Shizuoka Prefecture', 'Aichi Prefecture']],
        "近畿":   [r for r in all_regions if r['region_name'] in ['Mie Prefecture', 'Shiga Prefecture', 'Kyōto Prefecture', 'Ōsaka Prefecture', 'Hyōgo Prefecture', 'Nara Prefecture', 'Wakayama Prefecture']],
        "中国":   [r for r in all_regions if r['region_name'] in ['Tottori Prefecture', 'Shimane Prefecture', 'Okayama Prefecture', 'Hiroshima Prefecture', 'Yamaguchi Prefecture']],
        "四国":   [r for r in all_regions if r['region_name'] in ['Tokushima Prefecture', 'Kagawa Prefecture', 'Ehime Prefecture', 'Kochi Prefecture']],
        "九州・沖縄": [r for r in all_regions if r['region_name'] in ['Fukuoka Prefecture', 'Saga Prefecture', 'Nagasaki Prefecture', 'Kumamoto Prefecture', 'Ōita Prefecture', 'Miyazaki Prefecture', 'Kagoshima Prefecture', 'Okinawa Prefecture']]
    }

    cur.execute("SELECT * FROM countries WHERE country_id IN (232, 105, 74, 13, 114)")
    countries = escape_list(cur.fetchall())
    
    cur.execute("SELECT * FROM genres ORDER BY genre_id ASC")
    genres = escape_list(cur.fetchall())

    cur.execute("SELECT s.*, c.country_name FROM souvenirs s JOIN countries c ON s.country_id = c.country_id LIMIT 8")
    souvenirs_list = escape_list(cur.fetchall())

    cur.execute("SELECT s.*, c.country_name FROM souvenirs s JOIN countries c ON s.country_id = c.country_id ORDER BY s.average_rating DESC LIMIT 4")
    top_souvenirs = escape_list(cur.fetchall())

    con.close()
    return render_template("home.html", username=user_name, regions_by_area=regions_by_area, countries=countries, genres=genres, souvenirs_list=souvenirs_list, top_souvenirs=top_souvenirs)

@app.route("/search")
def search():
    if "username" in session:
        user_name = html.escape(session["username"])
    else:
        user_name = None

    keyword = request.args.get('keyword', '')
    country_id = request.args.get('country_id', '')
    region_id = request.args.get('region_id', '')
    genre_id = request.args.get('genre_id', '')
    sort = request.args.get('sort', 'newest')
    cur.execute("SELECT * FROM countries ORDER BY country_name ASC")
    countries = escape_list(cur.fetchall())
    cur.execute("SELECT * FROM genres ORDER BY genre_id ASC")
    genres = escape_list(cur.fetchall())

    sql = """
        SELECT s.*, c.country_name, g.genre_name, r.region_name,
               (SELECT COUNT(*) FROM reviews r2 WHERE r2.souvenir_id = s.souvenir_id) as review_count
        FROM souvenirs s 
        JOIN countries c ON s.country_id = c.country_id 
        JOIN genres g ON s.genre_id = g.genre_id
        LEFT JOIN regions r ON s.region_id = r.region_id
        WHERE 1=1
    """
    params = []

    if keyword:
        sql += """ AND (
            s.name LIKE %s OR 
            c.country_name LIKE %s OR 
            r.region_name LIKE %s OR 
            g.genre_name LIKE %s OR
            s.shop_name LIKE %s OR
            s.description LIKE %s
        )"""
        params.extend([f"%{keyword}%"] * 6)
    
    if country_id:
        sql += " AND s.country_id = %s"
        params.append(country_id)

    if region_id:
        sql += " AND s.region_id = %s"
        params.append(region_id)
        
    if genre_id:
        sql += " AND s.genre_id = %s"
        params.append(genre_id)

    if sort == 'rating':
        sql += " ORDER BY s.average_rating DESC"
    else:
        sql += " ORDER BY s.created_at DESC"

    cur.execute(sql, tuple(params))
    souvenirs = escape_list(cur.fetchall())
    con.close()

    return render_template("search.html", username=user_name, souvenirs=souvenirs, countries=countries, genres=genres)

@app.route("/login", methods=["GET","POST"])
def login():
    if request.method == "GET":
        session.clear()
        token = secrets.token_hex()
        session["login_token"] = token
        return render_template("login.html", token=token)
    elif request.method == "POST":
        if "login_token" not in session or session["login_token"] != request.form.get("login_token"):
            return "<h1>やり直してください（CSRFエラー）</h1>", 400
        email = request.form["email"]
        passwd = request.form["passwd"]
        con = connect()
        cur = con.cursor()
        cur.execute("""
                    SELECT passwd,user_id,username
                    FROM users 
                    WHERE email=%(email)s
                    """,{"email":email})
        data=[]
        for row in cur:
            data.append([row[0],row[1],row[2]])
        if len(data)==0:
            con.close()
            return render_template("login.html", msg=html.escape("IDが間違っています"), token=session.get("login_token"))
        if cph(data[0][0], passwd):
            session["user_id"] = html.escape(str(data[0][1]))
            session["username"] = html.escape(data[0][2])
            con.close()
            return redirect("home")
        else:
            con.close()
            return render_template("login.html", msg=html.escape("パスワードが間違っています"), token=session.get("login_token"))

@app.route("/logout")
def logout():
    session.clear()
    return redirect("/home")

@app.route("/make", methods=["GET","POST"])
def make():
    con = connect()
    cur = con.cursor(MySQLdb.cursors.DictCursor)
    cur.execute("SELECT country_id, country_name FROM countries ORDER BY country_name")
    countries = escape_list(cur.fetchall())
    cur.execute("SELECT region_id, region_name, country_id FROM regions ORDER BY region_name")
    regions = escape_list(cur.fetchall())
    con.close()

    if request.method == "GET":
        token = secrets.token_hex()
        session["make_token"] = token
        return render_template("make.html", countries=countries, regions=regions, token=token)

    elif request.method == "POST":
        if "make_token" not in session or session["make_token"] != request.form.get("make_token"):
            return "<h1>やり直してください（CSRFエラー）</h1>", 400
        email = request.form["email"]
        passwd = request.form["passwd"]
        username = request.form["name"]
        country_id = request.form["country_id"]
        region_id = request.form["region_id"]
        age = request.form["age"]
        gender = request.form.get("gender", "")
        if not gender or gender == "":
            return render_template("make.html", msg=html.escape("性別を選択してください"), countries=countries, regions=regions, token=session["make_token"])
        db_region_id = region_id if region_id != "" else None
        db_age = age if age != "" else None
        hashpass=gph(passwd)
        con = connect()
        cur = con.cursor()
        cur.execute("SELECT * FROM users WHERE email=%(email)s",{"email":email})
        data=[]
        for row in cur:
            data.append(row)
        if len(data)!=0:
            return render_template("make.html", msg=html.escape("既に存在するメールアドレスです"), countries=countries, regions=regions, token=session["make_token"])
        con.commit()
        con.close()
        con = connect()
        cur = con.cursor()
        cur.execute("""
                    INSERT INTO users
                    (username, email, passwd, country_id, region_id, age, gender)
                    VALUES (%(username)s,%(email)s,%(hashpass)s,%(country_id)s,%(region_id)s,%(age)s,%(gender)s)
                    """, {"username":username, "email":email, "hashpass":hashpass, "country_id":country_id, "region_id":db_region_id, "age":db_age, "gender":gender})
        con.commit()
        new_id = cur.lastrowid
        con.close()
        session["user_id"] = new_id
        session["username"] = html.escape(username)
        return redirect("home")

@app.route("/post", methods=["GET", "POST"])
def post():
    if "user_id" not in session:
        return redirect("login")
    
    con = connect()
    cur = con.cursor(MySQLdb.cursors.DictCursor)
    cur.execute("SELECT country_id, country_name FROM countries ORDER BY country_name")
    countries = escape_list(cur.fetchall())
    cur.execute("SELECT region_id, region_name, country_id FROM regions ORDER BY region_name")
    regions = escape_list(cur.fetchall())
    cur.execute("SELECT genre_id, genre_name FROM genres ORDER BY genre_id")
    genres = escape_list(cur.fetchall())
    con.close()

    if request.method == "GET":
        token = secrets.token_hex()
        session["post_token"] = token
        return render_template("post.html", countries=countries, regions=regions, genres=genres, token=token)

    elif request.method == "POST":
        if "post_token" not in session or session["post_token"] != request.form.get("post_token"):
            return "<h1>やり直してください（不正なリクエスト）</h1>", 400

        name = request.form["name"]
        genre_id = request.form["genre_id"]
        price = request.form["price"]
        currency_code = request.form["currency_code"]
        country_id = request.form["country_id"]
        region_id = request.form["region_id"]
        shop_name = request.form["shop_name"]
        description = request.form["description"]
        user_id = session["user_id"]
        if currency_code != "" and len(currency_code) != 3:
            return render_template("post.html", msg=html.escape("通貨コードは正確に3文字で入力してください"), countries=countries, regions=regions, genres=genres, token=session["post_token"])
        if price != "" and currency_code == "":
            return render_template("post.html", msg=html.escape("価格を入力する場合は通貨も必須です"), countries=countries, regions=regions, genres=genres, token=session["post_token"])
        db_price = float(price) if price != "" else None
        db_currency = currency_code.upper() if (price != "" and currency_code != "") else None
        db_region_id = region_id if region_id != "" else None
        db_shop_name = shop_name if shop_name != "" else None
        db_description = description if description != "" else None

        image_file = request.files.get("image")
        image_url = "" 
        if image_file and image_file.filename != '':
            timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
            filename = timestamp + "_" + secure_filename(image_file.filename)
            image_file.save("static/images/"+filename)
            image_url = filename
        
        con = connect()
        cur = con.cursor()
        cur.execute("""
                    INSERT INTO souvenirs 
                    (name, user_id, country_id, region_id, genre_id, shop_name, price, currency_code, description, image_url)
                    VALUES (%(name)s, %(user_id)s, %(country_id)s, %(region_id)s, %(genre_id)s, %(shop_name)s, %(price)s, %(currency_code)s, %(description)s, %(image_url)s)
                    """, {"name":name, "user_id":user_id, "country_id":country_id, "region_id":db_region_id, "genre_id":genre_id, "shop_name":db_shop_name, "price":db_price, "currency_code":db_currency, "description":db_description, "image_url":image_url})
        con.commit()
        new_id = cur.lastrowid
        con.close()
        return redirect(f"/detail/{new_id}")

@app.route("/review/<int:souvenir_id>", methods=["GET", "POST"])
def review(souvenir_id):
    if "user_id" not in session:
        return redirect("/login")

    con = connect()
    cur = con.cursor(MySQLdb.cursors.DictCursor)
    cur.execute("SELECT * FROM souvenirs WHERE souvenir_id = %(souvenir_id)s", {"souvenir_id": souvenir_id})
    raw_souvenir = cur.fetchone()
    souvenir = escape_dict(raw_souvenir)
    cur.execute("SELECT review_id FROM reviews WHERE created_by=%(user_id)s AND souvenir_id=%(souvenir_id)s", {"user_id":session["user_id"], "souvenir_id":souvenir_id})
    already_reviewed = cur.fetchone()
    con.close()

    if not souvenir:
        return html.escape("お土産が見つかりません。"), 404

    if request.method == "GET":
        if already_reviewed:
            return html.escape("このお土産には既にレビューを投稿済みです。")
        token = secrets.token_hex()
        session["review_token"] = token
        return render_template("review.html", souvenir=souvenir, token=token)

    elif request.method == "POST":
        if "review_token" not in session or session["review_token"] != request.form.get("review_token"):
            return "<h1>やり直してください（CSRFトークンエラー）</h1>", 400
        title = request.form["title"]
        rating = request.form["rating"]
        purchase_location = request.form["purchase_location"]
        purchase_date = request.form["purchase_date"]
        price = request.form["price"]
        currency_code = request.form["currency_code"]
        comment = request.form["comment"]
        user_id = session["user_id"]
        if currency_code != "" and len(currency_code) != 3:
            return render_template("review.html", souvenir=souvenir, msg=html.escape("通貨コードは正確に3文字で入力してください"), token=session["review_token"])
        if price != "" and currency_code == "":
            return render_template("review.html", souvenir=souvenir, msg=html.escape("価格を入力する場合は通貨も必須です"), token=session["review_token"])
        db_price = float(price) if price != "" else None
        db_currency = currency_code.upper() if (price != "" and currency_code != "") else None
        db_purchase_date = purchase_date if purchase_date != "" else None
        db_location = purchase_location if purchase_location != "" else None
        db_comment = comment if comment != "" else None
        image_file = request.files.get("image")
        image_url = ""
        if image_file and image_file.filename != '':
            timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
            filename = timestamp + "_rev_" + secure_filename(image_file.filename)
            image_file.save("static/images/" + filename)
            image_url = filename
        con = connect()
        cur = con.cursor()
        cur.execute("""
                    INSERT INTO reviews 
                    (created_by, souvenir_id, title, rating, purchase_location, purchase_date, price, currency_code, comment, image_url)
                    VALUES (%(user_id)s, %(s_id)s, %(title)s, %(rate)s, %(loc)s, %(date)s, %(price)s, %(cur)s, %(comment)s, %(img)s)
                    """, {"user_id": user_id, "s_id": souvenir_id, "title": title, "rate": rating, "loc": db_location, "date": db_purchase_date, "price": db_price, "cur": db_currency, "comment": db_comment, "img": image_url})
        
        cur.execute("""
                    UPDATE souvenirs 
                    SET average_rating = (SELECT ROUND(AVG(rating), 2) FROM reviews WHERE souvenir_id = %(souvenir_id)s),
                        review_count = (SELECT COUNT(*) FROM reviews WHERE souvenir_id = %(souvenir_id)s)
                        WHERE souvenir_id = %(souvenir_id)s
                        """, {"souvenir_id":souvenir_id})
        con.commit()
        con.close()
        return redirect(f"/detail/{souvenir_id}")

@app.route("/detail/<int:souvenir_id>")
def detail(souvenir_id):
    user_id = session.get("user_id")
    token = secrets.token_hex()
    session["detail_token"] = token
    con = connect()
    cur = con.cursor(MySQLdb.cursors.DictCursor)
    cur.execute("""
                SELECT s.*, u.username, c.country_name, r.region_name, g.genre_name
                FROM souvenirs s
                JOIN users u ON s.user_id = u.user_id
                JOIN countries c ON s.country_id = c.country_id
                LEFT JOIN regions r ON s.region_id = r.region_id
                LEFT JOIN genres g ON s.genre_id = g.genre_id
                WHERE s.souvenir_id = %(souvenir_id)s
                """, {"souvenir_id":souvenir_id})
    raw_souvenir = cur.fetchone()
    if not raw_souvenir:
        con.close()
        return html.escape("お土産が見つかりません"), 404
    souvenir = escape_dict(raw_souvenir)
    cur.execute("""
                SELECT rev.*, u.username, EXISTS(SELECT 1 FROM reviewlikes rl WHERE rl.review_id = rev.review_id AND rl.user_id = %(user_id)s) AS is_liked
                FROM reviews rev
                JOIN users u ON rev.created_by = u.user_id
                WHERE rev.souvenir_id = %(souvenir_id)s
                ORDER BY rev.like_count DESC, rev.created_at DESC
                """, {"user_id":user_id, "souvenir_id":souvenir_id})
    raw_reviews = cur.fetchall()
    reviews = escape_list(raw_reviews)

    is_favorited = False
    if "user_id" in session:
        cur.execute("SELECT 1 FROM favorites WHERE user_id = %(user_id)s AND souvenir_id = %(souvenir_id)s", {"user_id":user_id, "souvenir_id":souvenir_id})
        if cur.fetchone():
            is_favorited = True
    con.close()
    return render_template("detail.html", souvenir=souvenir, reviews=reviews, is_favorited=is_favorited, token=token)

@app.route("/favorite/<int:souvenir_id>", methods=["POST"])
def toggle_favorite(souvenir_id):
    if "user_id" not in session:
        return jsonify({"error": html.escape("unauthorized")}), 401
    
    user_id = session["user_id"]
    con = connect()
    cur = con.cursor(MySQLdb.cursors.DictCursor)

    try:
        cur.execute("SELECT * FROM favorites WHERE user_id = %(user_id)s AND souvenir_id = %(souvenir_id)s", {"user_id":user_id, "souvenir_id":souvenir_id})
        is_fav = cur.fetchone()

        if is_fav:
            cur.execute("DELETE FROM favorites WHERE user_id = %(user_id)s AND souvenir_id = %(souvenir_id)s", {"user_id":user_id, "souvenir_id":souvenir_id})
            status = False
        else:
            cur.execute("INSERT INTO favorites (user_id, souvenir_id) VALUES (%(user_id)s, %(souvenir_id)s)", {"user_id":user_id, "souvenir_id":souvenir_id})
            status = True
        
        con.commit()
        return jsonify({"favorited": status})

    except Exception as e:
        con.rollback()
        return jsonify({"error": html.escape(str(e))}), 500
    finally:
        con.close()

@app.route("/like_review/<int:review_id>", methods=["POST"])
def like_review(review_id):
    if "user_id" not in session:
        return jsonify({"error": html.escape("unauthorized")}), 401
    
    user_id = session["user_id"]
    con = connect()
    cur = con.cursor(MySQLdb.cursors.DictCursor) 

    try:
        cur.execute("SELECT * FROM reviewlikes WHERE user_id = %(user_id)s AND review_id = %(review_id)s", {"user_id":user_id, "review_id":review_id})
        already_liked = cur.fetchone()
        if already_liked:
            cur.execute("DELETE FROM reviewlikes WHERE user_id = %(user_id)s AND review_id = %(review_id)s", {"user_id":user_id, "review_id":review_id})
            cur.execute("UPDATE reviews SET like_count = like_count - 1 WHERE review_id = %(review_id)s", {"review_id":review_id})
        else:
            cur.execute("INSERT INTO reviewlikes (user_id, review_id) VALUES (%(user_id)s, %(review_id)s)", {"user_id":user_id, "review_id":review_id})
            cur.execute("UPDATE reviews SET like_count = like_count + 1 WHERE review_id = %(review_id)s", {"review_id":review_id})
        con.commit()
        cur.execute("SELECT like_count FROM reviews WHERE review_id = %(review_id)s", {"review_id":review_id})
        res = cur.fetchone()
        new_count = res["like_count"] if res else 0
        return jsonify({"like_count": new_count, "liked": not already_liked})
    
    except Exception as e:
        return jsonify({"error": html.escape(str(e))}), 500
    finally:
        con.close()

@app.route("/mypage")
def mypage():
    if "user_id" not in session:
        return redirect("/login")
    
    token = secrets.token_hex()
    session["mypage_token"] = token

    user_id = session["user_id"]
    con = connect()
    cur = con.cursor(MySQLdb.cursors.DictCursor)
    cur.execute("SELECT username FROM users WHERE user_id = %(user_id)s", {"user_id":user_id})
    user_info = escape_dict(cur.fetchone())
    cur.execute("""
                SELECT s.*, c.country_name FROM souvenirs s
                JOIN favorites f ON s.souvenir_id = f.souvenir_id
                JOIN countries c ON s.country_id = c.country_id
                WHERE f.user_id = %(user_id)s
                """, {"user_id":user_id})
    favs = escape_list(cur.fetchall())
    cur.execute("""
                SELECT p.plan_id, p.country_id, p.region_id, c.country_name, r.region_name
                FROM travelplans p
                JOIN countries c ON p.country_id = c.country_id
                LEFT JOIN regions r ON p.region_id = r.region_id
                WHERE p.user_id = %(user_id)s
                """, {"user_id":user_id})
    plans_raw = cur.fetchall()
    travelplans = escape_list(plans_raw)
    for p in travelplans:
        if p['region_id']:
            cur.execute("""
                        SELECT s.*, c.country_name 
                        FROM souvenirs s
                        JOIN countries c ON s.country_id = c.country_id
                        WHERE s.region_id = %(region_id)s
                        ORDER BY s.average_rating DESC LIMIT 10
                        """, {"region_id":p['region_id']})
        else:
            cur.execute("""
                        SELECT s.*, c.country_name 
                        FROM souvenirs s
                        JOIN countries c ON s.country_id = c.country_id
                        WHERE s.country_id = %(country_id)s
                        ORDER BY s.average_rating DESC LIMIT 10
                        """, {"country_id":p['country_id']})
        p['souvenirs'] = escape_list(cur.fetchall())
    cur.execute("""
                SELECT s.*, c.country_name 
                FROM souvenirs s
                JOIN countries c ON s.country_id = c.country_id
                WHERE s.user_id = %(user_id)s
                ORDER BY s.created_at DESC
                """, {"user_id":user_id})
    my_posts = escape_list(cur.fetchall())
    cur.execute("""
                SELECT r.*, s.name as souvenir_name 
                FROM reviews r
                JOIN souvenirs s ON r.souvenir_id = s.souvenir_id
                WHERE r.created_by = %(user_id)s
                ORDER BY r.created_at DESC
                """, {"user_id":user_id})
    my_reviews = escape_list(cur.fetchall())
    con.close()
    return render_template("mypage.html", favs=favs, travel_plans=travelplans, my_posts=my_posts, my_reviews=my_reviews, user=user_info, token=token)

@app.route("/profile", methods=["GET", "POST"])
def profile():
    if "user_id" not in session:
        return redirect("/login")
    
    user_id = session["user_id"]
    con = connect()
    cur = con.cursor(MySQLdb.cursors.DictCursor)
    cur.execute("SELECT * FROM users WHERE user_id = %(user_id)s", {"user_id":user_id})
    user = escape_dict(cur.fetchone())
    cur.execute("SELECT country_id, country_name FROM countries ORDER BY country_name")
    countries = escape_list(cur.fetchall())
    cur.execute("SELECT region_id, region_name, country_id FROM regions ORDER BY region_name")
    regions = escape_list(cur.fetchall())
    con.close()

    if request.method == "GET":
        token = secrets.token_hex()
        session["profile_token"] = token
        return render_template("profile.html", user=user, countries=countries, regions=regions, token=token)
    
    elif request.method == "POST":
        if "profile_token" not in session or session["profile_token"] != request.form.get("profile_token"):
            return "<h1>やり直してください（CSRFエラー）</h1>", 400
        country_id = request.form["country_id"]
        region_id = request.form["region_id"]
        age = request.form["age"]
        gender = request.form["gender"]
        db_region_id = region_id if region_id != "" else None
        db_age = age if age != "" else None
        con = connect()
        cur = con.cursor()
        cur.execute("""
                    UPDATE users 
                    SET country_id=%(country_id)s, region_id=%(region_id)s, age=%(age)s, gender=%(gender)s
                    WHERE user_id=%(user_id)s
                    """, {"country_id":country_id, "region_id":db_region_id, "age":db_age, "gender":gender, "user_id":user_id})
        con.commit()
        con.close()
        return redirect("mypage")    

@app.route("/add_travelplan", methods=["GET", "POST"])
def add_travelplan():
    if "user_id" not in session:
        return redirect("/login")
    
    con = connect()
    cur = con.cursor(MySQLdb.cursors.DictCursor)
    cur.execute("SELECT country_id, country_name FROM countries ORDER BY country_name")
    countries = escape_list(cur.fetchall())
    cur.execute("SELECT region_id, region_name, country_id FROM regions ORDER BY region_name")
    regions = escape_list(cur.fetchall())
    con.close()

    if request.method == "GET":
        token = secrets.token_hex()
        session["plan_token"] = token
        return render_template("add_travelplan.html", countries=countries, regions=regions, token=token)

    elif request.method == "POST":
        if "plan_token" not in session or session["plan_token"] != request.form.get("plan_token"):
            return "<h1>やり直してください（CSRFエラー）</h1>", 400
        country_id = request.form["country_id"]
        region_id = request.form["region_id"]
        user_id = session["user_id"]
        db_region_id = region_id if region_id != "" else None
        con = connect()
        cur = con.cursor()
        cur.execute("""
                    INSERT INTO travelplans
                    (user_id, country_id, region_id) 
                    VALUES (%(user_id)s, %(country_id)s, %(region_id)s)
                    """, {"user_id":session["user_id"], "country_id":country_id, "region_id":db_region_id})
        con.commit()
        con.close()
        return redirect("/mypage")

@app.route("/delete_travelplan/<int:plan_id>", methods=["POST"])
def delete_travelplan(plan_id):
    if "user_id" not in session:
        return redirect("/login")
    
    if "mypage_token" not in session or session["mypage_token"] != request.form.get("mypage_token"):
        return "<h1>やり直してください（CSRFトークンエラー）</h1>", 400

    con = connect()
    cur = con.cursor()
    cur.execute("DELETE FROM travelplans WHERE plan_id = %(plan_id)s AND user_id = %(user_id)s", {"plan_id":plan_id, "user_id":session["user_id"]})
    con.commit()
    con.close()
    return redirect("/mypage")

@app.route("/edit_souvenir/<int:souvenir_id>", methods=["GET", "POST"])
def edit_souvenir(souvenir_id):
    if "user_id" not in session:
        return redirect("/login")
    
    con = connect()
    cur = con.cursor(MySQLdb.cursors.DictCursor)
    cur.execute("SELECT * FROM souvenirs WHERE souvenir_id = %(souvenir_id)s AND user_id = %(user_id)s", {"souvenir_id":souvenir_id, "user_id":session["user_id"]})
    raw_souvenir = cur.fetchone()
    if not raw_souvenir:
        con.close()
        return html.escape("編集権限がないか、お土産が見つかりません。"), 403
    souvenir = escape_dict(raw_souvenir)
    cur.execute("SELECT country_id, country_name FROM countries ORDER BY country_name")
    countries = escape_list(cur.fetchall())
    cur.execute("SELECT region_id, region_name, country_id FROM regions ORDER BY region_name")
    regions = escape_list(cur.fetchall())
    cur.execute("SELECT genre_id, genre_name FROM genres ORDER BY genre_id")
    genres = escape_list(cur.fetchall())
    con.close()

    if request.method == "GET":
        token = secrets.token_hex()
        session["edit_s_token"] = token
        return render_template("edit_souvenir.html", souvenir=souvenir, countries=countries, regions=regions, genres=genres, token=token)

    elif request.method == "POST":
        if "edit_s_token" not in session or session["edit_s_token"] != request.form.get("edit_s_token"):
            return "<h1>やり直してください（CSRFエラー）</h1>", 400
        name = request.form["name"]
        genre_id = request.form["genre_id"]
        price = request.form["price"]
        currency_code = request.form["currency_code"]
        country_id = request.form["country_id"]
        region_id = request.form["region_id"]
        shop_name = request.form["shop_name"]
        description = request.form["description"]
        user_id = session["user_id"]
        if currency_code != "" and len(currency_code) != 3:
            return render_template("edit_souvenir.html", souvenir=souvenir, msg=html.escape("通貨コードは3文字で入力してください"), countries=countries, regions=regions, genres=genres, token=session["edit_s_token"])
        if price != "" and currency_code == "":
            return render_template("edit_souvenir.html", souvenir=souvenir, msg=html.escape("価格を入力する場合は通貨も必須です"), countries=countries, regions=regions, genres=genres, token=session["edit_s_token"])
        db_price = float(price) if price != "" else None
        db_currency = currency_code.upper() if (price != "" and currency_code != "") else None
        db_region_id = region_id if region_id != "" else None
        db_shop_name = shop_name if shop_name != "" else None
        db_description = description if description != "" else None
        
        image_file = request.files.get("image")
        image_url = souvenir['image_url']
        if image_file and image_file.filename != '':
            timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
            filename = timestamp + "_" + secure_filename(image_file.filename)
            image_file.save("static/images/"+filename)
            if raw_souvenir['image_url']:
                old_path = "static/images/" + souvenir['image_url']
                if os.path.exists(old_path):
                    os.remove(old_path)
            image_url = filename
        
        con = connect()
        cur = con.cursor()
        cur.execute("""
                    UPDATE souvenirs 
                    SET name=%(name)s, country_id=%(country_id)s, region_id=%(region_id)s, 
                        genre_id=%(genre_id)s, shop_name=%(shop_name)s, price=%(price)s, 
                        currency_code=%(currency_code)s, description=%(description)s, 
                        image_url=%(image_url)s, updated_at=NOW()
                    WHERE souvenir_id=%(souvenir_id)s AND user_id=%(user_id)s
                    """, {"name": name, "country_id": country_id, "region_id": db_region_id, "genre_id": genre_id, "shop_name": db_shop_name, "price": db_price, "currency_code": db_currency, "description": db_description, "image_url": image_url, "souvenir_id": souvenir_id, "user_id": user_id})
        con.commit()
        con.close()
        return redirect(f"/detail/{souvenir_id}")

@app.route("/edit_review/<int:review_id>", methods=["GET", "POST"])
def edit_review(review_id):
    if "user_id" not in session:
        return redirect("/login")
    
    con = connect()
    cur = con.cursor(MySQLdb.cursors.DictCursor)
    cur.execute("SELECT r.*, s.name AS souvenir_name FROM reviews r JOIN souvenirs s ON r.souvenir_id = s.souvenir_id WHERE r.review_id = %(review_id)s AND r.created_by = %(user_id)s", {"review_id":review_id, "user_id":session["user_id"]})
    raw_review = cur.fetchone()
    con.close()

    if not raw_review:
        return html.escape("編集権限がないか、レビューが見つかりません。"), 403
    review = escape_dict(raw_review)
    souvenir_id = raw_review["souvenir_id"]

    if request.method == "GET":
        token = secrets.token_hex()
        session["edit_r_token"] = token
        return render_template("edit_review.html", review=review, souvenir_id=souvenir_id, token=token)

    elif request.method == "POST":
        if "edit_r_token" not in session or session["edit_r_token"] != request.form.get("edit_r_token"):
            return "<h1>やり直してください（CSRFエラー）</h1>", 400
        title = request.form["title"]
        rating = request.form["rating"]
        purchase_location = request.form["purchase_location"]
        purchase_date = request.form["purchase_date"]
        price = request.form["price"]
        currency_code = request.form["currency_code"]
        comment = request.form["comment"]
        user_id = session["user_id"]
        if currency_code != "" and len(currency_code) != 3:
            return render_template("edit_review.html", review=review, msg=html.escape("通貨コードは正確に3文字で入力してください"), token=session["edit_r_token"])
        if price != "" and currency_code == "":
            return render_template("edit_review.html", review=review, msg=html.escape("価格を入力する場合は通貨も必須です"), token=session["edit_r_token"])
        db_price = float(price) if price != "" else None
        db_currency = currency_code.upper() if (price != "" and currency_code != "") else None
        db_purchase_date = purchase_date if purchase_date != "" else None
        db_location = purchase_location if purchase_location != "" else None
        db_comment = comment if comment != "" else None

        image_file = request.files.get("image")
        image_url = raw_review['image_url']
        if image_file and image_file.filename != '':
            timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
            filename = timestamp + "_rev_" + secure_filename(image_file.filename)
            image_file.save("static/images/"+filename)
            if raw_review['image_url']:
                old_path = "static/images/" + raw_review['image_url']
                if os.path.exists(old_path):
                    os.remove(old_path)
            image_url = filename

        con = connect()
        cur = con.cursor()
        cur.execute("""
                    UPDATE reviews
                    SET title=%(title)s, rating=%(rate)s, purchase_location=%(loc)s, purchase_date=%(date)s, price=%(price)s, currency_code=%(cur)s, comment=%(comment)s, image_url=%(img)s
                    WHERE review_id=%(review_id)s
                    """, {"title": title, "rate": rating, "loc": db_location, "date": db_purchase_date, "price": db_price, "cur": db_currency, "comment": db_comment, "img": image_url, "review_id":review_id})
        cur.execute("""
                    UPDATE souvenirs 
                    SET average_rating = (SELECT ROUND(AVG(rating), 2) FROM reviews WHERE souvenir_id = %(souvenir_id)s)
                    WHERE souvenir_id = %(souvenir_id)s
                    """, {"souvenir_id":souvenir_id})
        con.commit()
        con.close()
        return redirect(f"/detail/{souvenir_id}")

if __name__ == "__main__":
    app.run(host="0.0.0.0")