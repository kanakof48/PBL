import requests
import MySQLdb
import json

con = MySQLdb.connect(
    host="localhost",
    user="root",
    passwd="412Scedar",
    db="souvenir",
    charset="utf8mb4")
cur = con.cursor()

url = "https://countriesnow.space/api/v0.1/countries/states"
res = requests.get(url)
data = res.json()
countries_list = data["data"]

for item in countries_list:
    country_name = item["name"]
    iso3 = item.get("iso3")
    cur.execute("""
                INSERT INTO countries (country_name, iso3) 
                VALUES (%(name)s, %(iso)s)
                ON DUPLICATE KEY UPDATE iso3 = VALUES(iso3)
                """, {"name": country_name, "iso": iso3})
    cur.execute("SELECT country_id FROM countries WHERE country_name=%(name)s", {"name": country_name})
    country_id = cur.fetchone()[0]

    states = item["states"]
    for state in states:
        region_name = state["name"]
        state_code = state.get("state_code")
        cur.execute("""
                    INSERT INTO regions (country_id, region_name, state_code)
                    VALUES (%(country_id)s, %(region_name)s, %(state_code)s)
                    ON DUPLICATE KEY UPDATE state_code = VALUES(state_code)
                    """, {"country_id": country_id, "region_name": region_name, "state_code": state_code})


con.commit()
con.close()