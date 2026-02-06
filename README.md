# Projeto 1 — Sistema de Cadastro e Login (Full Stack)

Aplicação web com **cadastro e autenticação** de usuários, feita com **Front-end (HTML/CSS/JS)** e **Back-end (Python/Flask)**, utilizando **SQLite** para persistência e **JWT** para autenticação.

## ✨ Funcionalidades
- Cadastro de usuário (nome, email, senha)
- Login com validação de credenciais
- Senha armazenada com **hash**
- Autenticação via **JWT**
- Rota protegida `/me` para retornar dados do usuário logado

## 🧰 Tecnologias
**Front-end:** HTML, CSS, JavaScript  
**Back-end:** Python, Flask, SQLite  
**Auth:** JWT  
**Outros:** CORS, Gunicorn (produção)

## 📁 Estrutura do projeto

Projeto1/
backend/
app.py
requirements.txt
frontend/
index.html
login.html
register.html
profile.html
style.css
api.js


## ▶️ Rodando localmente

### 1) Backend
```bash
cd backend
python -m venv .venv
# Windows:
.venv\Scripts\activate
# Linux/Mac:
# source .venv/bin/activate

pip install -r requirements.txt
python app.py

Backend em:

http://127.0.0.1:5000/health