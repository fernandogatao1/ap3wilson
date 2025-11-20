from flask import Flask, render_template, request, redirect, url_for, session, flash
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime
import os

app = Flask(__name__)
app.secret_key = 'sua_chave_secreta_super_segura_aqui'

# Configuração do banco de dados
basedir = os.path.abspath(os.path.dirname(__file__))
app.config['SQLALCHEMY_DATABASE_URI'] = f'sqlite:///{os.path.join(basedir, "usuarios.db")}'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# Modelo do usuário
class Usuario(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    senha_hash = db.Column(db.String(200), nullable=False)
    data_criacao = db.Column(db.DateTime, default=datetime.utcnow)
    
    def set_senha(self, senha):
        self.senha_hash = generate_password_hash(senha)
    
    def check_senha(self, senha):
        return check_password_hash(self.senha_hash, senha)

# Criar tabelas
with app.app_context():
    db.create_all()

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/login', methods=['POST'])
def login():
    username = request.form.get('username')
    password = request.form.get('password')
    
    usuario = Usuario.query.filter_by(username=username).first()
    
    if usuario and usuario.check_senha(password):
        session['usuario'] = usuario.username
        session['usuario_id'] = usuario.id
        flash('Login realizado com sucesso!', 'success')
        return redirect(url_for('dashboard'))
    else:
        flash('Usuário ou senha incorretos!', 'error')
        return redirect(url_for('home'))

@app.route('/cadastro', methods=['POST'])
def cadastro():
    username = request.form.get('username')
    email = request.form.get('email')
    password = request.form.get('password')
    confirm_password = request.form.get('confirm_password')
    
    # Validações
    if not username or not email or not password:
        flash('Todos os campos são obrigatórios!', 'error')
        return redirect(url_for('home'))
    
    if len(username) < 3:
        flash('Usuário deve ter pelo menos 3 caracteres!', 'error')
        return redirect(url_for('home'))
    
    if len(password) < 6:
        flash('Senha deve ter pelo menos 6 caracteres!', 'error')
        return redirect(url_for('home'))
    
    if password != confirm_password:
        flash('Senhas não coincidem!', 'error')
        return redirect(url_for('home'))
    
    # Verificar se usuário ou email já existem
    if Usuario.query.filter_by(username=username).first():
        flash('Usuário já existe! Escolha outro nome.', 'error')
        return redirect(url_for('home'))
    
    if Usuario.query.filter_by(email=email).first():
        flash('Email já cadastrado! Use outro email.', 'error')
        return redirect(url_for('home'))
    
    # Criar novo usuário
    try:
        novo_usuario = Usuario(username=username, email=email)
        novo_usuario.set_senha(password)
        db.session.add(novo_usuario)
        db.session.commit()
        
        # FAZER LOGIN AUTOMÁTICO APÓS CADASTRO
        session['usuario'] = novo_usuario.username
        session['usuario_id'] = novo_usuario.id
        flash('Cadastro realizado com sucesso! Bem-vindo ao sistema.', 'success')
        return redirect(url_for('dashboard'))  # Redireciona direto para o dashboard
        
    except Exception as e:
        db.session.rollback()
        flash('Erro ao criar conta. Tente novamente.', 'error')
        return redirect(url_for('home'))

@app.route('/dashboard')
def dashboard():
    if 'usuario' not in session:
        return redirect(url_for('home'))
    
    # Buscar dados do usuário no banco (forma atualizada)
    usuario = db.session.get(Usuario, session['usuario_id'])
    return render_template('dashboard.html', usuario=usuario.username)

@app.route('/logout')
def logout():
    session.pop('usuario', None)
    session.pop('usuario_id', None)
    flash('Logout realizado com sucesso!', 'success')
    return redirect(url_for('home'))

if __name__ == '__main__':
    app.run(debug=True)