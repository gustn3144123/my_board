from flask import Flask, render_template, request
import pymysql, os
from dotenv import load_dotenv

app = Flask(__name__)

load_dotenv()

db_conn = {
    'host' : os.getenv('DB_HOST'),
    'port' : 3306,
    'user' : os.getenv('DB_USER'),
    'password' : os.getenv('DB_PASSWORD'),
    'charset' : 'utf8' 
}

# 첫 시작시 DB 정보를 가져오는 함수 
def load_db():
    conn = pymysql.connect(**db_conn)
    cur = conn.cursor()
    
    sql_db = "CREATE DATABASE IF NOT EXISTS board"
    cur.execute(sql_db)
    
    sql_tb = """
        CREATE TABLE IF NOT EXISTS board.board_datas(
            no INT AUTO_INCREMENT PRIMARY KEY,
            title VARCHAR(50) NOT NULL,
            name VARCHAR(20),
            content VARCHAR(1000) NOT NULL,
            password VARCHAR(10) NOT NULL,
            date TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
        ) 
    """
    cur.execute(sql_tb)
    
    conn.commit()
    conn.close()
    

# 페이지 이동과 alert를 동시에 사용하기 위해 만든 함수
def message(msg,route):
    return f"""
    <script>
    alert('{msg}')
    window.location.href = '{route}';
    </script>
    """

# 게시판 글 쓰기 데이터을 DB에 저장하는 함수
def input_db(title, content, name, password):
    
    conn = pymysql.connect(**db_conn)
    cur = conn.cursor()
    
    sql_add_board = "INSERT INTO board.board_datas (title, name, content, password) VALUES (%s, %s, %s, %s)"
    cur.execute(sql_add_board,(title, name, content, password))
    
    conn.commit()
    conn.close()
    

# 메인화면에서 게시판을 출력하는 함수
def return_db():
    conn = pymysql.connect(**db_conn)
    cur = conn.cursor()
    
    # DSEC를 사용해 오름차순으로 DB 값을 출력
    sql_load = """SELECT no, title, name, date FROM board.board_datas ORDER BY no DESC"""
    cur.execute(sql_load)
    data = cur.fetchall()
    conn.close()
    
    return data

#  고유번호 컬럼을 사용해 원하는 데이터를 찾는 함수
def board_content(no):
    conn = pymysql.connect(**db_conn)
    cur = conn.cursor()
    
    sql_content = """SELECT title, name, date, content FROM board.board_datas WHERE no = %s"""
    cur.execute(sql_content,(no,))
    data = cur.fetchall()
    conn.close()
    
    return data

def board_text(no):
    conn = pymysql.connect(**db_conn)
    cur = conn.cursor()

    sql_find = """SELECT title, content FROM board.board_datas WHERE no = %s"""
    cur.execute(sql_find,(no,))
    data = cur.fetchall()
    return data
    

# 게시판 내용을 수정하는 함수
def update_db(no, title, content):
    conn = pymysql.connect(**db_conn)
    cur = conn.cursor()
    
    # 번호 컬럼을 통해 제목과 내용을 바꾸는 sql 쿼리문
    sql_update = """UPDATE board.board_datas SET title = %s, content = %s WHERE no = %s"""
    cur.execute(sql_update,(title, content, no))
    conn.commit()
    conn.close


# 글 번호와 일치하는 하나의 행을 삭제하는 함수
def delete_db(no):
    conn = pymysql.connect(**db_conn)
    cur = conn.cursor()

    sql_delete = """DELETE FROM board.board_datas WHERE no = %s"""
    cur.execute(sql_delete,(no))
    conn.commit()
    conn.close()

 
# 비밀번호와 번호가 글 번호가 일치하는지 검사하는 함수
def test_password(no, pw):
    conn = pymysql.connect(**db_conn)
    cur = conn.cursor()

    sql_test_pw = """
    SELECT no FROM board.board_datas WHERE no = %s AND password = %s
    """
    cur.execute(sql_test_pw,(no,pw))
    result = cur.fetchone()
    conn.close()
    
    if result == None:
        return False
    else:
        return True
    

# 제목 + 내용으로 검색했을 때 결과를 출력하는 함수
def search_all(data):
    conn = pymysql.connect(**db_conn)
    cur = conn.cursor()

    sql_find = """
    SELECT no, title, name, date FROM board.board_datas 
    WHERE title LIKE %s OR content LIKE %s
    ORDER BY no DESC
    """

    cur.execute(sql_find,(f'%{data}%',f'%{data}%'))
    result = cur.fetchall()
    conn.close()

    return result

# 제목으로 검색했을 때 결과를 출력하는 함수
def search_title(data):
    conn = pymysql.connect(**db_conn)
    cur = conn.cursor()

    sql_search_title = """
    SELECT no, title, name, date FROM board.board_datas
    WHERE title LIKE %s
    ORDER BY no DESC
    """

    cur.execute(sql_search_title,(f'%{data}%',))
    result = cur.fetchall()
    conn.close()

    return result

# 내용으로 검색했을 때 결과를 출력하는 함수
def search_content(data):
    conn = pymysql.connect(**db_conn)
    cur = conn.cursor()
    
    sql_search_content = """
    SELECT no, title, name, date FROM board.board_datas
    WHERE content LIKE %s
    ORDER BY no DESC
    """

    cur.execute(sql_search_content,(f'%{data}%',))
    result = cur.fetchall()
    conn.close()

    return result

 
@app.route('/', methods=['GET'])
def main():
    data = return_db()
    # data로 받은 게시판 데이터를 html 파일로 보낸다
    return render_template("main.html", datas = data)



@app.route('/board', methods=['GET'])
def board():
    # search는 입력값, search_way는 입력 조건
    search_data = request.args.get('search')
    search_way = request.args.get('search_way')
    
    if search_data == '':
        return message('검색어를 입력해주세요','/')
    else:
        # 제목 + 내용 선택
        if search_way == 'search_all':  
            result_all = search_all(search_data)
            return render_template('board.html', result = result_all) # result는 게시판 출력에 사용
        
        # 제목 선택
        elif search_way == 'search_title': 
            result_title = search_title(search_data)
            return render_template('board.html', result = result_title)
        
        # 내용 선택
        else:
            result_content = search_content(search_data) 
            return render_template('board.html', result = result_content)
    



@app.route('/write', methods=['GET','POST'])
def write():
    if request.method == 'POST':       
        title = request.form['title']
        content = request.form['content']
        name = request.form['name']
        password = request.form['password']
        
        # 입력값 검사
        if title == "" or content == "":
            return message('제목 또는 문장이 입력되지 않았습니다.','/write')
        
        if password == "":
            return message("패스워드가 입력되지 않았습니다.",'/write')
        
        if len(title) > 50 or len(content) > 1000:
            return message('제목 또는 문장의 길이가 초과됐습니다.','/write')
        
        if len(password) > 10:
            return message('패스워드의 길이가 초과됐습니다.','/write')
        
        if name == "":
            name = 'guest'

        # DB 테이블에 입력값 작성    
        input_db(title, content, name, password)
        return message('게시판에 작성되었습니다.','/')
  
    return render_template("write.html")

@app.route('/view/<int:no>')
def view(no):
    data = board_content(no)
    return render_template('view.html', datas = data, no = no)


@app.route('/update/<int:no>', methods=['GET','POST'])
def update(no):
    if request.method == 'POST':
        title = request.form['title']
        content = request.form['content']
        password = request.form['password']
        no = request.form['no']
        
        result = test_password(no, password) # 패스워드 검사

        if result == False:
            return message('비밀번호 오류입니다',f'/update/{no}')
        if title == "" or content == "":
            return message('제목 또는 문장이 입력되지 않았습니다.',f'/update/{no}')
        if len(title) > 50 or len(content) > 200:
            return message('제목 또는 문장의 길이가 초과됐습니다.',f'/update/{no}')

        update_db(no, title, content)
        return message('수정이 완료되었습니다.','/')

    data = board_text(no)
    return render_template('update.html', datas = data, no = no)

@app.route('/delete/<int:no>', methods = ['GET','POST'])
def delete(no):
    if request.method == 'POST':
        password = request.form['password']
        result = test_password(no, password)

        if result == True:
            delete_db(no)
            return message('삭제되었습니다.','/')
        else:
            return message('비밀번호 오류입니다.',f'/delete/{no}')
    
    return render_template('delete.html', no = no)

if __name__ == '__main__':
    load_db()
    app.run(host="0.0.0.0", debug=False)