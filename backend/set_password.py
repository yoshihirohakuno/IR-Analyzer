import psycopg2

try:
    conn = psycopg2.connect(
        dbname="mydatabase",
        user="yoshihirohakuno", # OSのユーザー名で接続
        host="localhost",
        port="5432"
    )
    conn.autocommit = True
    cursor = conn.cursor()
    # "user"ロールが存在するか確認
    cursor.execute("SELECT 1 FROM pg_roles WHERE rolname='user'")
    if cursor.fetchone():
        # 存在すればパスワードを設定
        cursor.execute('ALTER ROLE "user" WITH PASSWORD %s;', ('password',))
        print("Password for role 'user' has been set.")
    else:
        # 存在しなければロールを作成
        cursor.execute("CREATE ROLE \"user\" WITH LOGIN PASSWORD %s;", ('password',))
        print("Role 'user' has been created with a password.")

    # mydatabaseに対する権限を付与
    cursor.execute('GRANT ALL PRIVILEGES ON DATABASE mydatabase TO "user";')
    print("Privileges on database 'mydatabase' granted to 'user'.")

    cursor.close()
    conn.close()
except Exception as e:
    print(f"An error occurred: {e}")
