from flask import Flask, render_template_string, request, redirect, url_for, flash
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)
app.secret_key = 'hunter_association_secure_key'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///safehaven.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# --- Database Models ---
class Child(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), nullable=False)
    age = db.Column(db.Integer, nullable=False)
    needs = db.Column(db.String(100)) 
    personality = db.Column(db.String(100)) 

class Adopter(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), nullable=False)
    environment = db.Column(db.String(100)) 
    criminal_record = db.Column(db.Boolean, default=False)
    psych_eval_score = db.Column(db.Float) 
    is_approved = db.Column(db.Boolean, default=False)
    risk_flag = db.Column(db.String(200), nullable=True)

# --- The "Anti-Hisoka" Risk Assessment Module ---
def assess_adopter_risk(adopter):
    risk_score = 0
    flags = []

    if adopter.criminal_record:
        risk_score += 50
        flags.append("Criminal record detected")
    
    if adopter.psych_eval_score < 4.0:
        risk_score += 40
        flags.append("Psychological instability detected")
    
    # NLP / Threat actor signature matching
    if adopter.name.lower() in ['hisoka', 'illumi', 'chrollo', 'ging']:
        risk_score += 100
        flags.append("High-threat individual identified on watchlist")

    if risk_score >= 50:
        adopter.is_approved = False
        adopter.risk_flag = " | ".join(flags)
        return False
    
    adopter.is_approved = True
    adopter.risk_flag = "Clear"
    return True

# --- The Matching Algorithm ---
def calculate_match_score(child, adopter):
    score = 50 
    
    if "Energetic" in child.personality and "Rural" in adopter.environment:
        score += 30
    if "Medical" in child.needs and "City" in adopter.environment:
        score += 20 
        
    return min(score, 100)

# --- Modern CSS & HTML Layout Wrappers ---
HEADER = '''
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>SafeHaven Adoption Registry</title>
    <style>
        :root {
            --primary: #059669; /* Hunter Green */
            --primary-hover: #047857;
            --danger: #dc2626;
            --danger-light: #fef2f2;
            --bg-light: #f8fafc;
            --card-bg: #ffffff;
            --text-main: #1e293b;
            --text-muted: #64748b;
            --border: #e2e8f0;
        }
        body {
            font-family: 'Inter', system-ui, -apple-system, sans-serif;
            background-color: var(--bg-light);
            color: var(--text-main);
            margin: 0;
            padding: 40px 20px;
            line-height: 1.6;
        }
        .container {
            max-width: 1000px;
            margin: 0 auto;
        }
        .header-bar {
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 40px;
            padding-bottom: 20px;
            border-bottom: 2px solid var(--border);
        }
        h1, h2, h3 { color: var(--text-main); margin-top: 0; }
        h1 { color: var(--primary); font-size: 32px; font-weight: 800; letter-spacing: -0.5px; }
        p.subtitle { color: var(--text-muted); font-size: 16px; margin-top: -5px; margin-bottom: 20px;}
        
        .card {
            background: var(--card-bg);
            border: 1px solid var(--border);
            border-radius: 12px;
            padding: 24px;
            margin-bottom: 20px;
            box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.05), 0 2px 4px -1px rgba(0, 0, 0, 0.03);
            transition: transform 0.2s ease, box-shadow 0.2s ease;
        }
        .card:hover {
            box-shadow: 0 10px 15px -3px rgba(0, 0, 0, 0.1), 0 4px 6px -2px rgba(0, 0, 0, 0.05);
            transform: translateY(-2px);
        }
        .card-approved { border-left: 6px solid var(--primary); }
        .card-blocked { border-left: 6px solid var(--danger); background-color: var(--danger-light); }
        
        .btn {
            display: inline-flex; align-items: center; justify-content: center;
            background: var(--primary); color: #ffffff;
            padding: 10px 20px; text-decoration: none; border-radius: 8px;
            font-weight: 600; font-size: 14px; border: none; cursor: pointer;
            transition: background 0.2s; gap: 8px;
        }
        .btn:hover { background: var(--primary-hover); }
        .btn-outline { background: transparent; color: var(--text-main); border: 1px solid var(--border); }
        .btn-outline:hover { background: #f1f5f9; }
        .btn-blue { background: #2563eb; }
        .btn-blue:hover { background: #1d4ed8; }

        .form-group { margin-bottom: 20px; }
        label { display: block; font-weight: 600; margin-bottom: 8px; font-size: 14px; color: var(--text-main); }
        input[type="text"], input[type="number"], select {
            width: 100%; padding: 12px; border: 1px solid var(--border);
            border-radius: 8px; font-size: 15px; box-sizing: border-box;
            transition: border-color 0.2s; background: #f8fafc;
        }
        input[type="text"]:focus, input[type="number"]:focus, select:focus {
            outline: none; border-color: var(--primary); background: #fff;
            box-shadow: 0 0 0 3px rgba(5, 150, 105, 0.1);
        }
        .checkbox-label { display: flex; align-items: center; gap: 10px; font-weight: 500; cursor: pointer; }
        
        .badge {
            display: inline-block; padding: 4px 10px; border-radius: 999px;
            font-size: 12px; font-weight: 700; text-transform: uppercase; letter-spacing: 0.5px;
        }
        .badge-success { background: #d1fae5; color: #065f46; }
        .badge-danger { background: #fee2e2; color: #991b1b; }
        .badge-score { background: #e0e7ff; color: #3730a3; }
        
        .alert {
            background: #fef2f2; color: #991b1b; padding: 16px; border-radius: 8px;
            margin-bottom: 24px; font-weight: 600; border-left: 4px solid var(--danger);
        }
        .alert-success { background: #d1fae5; color: #065f46; border-left-color: var(--primary); }
        
        .grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(320px, 1fr)); gap: 20px; }
    </style>
</head>
<body>
    <div class="container">
        {% with messages = get_flashed_messages() %}
            {% if messages %}
                <div class="alert {{ 'alert-success' if 'approved' in messages[0].lower() else '' }}">
                    {{ messages[0] }}
                </div>
            {% endif %}
        {% endwith %}
'''

FOOTER = '''
    </div>
</body>
</html>
'''

# --- Routes ---
@app.route('/')
def index():
    page_html = '''
        <div class="header-bar">
            <div>
                <h1>SafeHaven Registry</h1>
                <p class="subtitle">Protecting the next generation through secure, verified matching.</p>
            </div>
            <div style="display: flex; gap: 12px;">
                <a href="/register_adopter" class="btn">Add Adopter</a>
                <a href="/matches" class="btn btn-blue">View Safe Matches</a>
            </div>
        </div>
        
        <h2 style="margin-bottom: 15px;">Verified Adopters</h2>
        <div class="grid" style="margin-bottom: 40px;">
            {% for a in adopters if a.is_approved %}
                <div class="card card-approved">
                    <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 10px;">
                        <h3 style="margin: 0; font-size: 18px;">{{ a.name }}</h3>
                        <span class="badge badge-success">Verified Secure</span>
                    </div>
                    <p style="margin: 5px 0; color: var(--text-muted); font-size: 14px;"><strong>Environment:</strong> {{ a.environment }}</p>
                    <p style="margin: 0; color: var(--text-muted); font-size: 14px;"><strong>Psych Score:</strong> {{ a.psych_eval_score }}/10</p>
                </div>
            {% endfor %}
        </div>

        <h2 style="margin-bottom: 15px; color: var(--danger);">Blocked Threats</h2>
        <div class="grid">
            {% for a in adopters if not a.is_approved %}
                <div class="card card-blocked">
                    <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 10px;">
                        <h3 style="margin: 0; font-size: 18px;">{{ a.name }}</h3>
                        <span class="badge badge-danger">Blocked</span>
                    </div>
                    <p style="margin: 0; color: #991b1b; font-size: 13px; font-weight: 600;">{{ a.risk_flag }}</p>
                </div>
            {% endfor %}
        </div>
    '''
    return render_template_string(HEADER + page_html + FOOTER, adopters=Adopter.query.all())

@app.route('/register_adopter', methods=['GET', 'POST'])
def register_adopter():
    if request.method == 'POST':
        name = request.form['name']
        env = request.form['environment']
        criminal = request.form.get('criminal_record') == 'on'
        psych_score = float(request.form['psych_eval_score'])
        
        new_adopter = Adopter(name=name, environment=env, criminal_record=criminal, psych_eval_score=psych_score)
        assess_adopter_risk(new_adopter)
        
        db.session.add(new_adopter)
        db.session.commit()
        
        if new_adopter.is_approved:
            flash("Success: Adopter verified and approved securely.")
        else:
            flash(f"SECURITY ALERT: Application blocked. Reason: {new_adopter.risk_flag}")
        return redirect(url_for('index'))

    
    page_html = '''
        <div class="header-bar">
            <div>
                <h1>Register Adopter Profile</h1>
                <p class="subtitle">All applicants undergo automatic risk assessment.</p>
            </div>
            <a href="/" class="btn btn-outline">Back to Dashboard</a>
        </div>
        
        <div class="card" style="max-width: 600px; margin: 0 auto;">
            <form method="POST">
                <div class="form-group">
                    <label>Full Name</label>
                    <input type="text" name="name" placeholder="e.g. Mito Freecss" required>
                </div>
                
                <div class="form-group">
                    <label>Living Environment</label>
                    <select name="environment">
                        <option value="City apartment">City Apartment</option>
                        <option value="Rural farm">Rural Farm</option>
                        <option value="Suburban home">Suburban Home</option>
                    </select>
                </div>
                
                <div class="form-group">
                    <label class="checkbox-label">
                        <input type="checkbox" name="criminal_record" style="width: auto;">
                        Applicant has a prior criminal record
                    </label>
                </div>
                
                <div class="form-group">
                    <label>Psychological Evaluation Score (0.0 to 10.0)</label>
                    <input type="number" step="0.1" name="psych_eval_score" placeholder="10.0" required>
                </div>
                
                <button type="submit" class="btn" style="width: 100%; margin-top: 10px;">Run Security Verification & Submit</button>
            </form>
        </div>
    '''
    return render_template_string(HEADER + page_html + FOOTER)

@app.route('/matches')
def matches():
    children = Child.query.all()
    approved_adopters = Adopter.query.filter_by(is_approved=True).all()
    
    match_results = []
    for child in children:
        best_match = None
        highest_score = 0
        for adopter in approved_adopters:
            score = calculate_match_score(child, adopter)
            if score > highest_score:
                highest_score = score
                best_match = adopter
        if best_match:
            match_results.append({'child': child, 'adopter': best_match, 'score': highest_score})

    page_html = '''
        <div class="header-bar">
            <div>
                <h1>Verified Matches</h1>
                <p class="subtitle">AI-driven compatibility scoring between children and safe homes.</p>
            </div>
            <a href="/" class="btn btn-outline">Back to Dashboard</a>
        </div>

        <div class="grid">
            {% for match in matches %}
                <div class="card card-approved">
                    <div style="display: flex; justify-content: space-between; align-items: start;">
                        <div>
                            <h3 style="color: var(--primary); margin-bottom: 5px;">{{ match.child.name }} <span style="font-weight: 500; font-size: 16px; color: var(--text-muted);">(Age {{ match.child.age }})</span></h3>
                            <p style="margin: 0; font-size: 14px; color: var(--text-muted);">{{ match.child.personality }} | Needs: {{ match.child.needs }}</p>
                        </div>
                        <span class="badge badge-score">{{ match.score }}% Match</span>
                    </div>
                    
                    <div style="margin-top: 20px; padding-top: 20px; border-top: 1px solid var(--border);">
                        <p style="margin: 0; font-size: 12px; font-weight: 700; text-transform: uppercase; color: var(--text-muted); letter-spacing: 0.5px;">Assigned Family</p>
                        <p style="margin: 5px 0 0 0; font-weight: 600; font-size: 16px;">{{ match.adopter.name }}</p>
                        <p style="margin: 0; font-size: 14px; color: var(--text-muted);">{{ match.adopter.environment }}</p>
                    </div>
                </div>
            {% else %}
                <div class="alert">No verified matches found. Please register more safe adopters.</div>
            {% endfor %}
        </div>
    '''
    return render_template_string(HEADER + page_html + FOOTER, matches=match_results)

# --- Initialize DB with Mock Data ---
def setup():
    with app.app_context():
        db.create_all()
        if not Child.query.first():
            db.session.add(Child(name="Gon", age=12, needs="Open space for exploration", personality="Energetic"))
            db.session.add(Child(name="Alluka", age=11, needs="Quiet environment, Medical care", personality="Introverted"))
            
            safe_adopter = Adopter(name="Mito Freecss", environment="Rural farm", criminal_record=False, psych_eval_score=9.5)
            assess_adopter_risk(safe_adopter)
            
            danger_adopter = Adopter(name="Hisoka Morow", environment="City apartment", criminal_record=True, psych_eval_score=1.2)
            assess_adopter_risk(danger_adopter)
            
            db.session.add_all([safe_adopter, danger_adopter])
            db.session.commit()

if __name__ == '__main__':
    setup()
    app.run(debug=True, port=5002)