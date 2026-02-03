from flask import Flask, render_template_string, request, redirect, session, url_for
import hashlib

app = Flask(__name__)
app.secret_key = 'boonyawat_pride_secret'

# Database
site_data = {
    "slogan": "พูดจริง ทำจริง สร้างสรรค์ทุกสิ่ง เพื่อบุญวาทย์",
    "contact": "IG: 01athipatkunakorn_ | โรงเรียนบุญวาทย์วิทยาลัย",
    "posts": [
        {"title": "ประกาศนโยบายหลัก", "content": "เราพร้อมแล้วที่จะเปลี่ยนโรงเรียนให้ดีกว่าเดิมด้วย 3 เสาหลัก...", "author": "เบอร์ 1"},
    ]
}

ADMIN_PASS_HASH = hashlib.md5("pass193839282".encode()).hexdigest()

# --- CSS: Extreme Dark Vintage Style ---
STYLE = """
<style>
    :root { --gold: #C5A059; --red: #A30000; --black: #0D0D0D; --white: #E5E5E5; }
    body { background-color: var(--black); color: var(--white); font-family: 'Sarabun', sans-serif; margin: 0; overflow-x: hidden; }
    
    .hero { 
        height: 80vh; display: flex; flex-direction: column; justify-content: center; align-items: center;
        background: radial-gradient(circle, #2a0000 0%, #0d0d0d 100%);
        border-bottom: 5px solid var(--gold); position: relative;
    }
    .hero h1 { font-size: 4rem; color: var(--gold); text-transform: uppercase; margin-bottom: 0; text-shadow: 0 0 20px rgba(197, 160, 89, 0.5); }
    .hero p { font-size: 1.5rem; letter-spacing: 2px; }

    .container { max-width: 1200px; margin: auto; padding: 50px 20px; }
    
    /* Silhouette Cards */
    .team-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(300px, 1fr)); gap: 30px; margin-top: 50px; }
    .profile-card { 
        background: linear-gradient(145deg, #1a1a1a, #000); padding: 30px; border-radius: 15px; 
        border: 1px solid var(--gold); text-align: center; transition: 0.4s;
    }
    .profile-card:hover { transform: scale(1.05); box-shadow: 0 0 30px var(--gold); }
    
    .silhouette {
        width: 150px; height: 180px; background: #000; margin: 0 auto 20px;
        position: relative; border-radius: 50% 50% 10% 10%;
        border-bottom: 4px solid var(--red); box-shadow: inset 0 0 20px var(--red);
    }

    /* Post System */
    .post-card { 
        background: #151515; border-left: 5px solid var(--red); padding: 20px; margin-bottom: 20px;
        border-radius: 0 10px 10px 0;
    }
    
    .btn { background: var(--gold); color: black; padding: 12px 30px; border: none; font-weight: bold; cursor: pointer; text-decoration: none; border-radius: 5px; }
    .admin-link { position: fixed; bottom: 10px; left: 10px; color: #333; font-size: 10px; text-decoration: none; }
</style>
"""

# --- HTML Templates ---
HOME_HTML = STYLE + """
<div class="hero">
    <div style="border: 2px solid var(--gold); padding: 20px; text-align: center;">
        <p style="color: var(--red); margin: 0; font-weight: bold;">CANDIDATE NO. 01</p>
        <h1>อธิพัฒน์คุณากร</h1>
        <p>"{{ data.slogan }}"</p>
    </div>
</div>

<div class="container">
    <h2 style="color: var(--gold); text-align: center; font-size: 2.5rem;">🔥 THE LEADERS 🔥</h2>
    <div class="team-grid">
        <div class="profile-card">
            <div class="silhouette"></div>
            <h3>นางสาวเขมิสรา มีแก้ว</h3>
            <p style="color: var(--gold);">ประธานสภานักเรียน</p>
        </div>
        <div class="profile-card">
            <div class="silhouette"></div>
            <h3>นายเอกชานันท์ เมฆศิริ</h3>
            <p style="color: var(--gold);">รองประธานฯ ฝ่ายวิชาการ</p>
        </div>
        <div class="profile-card">
            <div class="silhouette"></div>
            <h3>นางสาวพิชามณธุ์ ไชยสุ</h3>
            <p style="color: var(--gold);">รองประธานฯ ฝ่ายกิจกรรม</p>
        </div>
    </div>

    <div style="margin-top: 100px;">
        <h2 style="color: var(--red);">📰 กระบอกเสียงจากพรรค</h2>
        {% for post in data.posts %}
        <div class="post-card">
            <h3>{{ post.title }}</h3>
            <p>{{ post.content }}</p>
            <small style="color: var(--gold);">By {{ post.author }}</small>
        </div>
        {% endfor %}
    </div>
</div>

<footer style="background: #000; padding: 40px; text-align: center; border-top: 1px solid #333;">
    <p>{{ data.contact }}</p>
    <p>#โรงเรียนบุญวาทย์วิทยาลัย</p>
</footer>
<a href="/login" class="admin-link">STAFF ONLY</a>
"""

LOGIN_HTML = STYLE + """
<div class="container" style="max-width: 400px; margin-top: 100px; text-align: center;">
    <div class="profile-card">
        <h2>ADMIN LOGIN</h2>
        <form method="POST">
            <input name="username" placeholder="Username" style="width:100%; padding:10px; margin:10px 0;"><br>
            <input name="password" type="password" placeholder="Password" style="width:100%; padding:10px; margin:10px 0;"><br>
            <button class="btn" style="width:100%;">ENTER THE SYSTEM</button>
        </form>
    </div>
</div>
"""

ADMIN_HTML = STYLE + """
<div class="container">
    <h2 style="color: var(--gold);">CONTROL PANEL</h2>
    <div class="profile-card" style="text-align: left;">
        <form method="POST" action="/admin/update">
            <h3>Update Site Content</h3>
            Slogan: <input name="slogan" value="{{ data.slogan }}" style="width:100%;"><br><br>
            Contact: <input name="contact" value="{{ data.contact }}" style="width:100%;"><br><br>
            <button class="btn">SAVE CHANGES</button>
        </form>
    </div>
    <br>
    <div class="profile-card" style="text-align: left;">
        <form method="POST" action="/admin/post">
            <h3>New Announcement</h3>
            Title: <input name="title" style="width:100%;"><br><br>
            Author: <input name="author" style="width:100%;"><br><br>
            Content: <textarea name="content" style="width:100%; height:100px;"></textarea><br><br>
            <button class="btn" style="background: var(--red); color: white;">POST NOW</button>
        </form>
    </div>
    <br>
    <a href="/logout" style="color: white;">Logout</a>
</div>
"""

# --- FLASK ROUTES (SAME AS PREVIOUS BUT UPDATED TEMPLATES) ---

@app.route('/')
def home(): return render_template_string(HOME_HTML, data=site_data)

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        pw_hash = hashlib.md5(request.form['password'].encode()).hexdigest()
        if request.form['username'] == 'admin' and pw_hash == ADMIN_PASS_HASH:
            session['logged_in'] = True
            return redirect(url_for('admin'))
    return render_template_string(LOGIN_HTML)

@app.route('/admin')
def admin():
    if not session.get('logged_in'): return redirect(url_for('login'))
    return render_template_string(ADMIN_HTML, data=site_data)

@app.route('/admin/update', methods=['POST'])
def update():
    if session.get('logged_in'):
        site_data['slogan'] = request.form['slogan']
        site_data['contact'] = request.form['contact']
    return redirect(url_for('admin'))

@app.route('/admin/post', methods=['POST'])
def post():
    if session.get('logged_in'):
        site_data['posts'].insert(0, {"title": request.form['title'], "author": request.form['author'], "content": request.form['content']})
    return redirect(url_for('home'))

@app.route('/logout')
def logout():
    session.pop('logged_in', None)
    return redirect(url_for('home'))

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)

